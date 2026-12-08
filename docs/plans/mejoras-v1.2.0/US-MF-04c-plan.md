# Plan de Implementación — US-MF-04c

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/mejoras-v1.2.0/US-MF-04c.md` · **Issue:** #750 · **ADR:** `ADR-038`

## Diseño

```
Docente ─> analytics_router ─┬─> AnalyticsParametrosDeCalculoController ─┬─> ConsultarParametros ─> ParametrosDeCalculoRepositoryPort
                             │                                           └─> GuardarParametros   ─> ParametrosDeCalculoRepositoryPort
                             └─> AnalyticsResultadoCierreController ───────> PreverResultado     ─> LectorDeDatosDeCierre + motor puro

ObtenerResultadoDeCierre ─> TomadorDeFoto ─> ParametrosDeCalculoRepositoryPort (antes: valores fijos)
```

- **El motor no cambia.** `ParametrosDeCalculo` ya existe; suma la regla de «hasta dos decimales».
- **Autorización y estado, en un solo lugar:** un ayudante de casos de uso verifica docente asignado (403), comisión
  existente (404) y, para guardar y prever, comisión abierta (409, error nuevo de categoría de conflicto).
- **Vista previa:** reutiliza `LectorDeDatosDeCierre` (no usa `cerrada_en`) y `calcular_filas`; no toca la foto.
- **Tabla `parametros_de_calculo`:** `comision_id` (clave), `peso_evaluaciones` `NUMERIC(3,2)`,
  `no_realizada_cuenta_cero`, `actualizado_por`, `actualizado_en`. Guardar es un upsert con `flush()` (`ADR-028`).
- **Controllers separados por responsabilidad:** parámetros en uno propio; la vista previa, que es una consulta de
  resultados, en el de resultado de cierre (ajustado en la fase 7 por el trinquete de DesignReviewer).
- **Frontend:** tarjeta nueva para la comisión abierta y activa; la tabla de resultados se extrae para compartirla entre
  la vista previa y el resultado.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| T1 | Regla de dos decimales, error de comisión cerrada y puerto del repositorio | `analytics/entities/` |
| T2 | Casos de uso consultar, guardar y prever, con el ayudante de acceso | `analytics/use_cases/` |
| T3 | `TomadorDeFoto` lee los parámetros guardados | `analytics/use_cases/_foto_de_cierre.py` |
| T4 | Modelo, repositorio y migración | `analytics/frameworks/db/`, `repositories/`, `migrations/versions/` |
| T5 | Presentador, controller, esquemas, rutas y dependencias | `analytics/interface_adapters/`, `frameworks/` |
| T6 | Instantánea de OpenAPI y tipos del frontend | `tests/unit/inc12/golden/openapi.json`, `api-schema.d.ts` |
| T7 | Cliente de API, tarjeta de parámetros con vista previa y tabla compartida | `frontend/src/` |
| T8 | Texto del cálculo y leyenda en pantalla y en el PDF | `ResultadoFinalComision.tsx`, `reporte_de_cierre_pdf_port_fpdf.py` |

Con T3 se actualizan los dobles de los tests que arman `TomadorDeFoto`. La enmienda de `ADR-038`, la arquitectura y la
matriz van en la fase 8; los tests, en las fases 4 a 6.

## Riesgos

- **Trinquete de DesignReviewer** en el tope (165): una advertencia nueva bloquea el push. Se corre antes del PR.
- **Migración:** tabla nueva y aditiva; las comisiones existentes quedan con los valores por defecto.
- **Duración de las pruebas:** integración y BDD completas tardan unos 45 minutos en local; durante la historia se
  corre lo de Analytics y la suite completa queda para el CI del PR.
