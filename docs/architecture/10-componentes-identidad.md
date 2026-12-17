# 10 Componentes — Identidad (C4 nivel 3)

> Vista contrastada con el código de la versión `1.0.0` (Incremento 10.1, Fase 2) y revisada contra `78b9179` el 2026-12-08 (`docs/revision-tecnica-2026-12/identidad/`). Plantilla: `_plantilla-vista.md`.

## Propósito
Mostrar cómo está armado por dentro el BC Identidad: cuentas, comisiones, invitaciones, autenticación y recuperación de contraseña.

## Interesados
**Mantenedor** (dónde tocar para cambiar una regla de cuentas o de acceso) y **materia** (ejemplo de un BC genérico con reglas de seguridad).

## Para leer esta vista
Identidad es el único BC que **autentica** y emite el JWT. Los demás BC no implementan autenticación: verifican el token con `shared/` (`ADR-019`) y consultan a Identidad por datos (comisiones, usuarios) con puertos propios. Es el BC con más casos de uso (30) y el que más proveedores y consumidores tiene.

## Alcance
Estructura interna, API pública y dependencias. El modelo de dominio con sus invariantes (`INV-ID-*`) está en `docs/design/domain/BC-identidad-modelo.md`; las tablas, en `24a-modelo-datos-identidad.md`.

## Fuentes
`src/identidad/`, `ADR-007`, `012`, `013`, `014`, `016`, `019`, `020`, `026`, `027`, `pyproject.toml` (`[tool.importlinter]`).

## Diagrama
```mermaid
flowchart TB
    subgraph fw["frameworks"]
        r["Routers FastAPI
        login · usuarios · comisiones
        cierre de comisión · invitaciones · registro
        autoregistro · recuperación"]
        sec["security/
        PasswordHasher bcrypt async"]
        smtp["smtp/
        NotificadorSmtp (invitaciones)"]
        cli["cli/
        bootstrap_administrador"]
        gw["repositories/ (7)"]
        ad["adapters/
        canal de recuperación"]
        con["conexiones
        MATERIAS · EVALUACIONES"]
        db["db/models.py
        7 tablas + comision_docentes"]
    end
    subgraph ia["interface_adapters"]
        ctl["controllers (13)
        presenters"]
    end
    subgraph uc["use_cases (32)"]
        u["sesión y bloqueo · cuentas
        comisiones (alta, cierre y reapertura)
        invitaciones · registro · recuperación"]
    end
    subgraph en["entities"]
        e["Usuario (Admin/Docente/Estudiante)
        Comision · Invitacion
        BloqueoCuenta · TokenRecuperacion"]
        p["ports/ (12)"]
    end
    banco["Banco de Preguntas"]
    act["Actividad Evaluativa"]
    notif["Notificaciones"]

    r --> ctl --> u --> p
    u --> e
    gw -. implementa .-> p
    sec -. implementa .-> p
    smtp -. implementa .-> p
    ad -. implementa .-> p
    gw --> db
    cli --> u
    con --> p
    banco -. contesta vía src/composicion .-> con
    act -. contesta vía src/composicion .-> con
    ad --> notif
```

## Elementos

