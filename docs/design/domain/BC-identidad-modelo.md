# BC Identidad — Modelo de Dominio (Event Storming)

> Estado documental: **vigente — aprobado por Víctor (US-1.0.1, Issue #2, cerrado 2026-07-18).**
> Usado como input de las specs US-IEDD de la Iteración 1 (`docs/specs/inc1/US-1.1.0` a
> `US-1.1.5`).
>
> Fuente: `docs/rf/RF_v1.md` (RF-01, RF-02), `ADR-007` (JWT+RBAC), `ADR-012` (invitación),
> `ADR-013` (expiración JWT), `ADR-014` (bcrypt).
> Diagramas complementarios (estructura de aggregates + ciclo de vida de `Invitación` y de
> `Usuario`/bloqueo, en Mermaid): `BC-identidad-modelo-diagramas.html`.
> Event storming en línea de tiempo (comandos/eventos por actor, incluida la regla de bloqueo
> INV-ID-10): `BC-identidad-modelo-event-storming.html`.
>
> **Actualizado 2026-08-26** para reflejar decisiones de implementación posteriores al
> modelado, verificadas contra `src/identidad/`: `Comisión.materia` quedó resuelto como
> `materia_id: UUID` vía `MateriaPort` (`US-2.1.2`) — este documento ya no lo trata como
> pendiente. Se agregan también `Comisión.administrador_id` y la excepción
> `CuentaBloqueadaError` de `IniciarSesion`, sin cambios de fondo en aggregates ni invariantes.
>
> **Ampliación 2026-09-12 — aprobada por Víctor** (`US-ADJ-32`, Incremento 5-ADJ,
> `docs/plans/inc5-adj/inc5-adj-candidatas.md`): se agrega el §13 con dos comandos nuevos
> (recuperación de contraseña por autoservicio y autoregistro de Docente/Estudiante con
> selección de perfil) y la ampliación de la política de contraseña segura (INV-ID-11).
> `INV-ID-11` ampliada implementada (`US-ADJ-36`, `Usuario.validar_password_nueva` en
> `src/identidad/entities/usuario.py`); los comandos de recuperación (`US-ADJ-38` a `40`,
> RF-24) y autoregistro (`US-ADJ-41` a `43`, RF-25) también implementados — Iteraciones 2 y 3
> del incremento cerradas (actualizado 2026-09-16, `US-ADJ-52`). No reemplaza nada de lo ya
> aprobado en Incremento 1/2 — solo agrega.

> **Nota de vigencia (`US-13.3.4`, 2026-12-20).** La invitación (`Invitación`, sus comandos y eventos, `INV-ID-01` a
> `INV-ID-04` en lo que hablan de ella) **se retiró** con `ADR-043`: el estudiante crea su cuenta y se anota desde «Mis
> materias». Este modelo conserva su descripción como historia de diseño; lo vigente es el código y `docs/architecture/`.
>
> **Nota de vigencia (Incremento 10.1, 2026-11-12, contrastada con la `1.0.0`).** Los eventos y las invariantes (`INV-ID-*`, incluidas las del link grupal `INV-ID-22` y `23`) coinciden con el código; seis de ellas (`INV-ID-02`, `06`, `07`, `15`, `22`, `23`) no se citan por su identificador en el código ni en los tests, aunque su comportamiento sí está implementado (`EXPIRACION_DIAS = 7`, `DURACIONES_GRUPALES_MINUTOS`, un link grupal vigente por comisión). Lo que este modelo no recoge: (1) el hash y la verificación de contraseñas son **asíncronos** (`hash_async` y `verificar_async` con ejecutor propio, `US-ADJ-63`); (2) los puertos de persistencia, de consulta y de seguridad (11 en total, no listados aquí: repositorios de usuario, comisión, invitación y token; `ComisionQueryPort`, `CuentaQueryPort`, `NombreUsuarioQueryPort`; `PasswordHasherPort`, `NotificadorPort`, `CanalRecuperacionPort`, `EvaluacionConsultaPort`) están en `src/identidad/entities/ports/`; (3) desde `BL-015`, Identidad ya no lee modelos ORM de otro BC (`ADR-026`): consulta evaluaciones por un puerto del proveedor. Vista de componentes: `docs/architecture/10-componentes-identidad.md`.

---

## 1. Actores

| Actor | Rol en el BC |
|---|---|
| Docente | Genera invitaciones para su comisión; se autentica |
| Estudiante | Se registra vía invitación; se autentica |
| Administrador | Crea cuentas de `Usuario` directamente (§3, `CrearUsuario`), crea comisiones y asigna docentes (`US-1.1.0`); se autentica. Bloqueos/recuperación de cuenta son RF-03, Incremento 2 — fuera de alcance acá |

---

## 2. Línea de tiempo — Eventos de dominio

Orden narrativo, no técnico. 🟧 evento de dominio · 🟦 comando · 🟨 aggregate.

```
[Docente]                     [Estudiante]                    [Docente/Admin/Estudiante]
   |                               |                                    |
🟦 GenerarInvitacion              |                                    |
   |                               |                                    |
🟧 InvitacionGenerada             |                                    |
   |                               |                                    |
   |                        🟦 RegistrarEstudiante(token, datos)        |
   |                               |                                    |
   |                    ┌──────────┴──────────┐                        |
   |                    ▼                     ▼                        |
   |         🟧 InvitacionAceptada    🟧 RegistroRechazado             |
   |         🟧 UsuarioRegistrado     (token vencido/inválido/usado)   |
   |                                                                    |
   |                                                          🟦 IniciarSesion(email, password)
   |                                                                    |
   |                                                          🟧 SesionIniciada
   |                                                          (o rechazo — ver hot spot 2)
```

---

## 3. Comandos → Eventos

| Comando | Actor | Aggregate | Evento(s) | Excepciones |
|---|---|---|---|---|
| `CrearUsuario(nombre, email, password, perfil)` | Administrador | `Usuario` + perfil (`Docente`/`Administrador`/`Estudiante`) — crea ambos, misma transacción | `UsuarioCreado` | `EmailYaRegistrado` |
| `GenerarInvitacion(comision_id, docente_id)` | Docente | `Invitación` (crea) — valida contra `Comisión.docentes_asignados` | `InvitacionGenerada` | `DocenteNoAsignadoAComision` (INV-ID-08) |
| `GenerarInvitacionGrupal(comision_id, duracion)` | Docente | `Invitación` (crea; revoca la grupal vigente) | `InvitacionGrupalGenerada` | `ComisionNoAutorizada`, `DuracionInvitacionInvalida` (INV-ID-22) |
| `RevocarInvitacionGrupal(comision_id, invitacion_id)` | Docente | `Invitación` (revoca; idempotente) | `InvitacionGrupalRevocada` | `ComisionNoAutorizada`, `InvitacionInvalida` |
| `RegistrarEstudiante(token, nombre, email, password)` | Estudiante | `Invitación` (consulta) → `Usuario` + `Estudiante` (crea ambos, misma transacción) | `InvitacionAceptada`, `UsuarioRegistrado` | `InvitacionVencida`, `InvitacionRevocada`, `InvitacionInvalida`, `InvitacionYaUsada`, `ComisionCerrada`, `ComisionDeshabilitada` (`US-RT-05`), `EmailYaRegistrado` |
| `IniciarSesion(email, password)` | Docente, Administrador, Estudiante | `Usuario` (consulta, incluye `perfil`) | `SesionIniciada` (JWT con claim `rol` derivado del tipo de `perfil`) | `CredencialesInvalidas`, `CuentaDeshabilitadaError` (cuenta dada de baja, INV-ID-18 — `US-ADJ-59`; se chequea antes que el bloqueo y que la contraseña), `CuentaBloqueadaError` (cuenta ya bloqueada, INV-ID-10 — `US-2.2.1`), `CuentaBloqueadaTemporalmenteError` (último Administrador operativo bloqueado, INV-ID-21 — `US-ADJ-60`; se levanta solo al vencer) |

**Diferidos — modelados, sin US en el Incremento 1** (RF-19 elicitado 2026-07-17, ver
`docs/rf/RF_v1.md`; agrupados con RF-03 en el Incremento 2 — mismo mecanismo de desbloqueo):

| Comando | Actor | Evento | Excepciones / notas |
|---|---|---|---|
| `CambiarPassword(usuario_id, password_actual, password_nueva)` | Usuario autenticado (self-service) | `PasswordCambiada` | `PasswordActualIncorrecta` (INV-ID-10), `PasswordDemasiadoCorta` (INV-ID-11, mín. 8) |
| `ResetearPassword(usuario_id, password_nueva, administrador_id)` | Administrador | `PasswordReseteada`, `CuentaDesbloqueada` (si estaba bloqueada) | `PasswordDemasiadoCorta` (INV-ID-11). Es la **única** forma de desbloquear una cuenta — no existe un comando `DesbloquearCuenta` separado |

**Bloqueo automático por intentos fallidos (RF-19):**
- `IniciarSesion` y `CambiarPassword` llevan cada uno su propio contador de intentos fallidos
  consecutivos sobre `Usuario` (`intentos_fallidos_login`, `intentos_fallidos_password`).
- **INV-ID-10:** un acierto resetea a cero el contador de su propio flujo; al tercer fallo
  consecutivo en cualquiera de los dos, `Usuario.bloqueada = true` (evento `CuentaBloqueada`) y
  el usuario no puede volver a intentar hasta que un Administrador ejecute `ResetearPassword`
  **o el propio usuario canjee un token de recuperación por email (`ConfirmarNuevaPassword`,
  enmienda `US-ADJ-62`)** — ambos caminos desbloquean y resetean los dos contadores.
  **`US-RT-04` (`IDE-DI-01`):** cada fallo se cuenta con un `UPDATE … RETURNING` atómico en la base
  (`incrementar_intentos_login` / `incrementar_intentos_password`); el bloqueo lo decide el total devuelto, así
  una ráfaga de pedidos simultáneos no pierde intentos. La regla del umbral de ingreso vive en `bloqueo_cuenta`.
  **Enmienda (`US-ADJ-60`, INV-ID-21):** si quien falla es el **último Administrador operativo**,
  el bloqueo es **temporal** (`bloqueada_hasta = ahora + 15 min`, configurable) y vence solo — el
  sistema nunca queda sin quien lo opere. La política vive en `Usuario.bloquear_por_intentos_fallidos`;
  el vencimiento es perezoso (se evalúa al iniciar sesión o cambiar la contraseña, sin proceso de fondo).
  **Enmienda (`US-ADJ-69`):** el **2.º fallo consecutivo de `IniciarSesion`** de una cuenta existente avisa
  `intentos_restantes = 1` (el próximo intento bloquea); el 1.º y el 3.º responden como siempre y nunca se informa
  "quedan 2". Un email inexistente no lleva el aviso, por lo que éste permite distinguir las cuentas reales:
  trade-off aceptado el 2026-11-08 (uso interno, 30 a 60 estudiantes por comisión; el bloqueo del 4.º intento ya
  filtraba la existencia de la cuenta). `CambiarPassword` ya informaba `intentos_restantes` (`US-2.2.8`).
- **INV-ID-11:** toda contraseña nueva (`CrearUsuario`, `RegistrarEstudiante`,
  `CambiarPassword`, `ResetearPassword`) tiene un mínimo de 8 caracteres — regla transversal,
  no exclusiva de RF-19 (extiende RF-01 y la alta directa de usuario, ver revisión
  2026-07-17 de `RF_v1.md`). **`US-RT-04` (`IDE-DI-04`):** además, máximo de **72 bytes** (UTF-8, límite de
  `bcrypt`): `PasswordDemasiadoLarga` (422); ingresar con una clave más larga da 401, no 500.
- Cambiar la contraseña **no** invalida el JWT en curso — sigue vigente hasta su expiración
  natural (60 min, `ADR-013`), decisión confirmada con Víctor (sin blacklist, consistente con
  el diseño stateless de `ADR-007`).

`RegistroRechazado` (token vencido/inválido/usado) y credenciales inválidas en `IniciarSesion`
no persisten como evento propio más allá de incrementar el contador de intentos — excepción de
aplicación (hot spot 2, §5), salvo el evento `CuentaBloqueada` que sí es un cambio de estado
persistente de `Usuario`.

---

## 4. Aggregates

### `Invitación` (Aggregate Root)

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | |
| `comision_id` | referencia | ver hot spot 1 — no hay aggregate `Comisión` formal todavía |
| `docente_id` | referencia a `Usuario` | quien la generó |
| `token` | string único | enviado por email (`ADR-012`) |
| `generada_en` | datetime | |
| `expira_en` | datetime | `generada_en + 7 días`, fijo al generar (`ADR-012`) |
| `usada_en` | datetime \| null | se completa al aceptar una invitación **individual** |
| `grupal` | bool | `true` en el link para toda la clase (`US-ADJ-67`, `ADR-027`); `false` en las individuales y en las anteriores a la migración |
| `usos` | int | registros hechos con la invitación; en la grupal lo suma la base de datos en una sola sentencia (registros simultáneos) |
| `revocada_en` | datetime \| null | cuándo el Docente la desactivó o la reemplazó con un link nuevo |

**Invariantes:**
- **INV-ID-01:** una invitación **individual** con `usada_en` no null no puede volver a aceptarse (uso único). La **grupal** no se marca como usada: admite varios usos (`ADR-027`).
- **INV-ID-02:** `expira_en = generada_en + 7 días`, calculado una sola vez al generar — no se
  recalcula ni se extiende (`ADR-012`, sin mecanismo de reenvío/extensión en v1).
- **INV-ID-03:** una invitación es válida para aceptar solo si `ahora < expira_en`, `usada_en is null` y
  `revocada_en is null`. Fuera de esa ventana: rechazo sin recuperación automática (`ADR-012`); el
  rechazo distingue `InvitacionVencida`, `InvitacionRevocada` e `InvitacionYaUsada` (`ADR-027`).
- **INV-ID-22:** `expira_en` de una invitación **grupal** es `generada_en + 15 min, 1 h o 1 día` (por defecto
  1 h), fijo al generar; no se extiende. Otra duración se rechaza (`DuracionInvitacionInvalida`).
- **INV-ID-23:** hay a lo sumo **un link grupal vigente por comisión**: generar uno nuevo revoca el anterior
  en la misma operación. Solo un Docente asignado a la comisión genera, consulta o desactiva (`US-ADJ-57`).

### `Usuario` (Aggregate Root)

Resuelto con Víctor (2026-07-17, §8): `Usuario` guarda solo lo común a los tres roles
(identidad y credenciales). Estudiante/Docente/Administrador dejan de ser un tag (`rol`) con
atributos condicionales y pasan a ser **Entities subordinadas**, dentro del límite de
consistencia de `Usuario` — cada `Usuario` tiene exactamente un perfil, creado atómicamente en
el mismo comando que crea el `Usuario` (no puede existir un `Usuario` sin perfil, ni un perfil
huérfano).

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | |
| `nombre` | string | |
| `email` | string único | |
| `password_hash` | string | bcrypt (`ADR-014`) |
| `creado_en` | datetime | |
| `perfil` | `Estudiante \| Docente \| Administrador` | Entity subordinada, exactamente una — ver abajo |
| `bloqueada` | bool | `true` tras 3 intentos fallidos consecutivos (RF-19, INV-ID-10) |
| `intentos_fallidos_login` | int | se resetea a 0 en cada login exitoso |
| `intentos_fallidos_password` | int | se resetea a 0 en cada `CambiarPassword` exitoso — contador independiente del de login |
| `bloqueada_hasta` | datetime? | `US-ADJ-60`: fin del bloqueo temporal del último Administrador operativo (INV-ID-21); `NULL` = bloqueo permanente o cuenta no bloqueada. Lo limpia `ResetearPassword` y el vencimiento perezoso |
| `deshabilitada` | bool | baja lógica manual del Administrador (`EliminarCuenta` con datos asociados); distinta de `bloqueada`. La revierte solo `activar()`, no un reseteo de contraseña ni una recuperación (INV-ID-18). Agregado en la estabilización de portales (2026-09-09/10); no figuraba en este modelo hasta `US-ADJ-59` |

**Invariantes:**
- **INV-ID-04:** `email` único en todo el sistema (sin distinción de rol) **y sin distinguir mayúsculas**: se guarda
  recortado y en minúsculas, con formato válido y hasta 255 caracteres (`normalizar_email`, `EmailInvalido`;
  `US-RT-04`, `IDE-DI-07`). La base lo exige con la restricción `usuario_email_minusculas`.
- **INV-ID-06:** `password_hash` nunca se persiste ni se expone en texto plano — solo bcrypt
  (`ADR-014`).
- **INV-ID-18 (`US-ADJ-59`):** una cuenta con `deshabilitada = true` no puede iniciar sesión, sin importar si la contraseña es correcta. El rechazo ocurre antes de verificar la contraseña y de mirar `bloqueada`, y no consume intentos fallidos. Las sesiones (JWT) ya emitidas viven hasta expirar (`ADR-013`).
- **INV-ID-19 (`US-ADJ-60`):** un `Usuario` con perfil `Administrador` nunca se elimina físicamente: `EliminarCuenta` siempre hace baja lógica (`deshabilitada = true`), tenga o no Comisiones creadas.
- **INV-ID-20 (`US-ADJ-60`):** debe existir siempre al menos un Administrador operativo (perfil `Administrador`, no deshabilitado, no bloqueado). No se puede deshabilitar al último (`UltimoAdministradorOperativoError`, `409`); dar de baja a uno ya deshabilitado o bloqueado es idempotente. Condición de carrera entre dos Administradores que se deshabilitan a la vez: aceptada a esta escala.
- **INV-ID-21 (`US-ADJ-60`, enmienda a INV-ID-10):** el bloqueo automático por intentos fallidos del último Administrador operativo es temporal y vence solo; el de cualquier otra cuenta es permanente hasta que un Administrador (o la recuperación, `US-ADJ-62`) la desbloquee.
- **INV-ID-09:** todo `Usuario` tiene exactamente un `perfil` (`Estudiante`, `Docente` o
  `Administrador`), asignado en el momento de creación y no reasignable en v1 (no hay RF de
  cambio de rol).

#### `Estudiante` (Entity, `id = usuario_id`, subordinada de `Usuario`)

Sin atributos propios: sus comisiones son sus **inscripciones** (`US-13.1.1`, `ADR-042`). El registro
por invitación crea la cuenta y su primera inscripción en la misma transacción; el autoregistro y el alta por el administrador crean la cuenta sin inscripciones (`US-13.2.1`).

- **INV-ID-05 — reemplazada por `ADR-042`** (decía que todo `Estudiante` tiene un único `comision_id`).

#### `Inscripción` (Entity, identificada por el par `estudiante_id` + `comision_id`)

| Atributo | Tipo | Notas |
|---|---|---|
| `estudiante_id` | referencia a `Estudiante` | |
| `comision_id` | referencia a `Comisión` | |
| `estado` | `activa` / `de_baja` | dejar la materia no borra la inscripción |
| `inscripta_en` | fecha y hora | se renueva al reactivarla |
| `baja_en`, `baja_por` | fecha y usuario, nulos mientras está activa | cuándo y quién la dio de baja |

- **INV-ID-25:** hay a lo sumo una inscripción por par estudiante–comisión; volver a la comisión que se dejó la reactiva.
- **INV-ID-26:** un estudiante tiene a lo sumo una inscripción activa en una comisión abierta y habilitada por materia (`YaCursaLaMateria`, 409). Una inscripción en una comisión cerrada no cuenta: así se recursa.
- **INV-ID-27:** solo se inscribe en una comisión abierta y habilitada, y solo se da de baja una inscripción activa (`InscripcionNoActiva`, 409).

**Inscripción por autoservicio (`US-13.2.2`).** `AnotarseEnComision(estudiante_id, comision_id)` agrega dos condiciones
antes de delegar en la inscripción común: la materia debe estar activa (`MateriaDeshabilitada`, 422) y la comisión debe
tener al menos un docente asignado (`ComisionSinDocente`, 422). Son reglas de esta vía, no de la `Inscripción`. La
consulta `ListarComisionesParaEstudiante` separa lo que el estudiante cursa de lo que se le ofrece y marca las comisiones
de una materia que ya cursa.

**Dejar la materia y cambiar de comisión (`US-13.2.3`).** `DejarLaMateria(estudiante_id, comision_id)` exige que la
comisión esté abierta y habilitada y que el estudiante no tenga en ella una evaluación sin terminar
(`TieneEvaluacionSinTerminar`, 409, con los títulos de las actividades; lo responde Actividad Evaluativa por
`EvaluacionConsultaPort`), y delega en la baja común. `CambiarDeComision(estudiante_id, comision_id)` recibe solo el
destino: la comisión de origen es la que cursa en esa materia (`NoCursaLaMateria`, 422, si no cursa ninguna). Bloquea al
estudiante y **valida todo antes de la primera escritura**, porque la unidad de trabajo también confirma ante un error de
dominio (`ADR-028`). Estas reglas son de la vía del estudiante, no de la `Inscripción`. Las cursadas anteriores son una
lectura (`CursadasAnterioresPort`): inscripciones de baja (`la_dejaste`) o en comisiones cerradas o dadas de baja
(`cerrada`), la más reciente primero.

#### `Docente` (Entity, `id = usuario_id`, subordinada de `Usuario`)

Sin atributos propios en v1 más allá de existir como tipo — es el actor real de
`GenerarInvitacion` (§3) y el elemento referenciado por `Comisión.docentes_asignados` (§4), en
vez de "un `Usuario` con `rol == docente`". Las comisiones que dicta se derivan de
`Comisión.docentes_asignados` (read model), no se duplican acá.

#### `Administrador` (Entity, `id = usuario_id`, subordinada de `Usuario`)

Sin atributos propios en v1 (gestión de cuentas es RF-03, Incremento 2) — existe como
concepto explícito, es el actor de `CrearComision` y `AsignarDocenteAComision` (§4).

### `Comisión` (Aggregate Root)

Resuelto con Víctor (hot spots 1 y 4): una Comisión es el espacio de dictado de una materia
— tiene horario, docentes asignados y estudiantes inscriptos. Puede haber más de una comisión
por materia.

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | |
| `materia_id` | UUID, referencia a `Materia` (BC Banco de Preguntas) | resuelto vía `MateriaPort` — sin import directo entre BCs, ver nota de alcance más abajo (`US-2.1.2`) |
| `horario` | string/estructura | sin más detalle requerido por RF-01/RF-02 |
| `administrador_id` | UUID, referencia a `Administrador` | quien creó la comisión (`CrearComision`) |
| `docentes_asignados` | lista de referencias a `Docente` (`Usuario.id` con perfil `Docente`) | mutada por `AsignarDocenteAComision` |
| `cerrada`, `cerrada_por`, `cerrada_en`, `reabierta_por`, `reabierta_en` | bool, referencias a `Docente` y fechas (nulas hasta que ocurre) | estado de cierre (`US-MF-04a`); distinto de `activa` (la baja lógica) y independiente de ella |

`estudiantes_inscriptos` **no** es estado propio de `Comisión` — es un read model derivado de las
inscripciones activas (`ADR-042`), para no mutar la `Comisión` cada vez que alguien se anota o la deja.

**Invariantes:**
- **INV-ID-07:** puede existir más de una `Comisión` para la misma materia.
- **INV-ID-08:** un docente debe estar en `docentes_asignados` de una `Comisión` para poder
  ejecutar `GenerarInvitacion` sobre ella — resuelve el hot spot 4 original.
- **INV-ID-24 (`US-MF-04a`):** una comisión cerrada no admite invitación individual ni grupal (`ComisionCerrada`, 422; el autoregistro ya no elige comisión desde `US-13.2.1`); solo se cierra una comisión activa, abierta y sin trabajo en curso, y solo se reabre una cerrada y activa. Cierre y reapertura registran quién y cuándo; solo los docentes asignados las ejecutan.
- **INV-ID-25 (`US-RT-05`, completa INV-ID-24):** una sola regla de alta, `Comision.exigir_admite_estudiantes()`: la comisión debe estar **activa y abierta** (`ComisionDeshabilitada` o `ComisionCerrada`, 422). La usan el registro por invitación (individual o grupal), la invitación individual y el link grupal. Una invitación emitida antes del cierre o de la baja deja de servir —sin crear la cuenta ni consumirse— y vuelve a servir si la comisión se reabre o reactiva y no venció.
- **INV-ID-26 (`US-RT-05`):** la invitación individual se relee bloqueando su fila antes de decidir (`SELECT ... FOR UPDATE`); con registros simultáneos con el mismo link solo uno crea la cuenta y los demás reciben `InvitacionYaUsada`. Un registro rechazado por correo o contraseña no gasta la invitación.
- **INV-ID-27 (`US-RT-05`):** una comisión se borra físicamente solo si no tiene estudiantes, invitaciones (de cualquier estado), actividades ni sesiones en vivo (no eliminadas, de cualquier estado); si tiene alguno, la baja es lógica y las invitaciones se conservan. Un estudiante que figura en el ranking de una sesión en vivo, igual que quien tiene evaluaciones, pasa a baja lógica.

**Comandos → Eventos (nuevos):**

| Comando | Actor | Evento | Excepciones |
|---|---|---|---|
| `CrearComision(materia_id, horario, administrador_id)` | Administrador | `ComisionCreada` | `MateriaNoExiste` (si `materia_id` no resuelve contra `MateriaPort`, `US-2.1.2`) |
| `AsignarDocenteAComision(comision_id, docente_id)` | Administrador | `DocenteAsignado` | `UsuarioNoEsDocente` |
| `CerrarComision(comision_id, docente_id)` | Docente asignado | — (estado de la comisión, sin evento) | `ComisionNoAutorizada`, `ComisionDeshabilitada`, `ComisionYaCerrada` (409), `ComisionConTrabajoEnCurso` (422, con cantidades) |
| `ReabrirComision(comision_id, docente_id)` | Docente asignado | — (estado de la comisión, sin evento) | `ComisionNoAutorizada`, `ComisionDeshabilitada`, `ComisionNoCerrada` (409) |
| `EliminarComision(comision_id)` | Administrador | — (borra, o `activa = false`) | `ComisionNoExiste`. Baja física solo si nada la usa; baja lógica (200) si tiene estudiantes, invitaciones, actividades o sesiones en vivo (`US-RT-05`) |

**Nota de alcance — BC:** `Comisión` se modela dentro de BC Identidad porque es este BC el
que necesita hacer cumplir INV-ID-08 y RF-01 (asignación automática de estudiante a
comisión). Resuelto en `US-2.1.2`: `Comisión.materia_id` referencia la `Materia` de BC Banco
de Preguntas a través de `MateriaPort` (`src/identidad/entities/ports/materia_port.py`),
implementado por un adapter in-process (`MateriaPortInProcess`) — nunca por import directo
entre BCs. Si más adelante otros BCs (Actividad Evaluativa) necesitan más que una referencia
por id a la comisión, se expone por puerto propio — no se duplica el aggregate.

### Value Objects

- **`Rol`** — `administrador | docente | estudiante` (RF-02). Ya no es un atributo propio de
  `Usuario` (§8) — se **deriva** del tipo concreto de `perfil` (`Estudiante → estudiante`,
  `Docente → docente`, `Administrador → administrador`). Determina qué endpoints puede invocar
  un `Usuario` (autorización RBAC, `ADR-007`) — el detalle de qué recurso corresponde a qué rol
  se especifica en las US de la Iteración 1, no en este modelo.
- **`JWT`** — no es parte del aggregate `Usuario`; se emite en el comando `IniciarSesion` con
  claim de `rol` (derivado del `perfil`), expira a las 8 horas por defecto (`US-12.1.3`; eran 60 minutos), sin refresh ni blacklist
  (`ADR-013`). No se persiste server-side (diseño stateless de `ADR-007`).

---

## 5. Hot spots — resueltos con Víctor (2026-07-17)

1. **¿Qué es "Comisión"?** Resuelto — es el espacio de dictado de una materia: horario,
   docentes asignados, estudiantes inscriptos; puede haber más de una comisión por materia.
   Modelada como aggregate `Comisión` dentro de este BC (§4).
2. **¿Los rechazos son eventos de dominio persistidos?** Resuelto — no. `RegistroRechazado` e
   intento de login fallido son excepciones de aplicación (4xx), no entran al Event Store. Sin
   RNF de auditoría/seguridad que lo exija en v1.
3. **¿Envío de email — mismo comando o policy separada?** Resuelto — mismo comando
   `GenerarInvitacion`, side-effect directo del handler. Sin desacoplar prematuramente (mismo
   criterio que `ADR-012` sobre no adelantar abstracciones).
4. **¿Se valida asignación docente↔comisión?** Resuelto — sí. Es justamente el dato que trae
   el aggregate `Comisión` (`docentes_asignados`, INV-ID-08).

## 6. Pregunta abierta — resuelta con Víctor (2026-07-17)

Al modelar `Comisión` como aggregate con lifecycle propio, faltaba definir quién la crea y
quién asigna docentes — ningún RF cubre alta de comisiones. Resuelto: el **Administrador**
crea Comisiones y asigna docentes, dentro del producto (no seed/fixture) — se agrega una nueva
US a la Iteración 1 (`US-1.1.0`, ver `docs/plans/inc1/inc1-candidatas.md`). Esto también fija
el actor de `AsignarDocenteAComision` (§4): **Administrador**, y agrega el comando
`CrearComision(materia, horario, administrador_id)` → evento `ComisionCreada`.

---

## 8. Ajuste de modelo — perfiles de rol como Entities (resuelto con Víctor, 2026-07-17)

Observación de Víctor sobre la primera versión: Estudiante y Docente son los usuarios reales
de la aplicación, con perfiles bien definidos — no estaban modelados como tales, solo como un
`Usuario` genérico con un VO `Rol` y atributos condicionales según el valor de ese VO (patrón
anémico). Resuelto: `Estudiante`, `Docente` y `Administrador` pasan a ser **Entities
subordinadas** de `Usuario` (id compartido, `id = usuario_id`, 1:1) — viven dentro del límite
de consistencia de `Usuario` en vez de como aggregates propios, porque siempre se crean
atómicamente junto con él y no hay un RF que requiera evolucionarlas de forma
transaccionalmente independiente todavía. Si en un incremento futuro (ej. Incremento 4,
Analytics) `Estudiante` necesita atributos o invariantes propias que no dependan del ciclo de
vida de `Usuario`, se reevalúa promoverla a aggregate root — no antes.

Cambios que esto produjo en el resto del modelo: `Usuario` deja de tener `rol` y `comision_id`
como atributos propios (§4); `Comisión.docentes_asignados` referencia `Docente` en vez de
`Usuario` genérico (§4); `Rol` pasa de atributo a VO derivado del tipo de `perfil` (§4,
"Value Objects").

---

## 9. Alta de usuario, ciclo de vida de credenciales y bootstrap (resuelto con Víctor, 2026-07-17)

Observación de Víctor: la invitación por link (RF-01) es la forma en que se registra un
**Estudiante**, no "la" forma general de alta de un `Usuario` — y el modelo tampoco
contemplaba las operaciones estándar de autenticación (cambio y recuperación de password).
Resuelto:

1. **Alta directa de usuario** — se agrega el comando `CrearUsuario(nombre, email, password,
   perfil)`, actor Administrador, que crea `Usuario` + el perfil indicado (`Docente`,
   `Administrador` o `Estudiante`) en la misma transacción (§3). Se implementa **ya en el
   Incremento 1**: sin esto, `US-1.1.0` no tiene forma de dar de alta al `Docente` que después
   asigna a una `Comisión` — `inc1-candidatas.md` se actualiza para incluirlo en `US-1.1.0`.
2. **Cambio de password** (`CambiarPassword`, self-service) — se modela (§3, "Diferidos"); en
   el momento de esta decisión (2026-07-17) todavía no tenía RF propio, resuelto después en
   §11 (RF-19). Sin US en el Incremento 1 — se implementa en el Incremento 2 junto a RF-03.
3. **Recuperación por olvido de password** (`ResetearPassword`) — mediada por Administrador,
   consistente con la letra de RF-03 ("el administrador puede... gestionar las cuentas para
   resolver problemas — bloqueos, recuperación"). Se modela (§3, "Diferidos") pero su US
   corresponde a RF-03, Incremento 2 — no self-service por email en v1.
4. **Bootstrap del primer Administrador** — problema de huevo-y-gallina: `CrearUsuario` lo
   ejecuta un Administrador, así que el primero no puede darse de alta a sí mismo por ese
   comando. Se crea por **seed/fixture fuera del producto** (script o migración de Alembic al
   desplegar el entorno), no por una Feature — mismo criterio que un superusuario de Django.
   Documentar la decisión operativa (candidato a ADR corto) cuando se implemente `US-1.1.0`.

---

## 11. RF-19 — Cambio de contraseña por el propio usuario (elicitado con Víctor, 2026-07-17)

`CambiarPassword` (punto 2 de §9) quedó modelado sin RF que lo sostuviera — se resolvió con
una sesión de elicitación dedicada (`elicitacion-rf`), agregando **RF-19** a `RF_v1.md`
(revisión 2026-07-17, documento no reescrito — solo se agrega el ítem nuevo). Resultado
incorporado al modelo (§3, "Diferidos", y atributos de `Usuario` en §4):

- Cualquier usuario autenticado cambia su propia contraseña (contraseña actual + nueva).
- Contraseña nueva: mínimo 8 caracteres — regla que también aplica a `CrearUsuario` y
  `RegistrarEstudiante` (INV-ID-11), no exclusiva de este flujo.
- 3 intentos fallidos **consecutivos** (se resetea a cero en cada acierto) bloquean la cuenta
  — tanto en `CambiarPassword` como en `IniciarSesion`, con contadores independientes
  (INV-ID-10).
- Desbloquear una cuenta y resetear su contraseña son la misma operación
  (`ResetearPassword`, actor Administrador) — no hay un comando separado de desbloqueo.
- Cambiar la contraseña no invalida el JWT en curso (sin blacklist, `ADR-013`).

`RF-19` se agrupa con `RF-03` en el Incremento 2 (mismo actor, mismo mecanismo de reseteo) —
no cambia el alcance del Incremento 1 (`inc1-candidatas.md` actualizado).

---

## 12. Próximo paso

Modelo completo (sin hot spots, preguntas abiertas ni observaciones de diseño pendientes) —
pasa a aprobación explícita de Víctor en el comentario de cierre de
https://github.com/vvalotto/cognion/issues/2 (DoD tipo `Modelado`, `WORKFLOW-DESARROLLO.md`
§2).

---

## 13. Ampliación — Identidad Autoservicio (Incremento 5-ADJ, `US-ADJ-32`)

> Origen: hallazgos de Identidad y cuentas relevados por Víctor en revisión manual
> (2026-09-12), agrupados en `docs/plans/inc5-adj/inc5-adj-candidatas.md`. Decisiones de
> producto ya confirmadas con Víctor antes de este modelo (recogidas ahí, no repetidas acá
> salvo donde afectan directamente el aggregate/invariante).

### 13.1 Actores (ampliación de §1)

| Actor | Rol en el BC |
|---|---|
| Cualquiera (sin autenticar) | Puede solicitar recuperación de contraseña y autoregistrarse como Docente o Estudiante — únicos dos comandos de este BC que no requieren `Usuario` autenticado ni invitación previa |

### 13.2 Comandos → Eventos (nuevos)

| Comando | Actor | Aggregate | Evento(s) | Excepciones |
|---|---|---|---|---|
| `SolicitarRecuperacionPassword(email)` | Sin autenticar | `TokenRecuperacionPassword` (crea) | `RecuperacionPasswordSolicitada` | Ninguna expuesta al llamante — ver INV-ID-17 (no filtrar existencia de cuenta) |
| `ConfirmarNuevaPassword(token, password_nueva)` | Sin autenticar | `TokenRecuperacionPassword` (consulta) → `Usuario` (muta) | `PasswordRecuperada`; además `CuentaDesbloqueada` si la cuenta estaba bloqueada (`US-ADJ-62`) | `TokenRecuperacionVencido`, `TokenRecuperacionInvalido`, `TokenRecuperacionYaUsado`, `PasswordDemasiadoCorta`/`PasswordSinComplejidadSuficiente` (INV-ID-11 ampliada) |
| `AutoregistrarDocente(nombre, email, password)` | Sin autenticar | `Usuario` + `Docente` (crea ambos, misma transacción) | `UsuarioAutoregistrado` | `EmailYaRegistrado`, `PasswordDemasiadoCorta`/`PasswordSinComplejidadSuficiente` (INV-ID-11 ampliada) |
| `AutoregistrarEstudiante(nombre, email, password)` | Sin autenticar | `Usuario` + `Estudiante` (crea ambos, misma transacción) | `UsuarioAutoregistrado` | `EmailYaRegistrado`, `PasswordDemasiadoCorta`/`PasswordSinComplejidadSuficiente` (INV-ID-11 ampliada) |

**Nota de diseño — dos comandos de autoregistro, no uno con `perfil` como parámetro:**
a diferencia de `CrearUsuario` (§3, un solo comando parametrizado por `perfil` porque el actor
—Administrador— ya está autenticado y autorizado para crear cualquier perfil), acá cada perfil
tiene su propia precondición de datos (`Estudiante` exige `comision_id`, `Docente` no admite
ninguno) — separar el comando evita un parámetro condicional y dos ramas de validación dentro
de un único handler. Ninguno de los dos admite perfil `Administrador` (INV-ID-15) — el
autoregistro es exclusivo de Docente y Estudiante, mismo alcance acordado con Víctor.

**Nota de diseño — recuperación reusa el envío de email de Notificaciones, no el de
`Invitación`:** `TokenRecuperacionPassword` es un aggregate nuevo, estructuralmente parecido a
`Invitación` (token, expiración, uso único), pero el email se envía a través de
`CanalEnvioPort`/`SmtpCanalEnvio` ya existente en BC Notificaciones (RF-14, `US-5.1.1`) en vez
del adaptador SMTP propio de BC Identidad que usa `GenerarInvitacion` (`ADR-012`) — decisión
de producto ya tomada: reusar el canal de prueba existente sin esperar la cuenta SMTP real de
producción (`CLAUDE.md`, ítem abierto). Esto es la primera vez que BC Identidad depende de un
puerto de BC Notificaciones — se resuelve igual que cualquier dependencia entre BCs (`ADR-006`,
puerto propio de Identidad hacia Notificaciones, adapter in-process), no por import directo.

### 13.3 Aggregate nuevo: `TokenRecuperacionPassword`

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | |
| `usuario_id` | referencia a `Usuario` | a quien pertenece |
| `token` | string único | enviado por email |
| `generado_en` | datetime | |
| `expira_en` | datetime | `generado_en + 1 hora` (INV-ID-13) — sensiblemente más corto que la invitación (7 días, `ADR-012`), acorde a que es un mecanismo de seguridad sobre una cuenta ya existente, no un alta nueva |
| `usado_en` | datetime \| null | se completa al confirmar |

**Invariantes:**
- **INV-ID-12:** a lo sumo un `TokenRecuperacionPassword` activo (sin usar y sin vencer) por
  `Usuario` — solicitar uno nuevo invalida cualquier token anterior sin usar del mismo
  `Usuario` (mismo criterio que evitar links de recuperación acumulados y válidos en
  simultáneo).
- **INV-ID-13:** `expira_en = generado_en + 1 hora`, calculado una sola vez al generar — sin
  extensión ni reenvío (mismo criterio de no-recuperación-de-la-recuperación que `ADR-012`
  aplica a la invitación).
- **INV-ID-17:** `SolicitarRecuperacionPassword` responde siempre con el mismo resultado
  exista o no una cuenta con ese email — no debe ser posible enumerar cuentas registradas
  probando emails contra este endpoint. Si el email no existe, no se genera token ni se
  envía nada, pero la respuesta al llamante es indistinguible del caso exitoso.

### 13.4 Cambios sobre `Usuario` y sus perfiles (ampliación de §4)

Sin atributos nuevos en `Usuario` — `ConfirmarNuevaPassword` reutiliza
`password_hash`/`validar_password_nueva` ya existentes y, desde `US-ADJ-62`, `resetear_password()`
(desbloquea y resetea contadores, sin tocar `deshabilitada`) (mismo método que `CambiarPassword` y
`ResetearPassword`, ahora con la regla ampliada de INV-ID-11). `AutoregistrarDocente`/
`AutoregistrarEstudiante` crean `Usuario` + perfil exactamente igual que `CrearUsuario` y
`RegistrarEstudiante` (misma transacción, mismas invariantes INV-ID-04/06/09) — la única
diferencia real es el actor (sin autenticar, no Administrador) y, para `Estudiante`, que
`comision_id` lo aporta el propio llamante en vez de derivarse de una `Invitación` ya validada
(INV-ID-05 se sigue cumpliendo: el `Estudiante` creado tiene `comision_id` desde el alta).

**Invariantes nuevas:**
- **INV-ID-14** *(derogada por `US-13.2.1`: el autoregistro ya no recibe `comision_id`)*: `AutoregistrarEstudiante` exige que `comision_id` corresponda a una
  `Comisión` existente — mismo chequeo que ya hace `RegistrarEstudiante` indirectamente vía la
  `Invitación` (acá no hay invitación de por medio, así que se valida directo contra
  `Comisión`).
- **INV-ID-15:** el autoregistro no admite perfil `Administrador` — solo `Docente` o
  `Estudiante` tienen comando de autoregistro propio.
- **INV-ID-16:** una cuenta creada por `AutoregistrarDocente`/`AutoregistrarEstudiante` queda
  activa de inmediato (`bloqueada = false`, sin estado "pendiente de aprobación" ni
  verificación de email) — mismo criterio de confianza que el resto del sistema (docente
  único, entorno controlado). El autoregistro **convive** con la invitación existente
  (`GenerarInvitacion`/`RegistrarEstudiante`, §3) y con el alta directa por Administrador
  (`CrearUsuario`, §9) — no los reemplaza; son tres vías de alta independientes que conviven.

**INV-ID-11 (ampliada):** toda contraseña nueva (`CrearUsuario`, `RegistrarEstudiante`,
`CambiarPassword`, `ResetearPassword`, y ahora `ConfirmarNuevaPassword`,
`AutoregistrarDocente`, `AutoregistrarEstudiante`) debe cumplir: mínimo 12 caracteres (sube de
8) **y** al menos una mayúscula, un número y un símbolo. Regla única y transversal a los 7
comandos que fijan contraseña — no hay variantes por comando ni por rol.

### 13.5 Nota de alcance — relación con `ADR-012`

`ADR-012` describe "rechazo sin recuperación automática" para la **invitación** (un link
vencido no se reenvía ni se extiende) — no tiene relación con la recuperación de **contraseña**
modelada acá (una cuenta ya existente que su dueño no puede acceder). No hay contradicción,
pero el nombre corto "recuperación" es ambiguo entre ambos conceptos.

**Resuelto en la Iteración 5 (`US-ADJ-52`, 2026-09-16):** nota aclaratoria agregada
directamente en `ADR-012` (sección "Nota de alcance") sin reabrir la decisión original. El
autoregistro (§13.2) quedó documentado como decisión arquitectónica propia en `ADR-020`.

### 13.6 Próximo paso

Ampliación del modelo completa — pasa a aprobación explícita de Víctor en el comentario de
cierre del Issue [#318](https://github.com/vvalotto/cognion/issues/318) (`US-ADJ-32`, DoD tipo
`Modelado`, `WORKFLOW-DESARROLLO.md` §2). Habilita `US-ADJ-34` (wireframes) y las Iteraciones
1-3 de `docs/plans/inc5-adj/inc5-adj-candidatas.md`.
