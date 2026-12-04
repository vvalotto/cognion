# US-ADJ-70: El servidor no publica páginas rotas y una opción fuera de rango se rechaza

**Estado**: `Aprobada` (Víctor, 2026-12-03; D1 desactivar, D2 `999`)
**Iteracion / Sprint**: `Incremento 12 — Calidad de diseño`, Iteración 4 (antes de `BL-019`)
**Tipo**: `ajuste` backend (dos correcciones chicas)
**Bounded Context**: `Banco de Preguntas` y servidor de despliegue (`src/servidor.py`)
**Agregado principal afectado**: ninguno (regla de respuesta de `PreguntaPlantilla`, sin cambios de estado)
**Hallazgo de origen**: `RI-06` y `RI-07`, revisión independiente de lo cambiado desde `v1.0.1` (`PR-02`)
**Issue**: [#736](https://github.com/vvalotto/cognion/issues/736)

---

## Fuente de verdad UX

No aplica: no cambia `frontend/` ni ninguna pantalla de la aplicación.

---

## Descripcion (lenguaje de negocio)

Como **quien opera la aplicación**,
quiero **que el servidor no publique páginas que no funcionan ni acepte respuestas imposibles**,
para **que un error de uso se vea como tal y no como una falla del sistema**.

---

## Contexto

- **`RI-06` (verificado ejecutando).** Desde `FE-04`, el servidor de despliegue manda `Content-Security-Policy`. `/api/docs` y `/api/redoc` responden `200`, pero cargan su código de un CDN que la política bloquea: quedan en blanco. En `1.0.1` funcionaban. En desarrollo (`src.app`) no cambia nada.
- **`RI-07` (por lectura, sin ejecutar).** `ReglaOpcionMultiple.validar` rechaza índices negativos pero no tiene cota superior. En vivo, el índice se guarda como texto en `distribucion_por_pregunta.opcion` (`String(50)`): un número de más de 50 cifras no entra y daría `500`. Solo se llega con un pedido armado a mano. Es anterior a `1.0.1`.

## Regla (lo que cambia)

1. **El servidor de despliegue no publica la documentación interactiva:** `/api/docs`, `/api/redoc` y `/api/docs/oauth2-redirect` responden `404`. `/api/openapi.json` sigue disponible.
2. **Una respuesta de opción múltiple con `opcion_indice` mayor que `999` se rechaza** con `422`, el mismo error que hoy da un índice negativo (`FormaDeRespuestaInvalida`), en período abierto y en vivo.

## Comportamiento que no cambia

- En desarrollo (`uvicorn src.app:app`) la documentación interactiva sigue en `/docs` y `/redoc`.
- La `Content-Security-Policy` no se relaja en ninguna ruta.
- Un índice mayor que la cantidad de opciones, hasta `999`, **se sigue aceptando como incorrecto**: la pregunta pudo editarse mientras se rendía. Por eso la cota no puede ser la cantidad de opciones.
- Respuestas ya guardadas: no se leen de nuevo con esta validación ni se migran.
- El esquema de la API no cambia (no hay que regenerar `openapi.json` ni los tipos).

## Decisiones a aprobar

| # | Decisión | Propuesta | Alternativa |
|---|---|---|---|
| D1 | Qué hacer con `/api/docs` en el servidor | **Desactivarlo.** No lo usa ningún script, prueba ni guía, y no depende de un tercero | Eximir esas dos rutas de la política: siguen funcionando, pero ejecutan código de un CDN en el mismo origen donde vive el token |
| D2 | Cota de `opcion_indice` | **`999`**: muy por encima de cualquier pregunta real y muy por debajo de lo que rompe la columna. El dominio no limita hoy la cantidad de opciones | Otro valor |

## Escenarios (BDD)

1. **Documentación no publicada.** En el servidor de despliegue, `GET /api/docs`, `/api/redoc` y `/api/docs/oauth2-redirect` → `404`.
2. **El resto de la API sigue.** En el mismo servidor, `GET /api/health` y `/api/openapi.json` → `200`.
3. **Índice imposible en vivo.** Respuesta con `opcion_indice` de 51 cifras en una sesión en vivo → `422`, y no se guarda ningún evento ni se suma al histograma.
4. **Índice sobre la cota en período abierto.** `opcion_indice = 1000` → `422` y no consume el intento.
5. **Opción que ya no existe.** Un índice mayor que la cantidad de opciones y no mayor que `999` → se registra como incorrecta, como hoy.

## Guarda

Los tests de los escenarios 1 a 4 fallan antes del cambio. El escenario 3 es el primer paso de la implementación: confirma el `500` que hasta ahora solo se dedujo leyendo.

## Criterio de salida

`pytest` sobre `tests/unit/` en verde, el escenario BDD de esta spec en verde contra una base `_test`, y `uv run lint-imports` sin cambios.

## Fuera de alcance

Limitar la cantidad de opciones de una pregunta; ocultar `/api/openapi.json`; servir la documentación desde archivos propios.

## Notas para `/implement-us`

- `RI-06`: en `crear_servidor` (`src/servidor.py`), rutas que responden `404` registradas **antes** del `mount` de la API; `src/app.py` no cambia. Test junto a `tests/unit/transversal/test_politica_de_contenido.py`.
- `RI-07`: constante en `src/banco_preguntas/entities/regla_de_respuesta.py` y actualizar el docstring de `validar`.
- Documentar en `CHANGELOG.md` y cerrar `RI-06`/`RI-07` en `docs/plans/inc12/inc12-candidatas.md` (la tabla entra con el PR [#735](https://github.com/vvalotto/cognion/pull/735)).
- Agregar la fila de esta spec en `docs/specs/ajustes/ajustes-por-causa.csv`.
