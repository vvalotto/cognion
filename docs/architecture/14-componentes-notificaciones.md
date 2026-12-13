# 14 Componentes — Notificaciones (C4 nivel 3)

> Vista contrastada con el código de la versión `1.0.0` (Incremento 10.1, Fase 2) y revisada contra `78b9179` el 2026-12-08 (`docs/revision-tecnica-2026-12/notificaciones/`). Plantilla: `_plantilla-vista.md`.

## Propósito
Mostrar el BC más chico: un envío de correo reactivo, sin estado ni API propia.

## Interesados
**Mantenedor** (cómo se envía un aviso y cómo cambiar de canal) y **materia** (ejemplo de BC reactivo y de comunicación entre BC por puertos).

## Para leer esta vista
Notificaciones **no expone rutas, no tiene tablas ni capa `interface_adapters`**. Otros BC lo invocan en proceso: Actividad Evaluativa lo llama al crear, cerrar y eliminar una actividad de período abierto, e Identidad reutiliza su canal SMTP para la recuperación de contraseña.

## Alcance
Estructura interna y quién lo invoca. El modelo de dominio está en `docs/design/domain/BC-notificaciones-modelo.md`.

## Fuentes
`src/notificaciones/`, `src/composicion/`, `src/actividad_evaluativa/frameworks/adapters/notificacion_port_in_process.py`, `src/identidad/frameworks/adapters/canal_recuperacion_port_in_process.py`, `src/shared/frameworks/smtp.py`, `ADR-006`, `ADR-023`, `ADR-033`.

## Diagrama
```mermaid
flowchart TB
    subgraph ae["Actividad Evaluativa"]
        cerr["cerrar_actividad"]
        abr["crear_actividad_periodo_abierto"]
        elim["eliminar_actividad"]
        npa["adapters/notificacion_port_in_process"]
    end
    subgraph idn["Identidad"]
        rec["solicitar_recuperacion_password"]
        cra["adapters/canal_recuperacion_port_in_process"]
    end
    subgraph nt["Notificaciones"]
        na["notificar_apertura"]
        nc["notificar_cierre"]
        ne["notificar_eliminacion"]
        p1["CanalEnvioPort"]
        p2["ComisionConsultaPort"]
        pub["publico
        AvisosDeNotificaciones, EmailsDeNotificaciones"]
        smtp["frameworks/adapters/
        smtp_canal_envio"]
        con["frameworks/conexiones
        COMISIONES"]
    end
    comp["src/composicion
    ComisionesDesdeIdentidad"]
    sh["shared/frameworks/smtp
    enviar_email"]
    id2["Identidad
    gateway de comisiones"]
    ext["Servidor SMTP"]

    abr --> npa --> pub
    cerr --> npa
    elim --> npa
    pub --> na
    pub --> nc
    pub --> ne
    rec --> cra --> pub
    pub --> smtp
    na --> p1
    nc --> p1
    ne --> p1
    na --> p2
    nc --> p2
    ne --> p2
    smtp -. implementa .-> p1
    con --> p2
    comp -. registra .-> con
    comp --> id2
    smtp --> sh --> ext
```

## Vista por capas (Clean Architecture)
Las flechas llenas son dependencias de código y apuntan hacia adentro; las punteadas, implementaciones y registro.

```mermaid
flowchart TB
    subgraph fw["frameworks (y publico.py, la entrada del BC)"]
        pub2["publico.py"]
        smtp2["SmtpCanalEnvio"]
        con2["conexiones.COMISIONES"]
        dep2["dependencies (sin uso)"]
    end
    subgraph uc["use_cases"]
        u["AvisarActividad"]
    end
    subgraph en["entities/ports"]
        c["CanalEnvioPort"]
        q["ComisionConsultaPort
        DestinatarioNotificacion"]
    end
    pub2 --> u
    pub2 --> smtp2
    pub2 --> con2
    u --> c
    u --> q
    con2 --> q
    smtp2 -. implementa .-> c
```

Sin capa `interface_adapters` (no hay HTTP) y sin entidades de dominio: `entities/` solo declara puertos. Sin modelo entidad-relación: el BC no tiene tablas (`24-modelo-datos-postgresql.md`).

## Elementos

