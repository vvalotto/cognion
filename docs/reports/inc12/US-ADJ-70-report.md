# Reporte — US-ADJ-70: El servidor no publica páginas rotas y una opción fuera de rango se rechaza

**Hallazgos:** `RI-06`, `RI-07` · **Issue:** #736 · **Spec:** `docs/specs/ajustes/US-ADJ-70.md` · **Fecha:** 2026-12-04
**Estado:** implementada; falta el PR a `develop`.

## Qué cambió

- `src/servidor.py`: `/api/docs`, `/api/docs/oauth2-redirect` y `/api/redoc` responden 404. `/api/openapi.json` sigue; en desarrollo (`src.app`) no cambia nada.
- `src/banco_preguntas/entities/regla_de_respuesta.py`: `opcion_indice` de 0 a `999` (`INDICE_DE_OPCION_MAXIMO`). Un índice mayor que la cantidad de opciones, hasta ese máximo, sigue siendo una respuesta incorrecta.
- Sin cambios de esquema de la API ni migraciones. Se actualizaron `CHANGELOG.md`, `ADR-013` y el seguimiento.

## Reproducción previa

Con el código anterior, un índice de 51 cifras en vivo fallaba con `StringDataRightTruncationError` al guardar el histograma. No quedaba nada a medias: la proyección y el evento se confirman juntos.

## Tests

| Archivo | Qué prueba |
|---|---|
| `tests/features/transversal/US-ADJ-70-...feature` y `tests/step_defs/transversal/test_us_adj_70_steps.py` | 8 casos; antes del cambio fallaban 5 |
| `tests/unit/banco_preguntas/entities/test_cota_del_indice_de_opcion.py` | los bordes de la cota |
| `tests/unit/transversal/test_politica_de_contenido.py` | rutas no publicadas y documentación en desarrollo |

Suite completa: **3076 pasan, 1 omitido**. Después se acortaron líneas largas en los dos archivos de `src/` y se repitieron ruff, mypy, `lint-imports` y los tests unitarios y BDD afectados (1823 pasan), no la suite completa.

## Calidad

Datos de `quality/reports/inc12/US-ADJ-70-quality.json`.

| Métrica | Valor | Umbral | Estado |
|---|---|---|---|
| Pylint | 9.88 / 10 | ≥ 8.0 | ✅ |
| Complejidad ciclomática (máx.; promedio 2.25) | 3 | ≤ 10 | ✅ |
| Índice de mantenibilidad (mín.; promedio 71.35) | 68.62 | ≥ 20 | ✅ |
| Cobertura de los archivos modificados (total 97.18 %) | 100 % | ≥ 95 % | ✅ |

`ruff`, `mypy`, `import-linter` (12 contratos), trinquete de DesignReviewer, `oxlint`, `tsc -b` y Vitest en verde.

### Detalle de CodeGuard (`--analysis-type full`, 2 archivos)

| Check | Errores | Avisos | Info |
|---|---|---|---|
| Security | 0 | 0 | 2 |
| PEP8 | 0 | 0 | 2 |
| Complexity | 0 | 0 | 2 |
| DeadCode | 0 | 13 | 0 |
| Maintainability | 0 | 0 | 2 |
| Pylint | 0 | 0 | 2 |
| Spelling | 0 | 8 | 0 |
| Types | 0 | 0 | 2 |
| UnusedImports | 0 | 0 | 2 |

Los avisos son falsos positivos de DeadCode (usos desde otros archivos) y de Spelling (palabras en español).

## Sin verificar

- La imagen con Docker y el recorrido en navegador: quedan para el CI del PR y la regresión previa a `BL-019`.

## Tiempos

El tracker incluye una noche con la sesión cerrada; sus duraciones no son comparables.
