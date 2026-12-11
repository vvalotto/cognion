# Transversal — documentación (2026-12-08, `78b9179`)

Se contrastó con el código y se corrigió lo que está fuera de `src/`.

| Documento | Estado antes | Qué se corrigió |
|---|---|---|
| Vista de preocupaciones transversales (`40-cross-cutting-concerns.md`) | Contrastada con la `1.0.0` | `TRA-DOC-01`, `TRA-DOC-04` |
| `src/shared/README.md` | Anterior a las cuatro capas de `shared` | — (`TRA-DOC-02`) |
| Docstrings de `shared` | Una ruta que no existe | — (`TRA-DOC-03`) |

La parte transversal no tiene modelo de dominio, tablas ni event storming.

## Hallazgos

| Id | Clase | Qué decía y qué pasa en realidad | Estado |
|---|---|---|---|
| `TRA-DOC-01` | Menor | Faltaban en el mapa de `shared` los errores, las conexiones, el reloj y los PDF; decía 19 migraciones (son 23), salida estándar (es la de errores) y que los `require_*` estaban en Identidad | Corregido |
| `TRA-DOC-02` | Menor | `shared/README.md` dice que solo se puede importar `shared/entities/`; contradice `ADR-017`, `ADR-019` y `CLAUDE.md` | Pendiente: está en `src/` |
| `TRA-DOC-03` | Menor | `logging_config.py` cita la ruta `/identidad/invitaciones/{token}`; la real es `/invitaciones/{token}` | Pendiente: está en `src/` |
| `TRA-DOC-04` | Menor | La vista no decía que la baja de una cuenta no corta la sesión | Anotado; la resolución falta decidirla |

## Fuera de esta unidad

- Los diagramas de contexto, contenedores y despliegue se revisan en la iteración 7 (Aplicación).