| Capa | Elemento | Responsabilidad |
|---|---|---|
| entities | `Administrador`, `Docente`, `Estudiante` | Perfiles sobre `Usuario` (tabla `usuario` con tablas de perfil) |
| entities | `Comision` | Curso de una materia, con docentes asignados y estado activa o inactiva |
| entities | `Invitacion` | Link de registro: individual o **grupal** (vencimiento de 15 min, 1 h o 1 día, revocable, con contador de usos; `ADR-027`) |
| entities | `bloqueo_cuenta` | Bloqueo de la cuenta tras el 3.er fallo consecutivo: **permanente** (se levanta con el reseteo del administrador o al confirmar una recuperación de contraseña), salvo el último administrador operativo, que queda bloqueado solo 15 minutos por defecto para que el sistema no quede sin quien lo opere (`INV-ID-10`, `20`, `21`) |
| entities | `TokenRecuperacionPassword` | Recuperación por autoservicio |
| use_cases | `iniciar_sesion`, `politica_bloqueo` | Login, aviso "te queda 1 intento" y bloqueo |
| use_cases | `crear_usuario`, `listar_cuentas`, `obtener_cuenta`, `editar_cuenta`, `eliminar_cuenta`, `activar_cuenta`, `resetear_password`, `cambiar_password`, `bootstrap_administrador` | Cuentas y primer administrador |
| use_cases | `listar_comisiones_de_materia`, `listar_estudiantes_de_comision`, `obtener_comision` | Consultas de comisiones con la autorización del docente (`US-12.2.4`, antes lógica de un controller) |
| use_cases | `crear_comision`, `editar_comision`, `eliminar_comision`, `activar_comision`, `asignar_docente_a_comision`, `autorizacion_comision` | Comisiones y quién está asignado |
| use_cases | `generar_invitacion`, `generar_invitacion_grupal`, `obtener_invitacion`, `obtener_ultima_invitacion_grupal`, `revocar_invitacion_grupal`, `registrar_estudiante`, `registrar_estudiante_con_materia` | Invitaciones y registro |
| use_cases | `autoregistrar_docente`, `autoregistrar_estudiante`, `listar_materias_del_estudiante` | Autoservicio y portal de entrada |
| use_cases | `listar_comisiones_para_estudiante`, `anotarse_en_comision` | «Mis materias»: qué cursa y qué comisiones se le ofrecen, e inscripción por autoservicio (`US-13.2.2`) |
| use_cases | `dejar_la_materia`, `cambiar_de_comision` | «Mis materias»: baja por el propio estudiante y cambio de comisión dentro de una materia (`US-13.2.3`) |
| use_cases | `solicitar_recuperacion_password`, `confirmar_nueva_password` | Recuperación de contraseña |
| (raíz del BC) | `publico.py`: `ComisionesDeIdentidad`, `CuentasDeIdentidad` y sus tipos | Interfaz que otros BC pueden importar, separada en comisiones y cuentas (`ADR-033`, `ADR-034`, `US-12.4.2`) |
| frameworks | `conexiones.py`: `MATERIAS` y `EVALUACIONES` | Declara lo que Identidad necesita de Banco y de Actividad Evaluativa; lo registra `src/composicion/` al armar la aplicación (`ADR-033`, `US-12.4.3`) |
| entities/ports | Puertos: repositorios (usuario, comisión, invitación, token), consultas (`ComisionQueryPort`, `ComisionesAbiertasPort`, `CursadasAnterioresPort`, `CuentaQueryPort`, `NombreUsuarioQueryPort`), `PasswordHasherPort`, `NotificadorPort`, `CanalRecuperacionPort`, `MateriaPort`, `EvaluacionConsultaPort` | Contratos hacia persistencia, seguridad y otros BC |
| interface_adapters | Controllers y `presenters/identidad_presenter` | Delegan en casos de uso y devuelven tipos de salida (`ADR-031`) |
| frameworks | `PasswordHasher` | bcrypt en un ejecutor propio, para no bloquear el event loop (`ADR-014`, `US-ADJ-63`) |
| frameworks | `NotificadorSmtp` | Correo de invitación, adaptador propio (`ADR-012`) |
| frameworks | CLI `bootstrap_administrador` | Primer administrador al instalar (`ADR-016`) |

## Rutas públicas
Bajo `/api`. "Autenticado" = cualquier usuario con token válido.

| Ruta | Quién |
|---|---|
| `POST /identidad/login` | Público |
| `GET /identidad/invitaciones/{token}`, `POST /identidad/registro` | Público (con token de invitación) |
| `POST /identidad/autoregistro/{docente,estudiante}` | Público |
| `POST /identidad/recuperar-password/{solicitar,confirmar}` | Público |
| `PUT /usuarios/me/password` | Autenticado |
| `GET /identidad/estudiante/materias`, `GET /identidad/estudiante/comisiones`, `POST /identidad/estudiante/inscripciones`, `POST /identidad/estudiante/inscripciones/cambio`, `DELETE /identidad/estudiante/inscripciones/{comision_id}` | Estudiante (siempre sobre sí mismo: el id sale del token) |
| `POST /usuarios`; `GET/PATCH/DELETE /usuarios[/{id}]`; `POST /usuarios/{id}/{resetear-password,activar}` | Administrador |
| `POST/PATCH/DELETE /comisiones[/{id}]`, `POST /comisiones/{id}/{activar,docentes}` | Administrador |
| `GET /comisiones/{id}`, `GET /comisiones/{id}/estudiantes`, `GET /materias/{id}/comisiones` | Docente o administrador |
| `POST /comisiones/{id}/invitaciones` (individual) | Docente |
| `POST /comisiones/{id}/invitaciones-grupales`, `GET …/ultima`, `POST …/{id}/revocar` | Docente asignado a la comisión (si no, 403); el administrador no |

