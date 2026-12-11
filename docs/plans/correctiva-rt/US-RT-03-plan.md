# Plan de Implementación — US-RT-03

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/correctiva-rt/US-RT-03.md` · **Issue:** #768

## Diseño

**Estado de una actividad en la entidad** (`ActividadEvaluativaPeriodoAbierto`, junto a `esta_abierta`):

- `esta_terminada(ahora) -> bool`: `cerrada_manualmente or ahora > fecha_cierre`. Abierta y terminada son
  excluyentes; «programada» es lo que no es ninguna de las dos (`ahora < fecha_apertura` sin cierre manual).
  «Sin terminar» = `not esta_terminada`.

**A. Responder y reanudar** (`registrar_respuesta.py`, `reanudar_evaluacion.py`): reemplazan
`ahora < fecha_apertura or ahora > fecha_cierre` por `not actividad.esta_abierta(ahora)` y siguen levantando
`FueraDePeriodo`. Un cierre manual ahora también corta.

**B. Cierre idempotente** (`cerrar_actividad.py`):
- La entidad deja de impedir el segundo cierre en la operación: `cerrar(ahora)` se separa en la comprobación
  «¿ya está cerrada?» que el caso de uso consulta. Si ya está cerrada: no guarda evento, no notifica y solo
  finaliza lo que quede. `ActividadYaCerrada` sigue valiendo para `modificar_periodo` (`INV-AE-04b`).
- La cascada se extrae a un helper que, por cada evaluación no finalizada de la actividad, llama a
  `FinalizarEvaluacionUseCase` con `actor="sistema"` y captura `ConcurrenciaOptimistaError` (la deja para el
  verificador). Resuelve también `ACT-DR-01` (LongMethod) al repartir el método.
- La notificación solo en el primer cierre, después de confirmar el evento (no cambia).

**B. Verificador** (`verificar_vencimientos.py`): `_fecha_cierre_de` pasa a leer la vigencia
(`fecha_cierre`, `cerrada_manualmente`, eliminada); la Regla 2 finaliza si la actividad está cerrada a mano o
vencida. Cada finalización captura `ConcurrenciaOptimistaError` (cuenta y sigue). `ACT-DI-10`.

**C. Qué entra en la nota** (Analytics): `actividades_visibles(session, materia_id, comision_id, ahora)` filtra
`es_de_comision` y `esta_terminada(ahora)`. El puerto `ActividadesDeComisionConsultaPort.listar_actividades_de_comision`
recibe `ahora`; `LectorDePeriodoAbierto` recibe un `Reloj` (se inyecta en `dependencies.py`). El resultado
final y la vista previa quedan filtrados por el mismo lector; los informes no cambian. Docstrings del puerto.

**D. Bloqueo del cierre** (Identidad ← AE por `publico.py`): `TrabajoEnCurso` suma `actividades`;
`EvaluacionConsultaPort.trabajo_en_curso` recibe también `materia_id`; `EvaluacionesDeActividad.trabajo_en_curso`
(`publico.py`) usa `SQLAlchemyActividadQueryRepository.listar_por_materia` y cuenta las no eliminadas con
`comision_id in comisiones_ids` y no terminadas. `CerrarComisionUseCase` pasa `comision.materia_id`;
`ComisionConTrabajoEnCurso` suma `actividades` (mensaje y `detalle()`), el adaptador de `src/composicion/` lo
reenvía. Mismo código de error. Los 3 contratos de importación no cambian.

**API:** el cuerpo del 422 gana `actividades`; no cambia ningún esquema de OpenAPI (el detalle es libre).

**Frontend:** `TrabajoEnCursoError` (+`actividades`) en `identidad-comisiones-api.ts`; aviso de
`ComisionDetalleDocente.tsx` (línea de actividades); aviso de la vista previa en `TablaDeResultado`/su
contenedor.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| 1 | `esta_terminada` en la entidad y tests | `entities/actividad_evaluativa_periodo_abierto.py` |
| 2 | Responder y reanudar usan `esta_abierta` | `use_cases/registrar_respuesta.py`, `reanudar_evaluacion.py` |
| 3 | Cierre idempotente que no corta ante un choque (+ extraer helper) | `use_cases/cerrar_actividad.py`, `entities/…` |
| 4 | Verificador: cierre manual + choques sin cortar | `use_cases/verificar_vencimientos.py` |
| 5 | Analytics: solo terminadas (puerto, adaptador, lector, reloj) | `src/analytics/…` |
| 6 | Bloqueo del cierre de la comisión con actividades sin terminar | `src/identidad/…`, `publico.py`, `src/composicion/adaptadores.py` |
| 7 | Frontend (2 avisos) + tipos si cambian | `frontend/src/…` |
| 8 | Tests: unit, integración (reproducción `ACT-DI-02` y `ANA-DI-01`), BDD, Vitest | `tests/…` con `pytest.mark.historia("US-RT-03")` |
| 9 | Guardas: `import-linter`, listas de excepciones, trinquete DesignReviewer y CBO | `tests/unit/inc12/`, `pyproject.toml` |
| 10 | Docs: `ADR-041` (enmienda a `ADR-038`), modelos de AE y Analytics, matriz, `CHANGELOG`, reporte | `docs/` |

## Riesgos

- Los tests que cierran comisiones o calculan el resultado con actividades abiertas o programadas necesitan
  terminar sus actividades (cerrarlas o fijar fechas pasadas); se ajustan los fixtures.
- `trabajo_en_curso` pasa a leer los streams de actividades de la materia: para decenas es trivial.
- `CerrarActividadUseCase` y `ActividadEvaluativaPeriodoAbierto` están cerca de los umbrales de DesignReviewer/CBO
  (se ve en US-RT-02): medir apenas estén y extraer por responsabilidad, sin atajos.
- Límite exacto: una actividad con `ahora == fecha_cierre` está abierta (no terminada) en la entidad; el
  resumen de consulta usa `<=` para «cerrada». Solo se nota en ese instante exacto; no cambia el comportamiento
  de hoy.
