# Aplicación — C4 y despliegue

> Commit `78b9179`, 2026-12-08.

## Conclusión

**Las vistas describen bien la forma del sistema; estaban atrasadas en detalles** posteriores a la
`1.0.0`. Quedaron corregidas. El despliegue en un servidor real sigue sin ensayarse (Issue #624): nada
de esta revisión lo verificó.

## Estado de las vistas

| Vista | Estado antes | Qué se corrigió |
|---|---|---|
| [Contexto](../../architecture/01-system-context.md) | Faltaban el autoregistro de docentes y las materias y comisiones del administrador | `APP-DOC-04` |
| [Contenedores](../../architecture/02-container-view.md) | Vigente salvo el verificador y una mención a `NullPool` | `APP-DOC-05` |
| [Contextos](../../architecture/03-bounded-contexts.md) | Estados de RF, correo y contratos atrasados | `APP-DOC-03` |
| [Mapa de contexto](../../architecture/20-context-map-integrations.md) | Una relación sin figurar | `APP-DOC-02` |
| [Despliegue](../../architecture/60-deployment-view.md) | Healthcheck equivocado | `APP-DOC-05` |
| [Diagramas por contexto](../../architecture/bc/) | Datos generados atrasados | `APP-DOC-01`: regenerados |

Los diagramas no se verificaron dibujados en un navegador.

## Hallazgos

| Id | Clase | Hallazgo | Estado |
|---|---|---|---|
| `APP-DI-03` | Menor | La composición de GCP quedó atrás de la del servidor: imágenes sin versión fija (`caddy:2`, `postgres:16`) y healthcheck que no comprueba la base | Pendiente |
| `APP-DOC-01` | Menor | `bc-datos.js` no coincidía con el código. La página publicada no se afectaba: el workflow la regenera | Corregido |
| `APP-DOC-02` | Menor | Mapa de contexto incompleto | Corregido |
| `APP-DOC-03` | Menor | Catálogo de contextos con estados y reglas viejas | Corregido |
| `APP-DOC-04` | Menor | Actores incompletos | Corregido |
| `APP-DOC-05` | Menor | Verificador, pool y healthcheck mal descriptos en `02`, `60` y `40` | Corregido |
| `APP-DOC-06` | Menor | Un comentario de `pyproject.toml` sobre el contrato de `ADR-026` habla de excepciones que ya no existen | Pendiente: es configuración |

## Decisiones sin registrar

La variante recomendada (servidor Linux con Docker) sigue sin ADR propio; `ADR-021` y `ADR-024` hablan de
Fly.io y están «En revisión». Conviene cerrarlo cuando se decida el servidor de la Facultad.