| Capa | Elemento | Responsabilidad | Archivo |
|---|---|---|---|
| use_cases | `AvisarActividadUseCase` (`US-RT-06`; reemplaza a los tres de apertura, cierre y eliminación) | Resolver los destinatarios una sola vez, redactar y enviar el aviso; todo protegido, nunca lanza | `use_cases/avisar_actividad.py` |
| entities | `AvisoDeActividad`, `redactar` (`US-RT-06`) | El aviso (tipo, actividad, materia, comisiones, fechas) y su texto, con fechas en hora de Argentina y la variante «programada» | `entities/aviso_de_actividad.py`, `entities/mensaje_de_aviso.py` |
| entities/ports | `CanalEnvioPort` | Enviar un mensaje por un canal | `entities/ports/canal_envio_port.py` |
| entities/ports | `ComisionConsultaPort` (+ `DestinatarioNotificacion`) | Listar comisiones y destinatarios de una materia | `entities/ports/comision_consulta_port.py` |
| frameworks | `SmtpCanalEnvio` | Implementa el canal con `smtplib` (cuenta global o por materia, `ADR-023`) | `frameworks/adapters/smtp_canal_envio.py` |
| (raíz del BC) | `publico.py`: `AvisosDeNotificaciones`, `EmailsDeNotificaciones` | Interfaz que otros BC pueden importar (`ADR-033`, `US-12.4.3`) | `publico.py` |
| frameworks | `COMISIONES` | Declara que Notificaciones necesita comisiones y destinatarios; la registra `src/composicion/` con `identidad.publico` (el adaptador `ComisionesDesdeIdentidad` quita repetidos) | `frameworks/conexiones.py` |

## Relaciones
| Quién | Cómo lo usa |
|---|---|
| Actividad Evaluativa | Su caso de uso llama a `NotificacionPort`; el adaptador usa `notificaciones.publico` (`ADR-006`, `ADR-033`, relación *Customer-Supplier*) |
| Identidad | Su adaptador `canal_recuperacion_port_in_process` (implementa `CanalRecuperacionPort`, `US-ADJ-38`) envía por `notificaciones.publico` (`EmailsDeNotificaciones`); el texto del email es de Identidad y no usa los casos de uso de este BC |
| Servidor SMTP | `smtplib` desde `src/shared/frameworks/smtp.py`; con `EMAIL_MODO=consola` no se envía y el cuerpo queda en el log |

El correo de invitación de Identidad **no pasa por este BC**: usa su propio adaptador (`src/identidad/frameworks/smtp/`).

## Decisiones reflejadas
`ADR-006` (llamada directa Actividad Evaluativa → Notificaciones), `ADR-023` (cuenta SMTP por materia), `ADR-012`.

## Restricciones y calidad
- Un fallo **de envío** no interrumpe la creación, el cierre ni la eliminación: cada destinatario se envía dentro de su propio `try/except`, el error se registra en el log (`warning` con el destinatario) y se sigue con el siguiente (los tres casos de uso). No hay reintentos ni cola.
- La protección **no cubre** la consulta de destinatarios, y el envío SMTP no tiene tiempo límite (`NOT-DI-01` y `NOT-DI-02` de la revisión de diciembre 2026).
- En `ENTORNO=staging` o `produccion` la aplicación no arranca con SMTP local ni con `EMAIL_MODO=consola`.

## Cómo verificar esta vista contra el código
- `ls src/notificaciones/{entities/ports,use_cases,frameworks/adapters}` y `src/composicion/`.
- `grep -rn "notificar_apertura\|notificar_cierre\|notificar_eliminacion" src --include='*.py'`.
- `uv run lint-imports`.

## Cuándo hay que actualizarla
Un canal nuevo (otro además del correo), un tipo de aviso nuevo o un BC nuevo que lo invoque.

## Sin verificar
- ⚠ Un destinatario que falla no se reintenta ni queda registrado fuera del log: no hay forma de saber luego a quién no le llegó el aviso.
- ⚠ Hay dos adaptadores de correo (`SmtpCanalEnvio` y el de invitaciones de Identidad); el código SMTP es uno solo, en `shared/frameworks/smtp.py` (`ADR-023`).
- ⚠ La demora del envío contra un servidor real no está medida.
