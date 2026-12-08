# Analytics — documentación (2026-12-08, `78b9179`)

Se contrastó con el código y se corrigió donde está cada documento. Los diagramas no se verificaron dibujados en un navegador.

| Documento | Estado antes | Qué se corrigió |
|---|---|---|
| Modelo de dominio (`BC-analytics-modelo.md`) | Al día en las enmiendas; texto viejo sobre imports y puertos | `ANA-DOC-02`, `ANA-DOC-03` |
| Diagramas del modelo y event storming (HTML) | Sin sesiones en vivo ni resultado final | `ANA-DOC-04` |
| Vista de componentes (`13-componentes-analytics.md`) | Diagrama con error y datos atrasados | `ANA-DOC-01`, `ANA-DOC-05` |
| Modelo de datos (`24-modelo-datos-postgresql.md`) | Las dos tablas coinciden | — |

## Hallazgos

| Id | Clase | Qué decía y qué pasa en realidad | Estado |
|---|---|---|---|
| `ANA-DOC-01` | Menor | El diagrama de componentes usaba el mismo identificador para presenters y puertos: las flechas se dibujaban mal | Corregido |
| `ANA-DOC-02` | Menor | El modelo decía que el adaptador no importa código de Actividad Evaluativa | Corregido |
| `ANA-DOC-03` | Mayor | Ningún documento decía qué actividades entran en la nota final respecto de las fechas (`ANA-DI-01`) | Anotado; la regla falta decidirla |
| `ANA-DOC-04` | Menor | Los dos HTML no tenían sesiones en vivo, parámetros ni resultado final | Corregido |
| `ANA-DOC-05` | Menor | Componentes: 9 puertos (son 10), faltaban adaptadores y dos rutas, «todas `GET`», datos de la pregunta equivocados | Corregido |

## Fuera de este contexto

- El modelo (§8.4) decidió que la revisión de una evaluación la vea solo el docente de la materia; no se
  implementó. Quedó anotado en `ACT-DI-04`.
- La vista por contexto `docs/architecture/bc/analytics.html` tiene sus datos generados atrasados: `APP-DOC-01`.
