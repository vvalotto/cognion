# Actividad Evaluativa — documentación (2026-12-08, `78b9179`)

Se contrastó con el código y se corrigió donde está cada documento. Los diagramas no se verificaron dibujados en un navegador.

| Documento | Estado antes | Qué se corrigió |
|---|---|---|
| Modelo de dominio (`BC-actividad-evaluativa-modelo.md`) | Eventos y reglas al día; mecanismo desactualizado | `ACT-DOC-01` a `ACT-DOC-04` |
| Diagramas del modelo (HTML) | Solo período abierto | `ACT-DOC-05` |
| Event storming (HTML) | Solo período abierto | `ACT-DOC-05` |
| Vista de componentes (`12-componentes-…`) | Conteos y carpetas atrasados | `ACT-DOC-06`, `ACT-DOC-07` |
| Modelo de datos y ER (`24c-modelo-datos-…`) | Tablas y columnas coinciden | `ACT-DOC-08` |

## Hallazgos

| Id | Clase | Qué decía y qué pasa en realidad | Estado |
|---|---|---|---|
| `ACT-DOC-01` | Mayor | El modelo afirmaba que el cierre manual corre en una sola unidad de trabajo y «sin diferencias respecto de lo modelado». Cada evento se confirma por separado y el cierre puede quedar a medias (`ACT-DI-02`) | Corregido |
| `ACT-DOC-02` | Mayor | `comisiones_ids` se describe como restricción de visibilidad y ningún documento dice quién puede **rendir** una actividad (`ACT-DI-01`) | Anotado; la regla falta decidirla |
| `ACT-DOC-03` | Menor | Tres read models descritos como tablas o inexistentes (`evaluaciones_activas_por_actividad`, `participantes_por_sesion`, `evaluacion_detalle`) | Corregido |
| `ACT-DOC-04` | Menor | Integraciones: faltaba `ComisionConsultaPort`; el adaptador de notificación figuraba como de Notificaciones; no mencionaba `publico.py` (`ADR-033`) | Corregido |
| `ACT-DOC-05` | Menor | Los dos HTML no tenían el modo en vivo, ni el cambio de título, ni la eliminación | Corregido |
| `ACT-DOC-06` | Menor | Componentes: 18 eventos (son 20), 31 casos de uso (36), 12 controllers (14), 14 puertos (15), consultas SQL en `adapters/` (están en `repositories/`), verificador en `src/servidor.py` (está en `src/app.py`) | Corregido |
| `ACT-DOC-07` | Menor | La vista de componentes no decía qué accesos no se comprueban | Corregido |
| `ACT-DOC-08` | Menor | El modelo de datos decía que solo `ParticipacionEnVivo` tiene id determinístico; `Evaluacion` también | Corregido |

## Lo que no hace falta tocar

- Los 20 eventos, los cuatro agregados, las tres tablas y sus columnas coinciden con el código.
- La vista por contexto `docs/architecture/bc/actividad_evaluativa.html` tiene sus datos generados atrasados: queda en `APP-DOC-01` (se regenera una vez para todos los contextos).
