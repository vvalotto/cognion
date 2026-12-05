# Plan de Implementación — US-MF-01

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/mejoras-v1.2.0/US-MF-01.md` · **Issue:** #616

## Diseño

```
router ──> lectura del archivo ──> controller ──> use case ──> análisis (puro) + repositorio
           (formato, por campo)                   (autoriza)   (reglas, duplicados, pares nuevos)
```

- **Lectura (`frameworks/api`):** valida `version`, cantidad y campos con modelos Pydantic en `schemas.py`, que
  comparten los límites con la carga manual. Junta los errores de todas las preguntas y los traduce al español.
  No importa entidades (contrato de `ADR-031`).
- **Análisis (`entities`):** aplica la regla de opciones aunque la pregunta tenga otros errores, normaliza,
  detecta duplicados y calcula los pares unidad › tema nuevos. Sin acceso a la base.
- **Use cases:** autorizan antes que nada (también un archivo rechazado da 403 a quien no tiene la materia),
  leen las preguntas activas con `filtrar` sin paginar y, al importar, guardan con `guardar`. La unidad de
  trabajo del request hace que sea todo o nada.
- **API:** `POST /preguntas/importacion/vista-previa` y `POST /preguntas/importacion`, con
  `{banco_id, archivo}`. La vista previa responde `200` también con rechazo o errores; importar un archivo así
  responde `422`. La respuesta de importar trae agregadas, omitidas y el total activo.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| T1 | Publicar la regla de opciones para reutilizarla | `entities/pregunta_plantilla.py` |
| T2 | Análisis de la importación y su error de dominio | `entities/importacion_preguntas.py`, `entities/errors.py` |
| T3 | Use cases de vista previa y de importación | `use_cases/previsualizar_importacion.py`, `importar_preguntas.py` |
| T4 | Presenter y controller propios | `interface_adapters/presenters/importacion_presenter.py`, `controllers/importacion_controller.py` |
| T5 | Esquemas, lectura del archivo, router y dependencias | `frameworks/api/schemas.py`, `lectura_de_importacion.py`, `importacion_router.py`, `dependencies.py`, `src/app.py` |
| T6 | Instantánea de OpenAPI y tipos del frontend | `tests/unit/inc12/golden/openapi.json`, `api-schema.d.ts` |
| T7 | Cliente de API y pantalla con sus estados | `lib/banco-preguntas-api.ts`, `pages/banco-preguntas/ImportarPreguntas.tsx` (y componentes de vista previa y errores) |
| T8 | Ruta, botón en el banco y archivo de ejemplo | `router.tsx`, `Banco.tsx`, `public/ejemplo-preguntas.json` |
| T9 | JSON Schema y skill `generar-preguntas` | `.claude/skills/generar-preguntas/` |

Los tests del frontend van con T7 y T8; los de backend, en las fases 4 a 6.

## Decisión a aprobar

El test que compara el JSON Schema con el servidor (`ADR-036`) necesita un validador de JSON Schema, y el
proyecto no tiene ninguno.

- **Propuesta:** agregar `jsonschema` como dependencia **solo de desarrollo** y precisar en `ADR-036` que no
  hay dependencias nuevas de ejecución.
- **Alternativa:** sin dependencia, un test que compare a mano los campos, límites y valores del esquema con
  los modelos. Es más débil: no comprueba que acepten y rechacen lo mismo.

## Riesgos

- CBO: controller y router propios para no tocar los de preguntas.
- La regla de opciones está hoy en el dominio y las longitudes en los esquemas: se reutilizan ambas, sin copias.

**Estado:** ✅ 9/9 tareas completadas (2026-12-05)

## Diferencias con lo planeado

- El cliente de API quedó en `lib/importacion-api.ts`, no en `lib/banco-preguntas-api.ts`.
- La vista previa tiene su propio controller (`vista_previa_importacion_controller.py`), separado del de importar:
  con uno solo, la historia subía 3 advertencias de DesignReviewer por encima del tope.
