# BC Identidad — Wireframes: Registro, Login y Alta de Docente

> Estado documental: **vigente — aprobado por Víctor (US-1.0.2, Issue #4, cerrado 2026-07-18).**
> Usado como input de las specs US-IEDD de la Iteración 1 (`docs/specs/inc1/US-1.1.0`,
> `US-1.1.2`, `US-1.1.3`, `US-1.1.4`).
>
> Fuente: `docs/rf/RF_v1.md` (RF-01, RF-02), `docs/design/domain/BC-identidad-modelo.md`
> (comandos `RegistrarEstudiante`, `IniciarSesion`, `CrearUsuario`), `ADR-012` (invitación).
>
> Prototipo: `docs/design/ux/prototipos/identidad-registro-login.html` — navegable, 7 pantallas.

---

## 1. Identidad visual

Sin marca propia de Cognión definida a la fecha. Se tomó como referencia el sitio institucional
de la Facultad de Ingeniería (UNER) — mismo contexto académico donde se despliega el sistema —
para no partir de cero y anticipar consistencia con la identidad de la facultad:

| Token | Valor | Origen |
|---|---|---|
| Azul primario | `#1D75B5` | Barra superior y marca de ingenieria.uner.edu.ar |
| Verde de acento | `#53AA74` | Color de links e íconos de acción del sitio de referencia |
| Texto | `#2B2B2B` (primario) / `#707070` (secundario) | Gris de cuerpo de texto del sitio de referencia |
| Tipografía | Roboto | Tipografía del sitio de referencia |
| Marca | Isotipo propio (círculo azul con dos trazos tipo "onda", azul/verde) + wordmark "Cognión" | Diseño propio — **no reproduce el isotipo de la UNER**, solo su lógica cromática |

Esta paleta es un punto de partida operativo para no bloquear el desarrollo del frontend — no
reemplaza una definición de marca formal de Cognión, que puede revisarse en un incremento
dedicado a identidad visual sin impacto funcional.

---

## 2. Pantallas

### 2.1 Login (`#login` en el prototipo)

**Actor:** Docente, Administrador o Estudiante ya registrado.
**Comando:** `IniciarSesion(email, password)`.

| Elemento | Detalle |
|---|---|
| Campos | Email, Contraseña |
| Acción primaria | "Ingresar" |
| Sin | Link "olvidé mi contraseña" — no existe recuperación self-service en v1 (RF-03/RF-19 son Incremento 2, mediados por Administrador) |
| Sin | Cualquier mención a estado de cuenta bloqueada — RF-19/INV-ID-10 se diseña en Incremento 2 |

### 2.2 Login — error (`#login-error`)

**Evento:** `CredencialesInvalidas`.

| Elemento | Detalle |
|---|---|
| Mensaje | "Email o contraseña incorrectos" — genérico, no distingue si el email existe o no (no filtrar existencia de cuentas) |
| Campos | Se mantienen con el valor ingresado (excepto que la contraseña se re-solicita vacía en la implementación real; el prototipo la muestra con placeholder por claridad visual) |

> **Enmienda 2026-11-08 (Inc.9 It.2, `US-ADJ-69`):** el mensaje del 1.º fallo sigue siendo genérico. A partir del 2.º fallo ver §2.2b, que **sí** revela que la cuenta existe (trade-off aceptado, ver abajo).

### 2.2b Login — te queda 1 intento (`#login-aviso`) — `US-ADJ-69`

**Origen:** observación O-1 de la UAT del 7-ADJ (#502). Decisión de Víctor del 2026-11-08 (#593): avisar antes del bloqueo.
**Evento:** `CredencialesInvalidas` con el 2.º fallo consecutivo (el 3.º bloquea la cuenta, INV-ID-10).

| Elemento | Detalle |
|---|---|
| Cuándo aparece | Solo tras el **2.º** fallo consecutivo de una cuenta existente. El 1.º fallo muestra el mensaje genérico de §2.2 |
| Mensaje | "Email o contraseña incorrectos" + "Te queda 1 intento antes del bloqueo de la cuenta." |
| Ayuda | Link "recuperala por email" hacia `/recuperar-password`, que además desbloquea la cuenta (`US-ADJ-62`) |
| Mismo patrón que | `CambiarPassword` ("Intentos restantes antes del bloqueo: N."), `US-2.2.8` |
| Campos | Igual que §2.2 |
| Sin | Contador en el 1.º fallo ni "te quedan 2 intentos": solo el último intento, para no dar más información de la necesaria |

**Trade-off de seguridad (aceptado por Víctor el 2026-11-08):** hasta ahora un email inexistente y una contraseña incorrecta respondían igual, así que no se podía saber si una cuenta existe. Este aviso aparece **solo en cuentas que existen**, así que permite distinguirlas. El bloqueo del 4.º intento ya filtraba la existencia de la cuenta. A esta escala (uso interno, 30 a 60 alumnos por comisión) se acepta. Queda fuera de alcance simular el aviso para emails inexistentes.

### 2.2c Login — sesión vencida (`#login-sesion-vencida`) — `FE-03`

**Origen:** candidato de `AQ-04` (Incremento 12). Aprobado por Víctor el 2026-12-03.
**Cuándo:** el servidor rechaza una sesión que estaba abierta (401, o cierre del canal de la sesión en vivo).

| Elemento | Detalle |
|---|---|
| Mensaje | "Tu sesión venció" + "Ingresá de nuevo para volver a la pantalla donde estabas." |
| Estilo | Informativo (azul), no de error |
| Campos | Igual que §2.1 |
| Si el reingreso falla | Se muestra solo el error de §2.2 / §2.2b; la pantalla de origen se conserva |
| Al reingresar | Con la **misma cuenta** se vuelve a la pantalla de origen; con otra cuenta, a Inicio |
| No aparece | Al cerrar sesión a mano, al entrar sin sesión ni con una contraseña incorrecta |
| No se recupera | Lo escrito en un formulario sin guardar |

### 2.3 Registro — link válido (`#registro`)

**Actor:** Estudiante.
**Comando:** `RegistrarEstudiante(token, nombre, email, password)`.

| Elemento | Detalle |
|---|---|
| Contexto visible | Tag con la comisión a la que se va a unir (`comisión.materia` + identificador), tomada del `token` de la URL — refuerza que la asignación es automática (RF-01, INV-ID-05) |
| Campos | Nombre completo, Email, **Repetir email**, Contraseña, Confirmar contraseña |
| Validación de email | **Repetir email** debe coincidir con Email (sin espacios en los bordes y sin distinguir mayúsculas); "Los emails no coinciden." antes de enviar — mismo criterio que el autoregistro (`wireframes-identidad-autoservicio.md` §5.2, hallazgo #5 de la UAT de `v0.9.0`) |
| Validación de contraseña | **Enmienda 2026-11-08:** la política vigente es INV-ID-11 ampliada (`US-ADJ-36`): 12 caracteres, una mayúscula, un número y un símbolo, no "mínimo 8" como decía este documento. El checklist en vivo ya existe en la aplicación. Confirmar contraseña debe coincidir — validación de cliente antes de enviar; la regla de negocio la aplica el backend |
| Envío | **Enmienda 2026-11-08 (#605 Parte A, spike #595):** "Crear cuenta" queda deshabilitado mientras falte una regla del checklist, con la leyenda "Completá los requisitos de la contraseña para continuar." (ver `#registro-requisitos` en el prototipo) |
| Errores del servidor | **Enmienda 2026-11-08 (#605 Parte A):** el recuadro de error sigue arriba del formulario, pero al aparecer la pantalla se **desplaza hasta él y le da el foco** (en un celular el botón está debajo del pliegue y el error quedaba fuera de la vista). Si el `422` trae el detalle como lista (validación del formulario del servidor), se muestra un mensaje legible en español en vez de "Error inesperado." |
| Acción primaria | "Crear cuenta" |
| Link secundario | "¿Ya tenés cuenta? Iniciar sesión" — cubre el caso de que alguien reabra un link de invitación después de haberse registrado |

### 2.4 Registro — link vencido/inválido (`#registro-error`)

**Evento:** `RegistroRechazado` (`InvitacionVencida`, `InvitacionInvalida` o `InvitacionYaUsada`).

| Elemento | Detalle |
|---|---|
| Mensaje | Según el motivo (ver tabla de abajo) + "pedile a tu docente un link nuevo" |
| Acción | Indica que el docente debe generar un nuevo link — sin mecanismo de reenvío/extensión en la UI |
| Sin | Formulario de registro — no se muestran campos, para no sugerir que se puede completar el registro de todos modos |

**Enmienda 2026-11-08 (Inc.9 It.2, `US-ADJ-67`):** con el link grupal el motivo importa, porque cambia lo que el estudiante debe hacer. La pantalla distingue cuatro motivos (el prototipo los alterna con botones; la aplicación muestra el que informa el servidor):

| Motivo | Título | Orientación |
|---|---|---|
| Venció | "Este link venció" | El docente lo generó con una duración limitada y ya terminó; pedile uno nuevo |
| Desactivado | "Este link fue desactivado" | El docente lo desactivó; pedile uno nuevo |
| Ya usado (invitación individual anterior) | "Este link ya fue utilizado" | Si ya te registraste, iniciá sesión; si no, pedile uno nuevo |
| No es correcto | "Este link no es correcto" | Revisá que copiaste el link completo o pedile uno nuevo |

Reemplaza la decisión anterior de mostrar el mismo mensaje para los tres casos. Los links individuales ya emitidos siguen valiendo hasta que venzan, por eso "ya usado" se mantiene.

### 2.5 Registro — éxito (`#registro-exito`)

**Eventos:** `InvitacionAceptada`, `UsuarioRegistrado`.

| Elemento | Detalle |
|---|---|
| Confirmación | Nombre de la comisión asignada, para reforzar que la asignación fue automática e inmediata |
| Acción primaria | "Iniciar sesión" — el registro no autentica automáticamente (decisión de simplicidad, sin login automático post-registro en v1) |

### 2.6 Admin — Alta de Docente (`#alta-docente`)

**Actor:** Administrador autenticado.
**Comando:** `CrearUsuario(nombre, email, password, perfil=Docente)` — parte de US-1.1.0.

| Elemento | Detalle |
|---|---|
| Contexto | Header de aplicación (distinto del header de auth): marca + usuario autenticado, breadcrumb "Cuentas › Nuevo Docente" |
| Perfil | Fijo en "Docente" (tag informativo, no editable) — **esta pantalla no ofrece elegir otro perfil**; alta de Administrador queda fuera de alcance de este wireframe |
| Campos | Nombre completo, Email, Contraseña temporal, Confirmar contraseña |
| Copy de ayuda | Aclara que la contraseña es temporal y que el docente la usa para generar invitaciones — sin prometer cambio de contraseña self-service (eso es RF-19, Incremento 2) |
| Acciones | "Crear cuenta de Docente" (primaria) / "Cancelar" (vuelve a login en el prototipo; en la app real vuelve al listado de cuentas) |
| Fuera de alcance de esta pantalla | Asignación a comisión (`AsignarDocenteAComision`) — comando separado, no se modela su UI en esta US |

### 2.7 Admin — Docente creado (`#alta-docente-exito`)

**Evento:** `UsuarioCreado`.

| Elemento | Detalle |
|---|---|
| Confirmación | Nombre y email del Docente creado |
| Aclaración | "Todavía no está asignado a ninguna comisión" — deja explícito que falta el paso de `AsignarDocenteAComision`, para que no se lea como flujo completo |
| Acción | "Dar de alta otro Docente" — flujo pensado para altas en lote al arrancar una comisión |

---

## 3. Responsive

RNF Usabilidad, escenario 1 (PC, tablet, smartphone; browsers vigentes). Las pantallas de
auth (login, registro) usan una tarjeta centrada de ancho máximo 420px que se adapta a
pantalla completa por debajo de 480px (sin bordes redondeados, ocupa el viewport). Las
pantallas de administración (`alta-docente`, `alta-docente-exito`) usan un layout de una sola
columna con ancho máximo de contenido — no requieren layout de grilla en esta iteración porque
no hay tablas ni datos tabulares todavía (eso corresponde al listado de cuentas, fuera de
alcance de esta US).

No aplica el escenario 2 de RNF Usabilidad (legibilidad en proyección de aula) — es específico
de las pantallas de sesión en vivo (Incremento 6), no de estas pantallas de identidad.

---

## 4. Fuera de alcance de este wireframe

- Alta de Administrador (decisión explícita de Víctor en la revisión de este artefacto).
- Cambio de contraseña (RF-19) y reseteo/desbloqueo por Administrador (RF-03) — Incremento 2.
- Estado de "cuenta bloqueada" en login (INV-ID-10) — depende de RF-19/RF-03, Incremento 2.
- Listado y gestión de cuentas existentes (tabla, edición, baja) — RF-03, Incremento 2.
- Asignación de Docente a Comisión (`AsignarDocenteAComision`) y creación de Comisión
  (`CrearComision`) — mismo US-1.1.0 a nivel de dominio, pero sin wireframe propio todavía;
  se decide si necesita UI dedicada o alcanza con un flujo simple al escribir la spec de
  US-1.1.0.

---

## 5. Próximo paso

Prototipo y spec completos — pasan a aprobación explícita de Víctor en el comentario de cierre
de https://github.com/vvalotto/cognion/issues/4 (DoD tipo `Modelado`,
`docs/plans/WORKFLOW-DESARROLLO.md` §2).

---

## 6. Cierre y reapertura de una comisión (`US-MF-04a`)

> Aprobado por Víctor el 2026-12-06. Prototipo:
> [`identidad-cierre-comision.html`](prototipos/identidad-cierre-comision.html) (7 pantallas y 2 confirmaciones).
> Si el prototipo y este texto se contradicen, manda el prototipo y se corrige el texto.

### 6.1 Docente — comisión abierta (`#abierta`)

Detalle de la comisión (`ComisionDetalleDocente`). Se suma una tarjeta «Estado de la comisión» con la etiqueta
«Abierta» y el botón «Cerrar comisión» (borde rojo, sin relleno: es seria pero reversible). El resto de la pantalla
no cambia. El botón abre una confirmación que enumera los efectos (no se crean actividades ni sesiones, los
estudiantes no inician ni se unen, no reciben avisos) y aclara que los estudiantes siguen viendo sus resultados y
que se puede reabrir. Acciones: «Cancelar» y «Cerrar comisión» (rojo).

### 6.2 Docente — no se puede cerrar (`#bloqueado`)

Aviso rojo («No se puede cerrar la comisión todavía») con cuántas evaluaciones en curso o suspendidas y cuántas
sesiones en vivo en espera o en curso hay, y un enlace a la sesión. Desde `US-RT-03` suma una línea con cuántas actividades de la comisión siguen abiertas o programadas («esperá a que terminen, cerralas o eliminalas»). Solo cantidades, no nombres. Queda hasta que se
vuelve a intentar.

### 6.3 Docente — comisión cerrada (`#cerrada`)

- Etiqueta «Cerrada» junto al título; franja gris con «Cerrada por {nombre} el {fecha y hora}» y «Los estudiantes
  siguen viendo sus resultados».
- «Reabrir comisión» (secundaria) con confirmación: «Los estudiantes podrán iniciar actividades y unirse a sesiones
  otra vez. Queda registrado quién la reabrió y cuándo».
- «+ Nueva sesión en vivo» deshabilitada, con el motivo.
- El link de invitación grupal **no se puede generar** mientras la comisión está cerrada (decisión del 2026-12-06).

### 6.4 Docente — reabierta (`#reabierta`)

Aviso verde «La comisión se reabrió» y, en la tarjeta de estado, «Reabierta por {nombre} el {fecha}» junto con la
fecha del último cierre. Sin motivo ni historial.

### 6.5 Docente no asignado (`#otro`)

Aviso rojo «No estás asignado a esta comisión: no podés cerrarla ni reabrirla» (el mismo texto del link de
invitación).

### 6.6 Estudiante — comisión cerrada (`#est`)

Franja amarilla «Tu comisión está cerrada»: no puede iniciar actividades ni unirse a sesiones en vivo, y sigue viendo
sus resultados y constancias. «Iniciar» y «Unirme» quedan deshabilitados con la etiqueta «Comisión cerrada». Lo ya
finalizado conserva «Ver revisión» y la descarga del PDF. Si llega por un enlace directo, el servidor rechaza y la
pantalla muestra el mismo aviso.

### 6.7 Administrador — lista de comisiones (`#admin`)

Columna «Estado» con «Abierta», «Cerrada» o «Deshabilitada» (estados distintos). Sin botones de cerrar ni reabrir.

### 6.8 Responsive y accesibilidad

- Las confirmaciones son diálogos modales (`role="dialog"`, `aria-modal`), se cierran con `Esc` y devuelven el foco al
  botón que los abrió.
- Los avisos usan `role="alert"` (errores) o `role="status"` (confirmaciones e información).
- En celular, la tarjeta de estado apila texto y botón, y el botón ocupa todo el ancho.

---

## 7. Resultado final y reporte de la comisión (`US-MF-04b`)

> Aprobado por Víctor el 2026-12-07. Prototipo:
> [`identidad-resultado-final-comision.html`](prototipos/identidad-resultado-final-comision.html) (4 pantallas).
> Si el prototipo y este texto se contradicen, manda el prototipo y se corrige el texto.

### 7.1 Comisión abierta (`#s1`)

El detalle de la comisión no cambia y **no muestra** ninguna sección de resultado: no hay vista previa. El resultado
aparece cuando la comisión está cerrada.

### 7.2 Comisión cerrada (`#s2`)

Debajo de la franja de cierre, la tarjeta «Resultado final»: política y versión («ponderada-v1»), pesos en
palabras («evaluaciones 50 % + sesiones en vivo 50 %»), fecha y hora de cálculo, y «Descargar reporte PDF» (primaria).
Aviso verde: los resultados quedaron fijados al cierre y se recalculan si se reabre y se vuelve a cerrar. Tabla
con estudiante, evaluaciones, en vivo y final (una decimal, coma decimal, alineada a la derecha, final en negrita).
«—» significa que no hay dato de ese componente y su peso pasó al otro; «0,0» es que faltó o no sumó. Si la comisión
no tuvo sesiones en vivo, un texto lo dice y el final es el de las evaluaciones.

### 7.3 Calculando, error y sin estudiantes (`#s3`)

El primer pedido calcula: el botón pasa a «Calculando…» deshabilitado. Si falla, aviso rojo `role="alert"` con
«Reintentar». Una comisión sin estudiantes deshabilita el botón con el motivo.

### 7.4 PDF (`#s4`)

Encabezado con materia, comisión, cierre y cálculo; párrafo «Cómo se calculó»; tabla ordenada por nombre, con
encabezado repetido en cada página; actividades y sesiones consideradas; pie con identificador del reporte, hora
de generación (UTC-3) y numeración. Archivo `reporte-comision-{horario}.pdf`.

### 7.5 Responsive y accesibilidad

La tabla se desplaza horizontalmente en celular; el botón ocupa todo el ancho. Los estados usan `role="status"` o
`role="alert"`. Los números llevan separador decimal «,» y los guiones «—» tienen texto accesible «sin dato».

## 8. Parámetros del cálculo del resultado final (`US-MF-04c`)

> Aprobado por Víctor el 2026-12-07. Prototipo:
> [`identidad-parametros-del-calculo.html`](prototipos/identidad-parametros-del-calculo.html) (4 pantallas).
> Si el prototipo y este texto se contradicen, manda el prototipo y se corrige el texto.

### 8.1 Comisión abierta (`#s1`)

Debajo de «Estado de la comisión», la tarjeta «Cálculo del resultado final»: peso de las evaluaciones en porcentaje
entero (el de las sesiones en vivo se muestra calculado), tratamiento de la evaluación no realizada («Cuenta 0 en el
promedio» o «No se promedia»), «Guardar» (primaria) y «Ver vista previa». Una comisión nueva muestra 50 % y «Cuenta 0».
Reemplaza a §7.1 en lo que decía que la comisión abierta no muestra nada del resultado.

### 8.2 Vista previa (`#s2`)

Calcula con los valores del formulario, guardados o no (la tabla es la de §7.2), y con lo entregado hasta ese momento. Aviso ámbar que dice
que no es el resultado final, con qué valores se calculó, que solo cuentan las actividades terminadas (`US-RT-03`) y que las evaluaciones en curso no cuentan. Misma tabla que
§7.2. Al cambiar un valor la tabla se oculta. Sin estudiantes: el texto de §7.3.

### 8.3 Guardado y errores (`#s3`)

Confirmación `role="status"`. Un valor fuera de 0 a 100 o no entero marca el campo y deshabilita los dos botones. Falla al
guardar o al calcular: aviso rojo `role="alert"`; el formulario conserva lo escrito.

### 8.4 Comisión cerrada (`#s4`)

Sin formulario. La línea de la tarjeta «Resultado final» (§7.2) suma el tratamiento de la no realizada. Para cambiar los
parámetros hay que reabrir.