## Relaciones con otros BC
| Hacia | Qué | Mecanismo |
|---|---|---|
| Banco de Preguntas | Validar que una materia exista y su nombre | `MateriaPort`, que Banco contesta por `banco_preguntas.publico` conectado desde `src/composicion/` (`US-12.4.3`) |
| Actividad Evaluativa | Saber si un estudiante tiene evaluaciones o participó en una sesión en vivo (baja de cuenta), si una comisión tiene actividades o sesiones (baja de comisión) y el trabajo en curso (cierre de comisión) | `EvaluacionConsultaPort`, que contesta `actividad_evaluativa.publico` conectado desde `src/composicion/` (`US-12.4.3`) |
| Notificaciones | Enviar el correo de recuperación | `CanalRecuperacionPort` → interfaz pública `notificaciones.publico` (`US-12.4.3`) |
| **Lo consumen** Actividad Evaluativa, Analytics y Banco | Comisiones, asignación de docentes, estudiantes y nombres | **Interfaz pública** `identidad.publico`: `ComisionesDeIdentidad` y `CuentasDeIdentidad`, con tipos propios (`ADR-033`, `ADR-034`, `US-12.4.2`) |
| **Lo consume** Notificaciones | Estudiantes de una comisión con su email | Su puerto `ComisionConsultaPort`, que `src/composicion/` conecta con `identidad.publico` (`destinatarios_de`, `US-12.4.3`) |

## Decisiones reflejadas
`ADR-007` (JWT y RBAC), `ADR-012` y `ADR-027` (invitaciones), `ADR-013` (sin refresh token), `ADR-014` (bcrypt), `ADR-016` (primer administrador), `ADR-019` (JWT y RBAC en `shared`), `ADR-020` (autoregistro), `ADR-026`.

## Restricciones y calidad
- **Seguridad:** el bloqueo limita los intentos de adivinar una contraseña. Un bloqueo temporal (último administrador) responde 403 con `codigo: cuenta_bloqueada_temporal` y los segundos que faltan. Hash bcrypt asíncrono.
- **Capas y aislamiento:** `import-linter` impide importar capas externas y a otros BC fuera de `frameworks/adapters/`. Los 7 repositorios SQL viven en `frameworks/repositories/` (`ADR-030`) y no tienen excepción en el contrato de capas.
- Los tokens de invitación no se imprimen en el log de acceso (`US-ADJ-68`).

- ⚠ El bloqueo no resiste peticiones simultáneas y hay reglas de alta que no se aplican en todos los caminos (`IDE-DI-01` a `06` de la revisión de diciembre 2026).

## Cómo verificar esta vista contra el código
- `ls src/identidad/{entities,entities/ports,use_cases,interface_adapters,frameworks}`.
- `grep -n "@router" src/identidad/frameworks/api/*_router.py`.
- `grep -n "^from src" src/identidad/frameworks/adapters/*.py` (cruces a otros BC) y `uv run lint-imports`.

## Cuándo hay que actualizarla
Un caso de uso, ruta o puerto nuevo; un cambio de rol exigido; una regla de bloqueo; o un cruce nuevo con otro BC.

## Sin verificar
- ⚠ El valor por defecto del bloqueo temporal es de 15 minutos (`iniciar_sesion.py`); el configurado en una instalación puede diferir.
- ⚠ El detalle de las invariantes `INV-ID-*` no se contrastó aquí: auditoría de `docs/design/domain/` en la Fase 3.
