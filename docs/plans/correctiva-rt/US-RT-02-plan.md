# Plan de Implementación — US-RT-02

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/correctiva-rt/US-RT-02.md` · **Issue:** #767

## Diseño

**La regla vive en la actividad** (`ActividadEvaluativaPeriodoAbierto`):

- `es_de_comision(comision_id: UUID | None) -> bool`: `comision_id in comisiones_ids` (sin comisión → falso;
  sin comisiones → falso).
- `esta_abierta(ahora) -> bool`: no cerrada a mano y `fecha_apertura <= ahora <= fecha_cierre`.
- `crear` rechaza `comisiones_ids` vacío con `ComisionesRequeridas(ReglaViolada)` (422).
- Evento nuevo `ComisionesAsignadas(actividad_id, comisiones_ids, ocurrido_en)` (versión de esquema 1,
  registrado en `eventos_registro`); `_aplicar_evento` fija `comisiones_ids`. Operación
  `asignar_comisiones(comisiones, ahora)`: solo válida si la actividad no tiene ninguna (si no, `ReglaViolada`).
- `EstudianteFueraDeLaActividad(NoAutorizado)` (403, mensaje genérico) en `entities/errors.py`.

**Iniciar** (`IniciarEvaluacionUseCase`): tras existir estudiante y actividad, y **antes** del período, de la
evaluación previa y de la comisión cerrada: `if not actividad.es_de_comision(await obtener_comision_id(...))`
→ `EstudianteFueraDeLaActividad`. Para respetar `ACT-DR-02` (LongMethod) se extrae la secuencia a helpers de
módulo.

**Una sola regla de visibilidad:** `listar_actividades_visibles` y los repositorios de consulta usan
`es_de_comision`. Analytics deja sus copias (`_actividad_abierta_y_visible`, `actividades_visibles`, el vacío =
todas de completitud y la de `ActividadResumen`) y reconstruye la actividad pasando por la regla publicada en
`actividad_evaluativa/publico.py` (`ActividadesDeComision`: `de_comision(materia, comision)`, `abiertas(...)`,
`comisiones_de(actividad_id)`), consumida por su adaptador en `frameworks/adapters/` (`ADR-033`; el contrato
de lectura de modelos ORM de `ADR-026` sigue igual para el resto).

**Migración de datos** (Alembic, revisión sobre `d7e9a1c3b246`): para cada stream
`ActividadEvaluativaPeriodoAbierto` cuyo estado reconstruido no tiene comisiones, inserta un evento
`ComisionesAsignadas` (versión de esquema 1, siguiente versión de stream) con todas las comisiones de su
materia; idempotente; imprime las que no tienen comisiones disponibles; `downgrade` borra esos eventos. La lógica
vive en un módulo puro (`src/actividad_evaluativa/frameworks/migraciones/asignar_comisiones.py`) para poder
probarla sin Alembic; la revisión solo la invoca.

**API:** `comisiones_ids` obligatorio con `min_length=1` en el esquema de creación; instantánea de OpenAPI y
`npm run tipos`.

**Frontend:** `NuevaActividad.tsx` (obligatorio, «Marcar todas», estados del prototipo),
`ComisionesDeMateria.tsx` (sin lectura «vacío = todas»), pantalla «no es de tu comisión» ante el 403 al iniciar.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| 1 | Errores `ComisionesRequeridas`, `EstudianteFueraDeLaActividad` | `entities/errors.py` |
| 2 | Evento `ComisionesAsignadas` + registro + aplicación + `es_de_comision`/`esta_abierta`/`asignar_comisiones`/invariante | `entities/eventos.py`, `eventos_registro.py`, `actividad_evaluativa_periodo_abierto.py` |
| 3 | `iniciar_evaluacion` comprueba pertenencia; `listar_actividades_visibles` y `crear_actividad_periodo_abierto` usan la regla | `use_cases/` |
| 4 | API: esquema obligatorio, `403`; repositorio de consulta y `publico.py` | `frameworks/api/schemas.py`, `repositories/`, `publico.py` |
| 5 | Analytics usa lo publicado; se eliminan copias; conexión en `conexiones.py` + `composicion/` | `src/analytics/`, `src/composicion/` |
| 6 | Migración de datos + módulo puro + `cognion.sh migrar` sin cambios | `migrations/versions/`, `frameworks/migraciones/` |
| 7 | Frontend (3 piezas) + `npm run tipos` + instantánea OpenAPI | `frontend/src/…`, `tests/unit/inc12/golden/openapi.json` |
| 8 | Tests: unit, integración (reproducción `ACT-DI-01`, migración arriba/abajo/idempotente, Analytics), BDD, Vitest | `tests/…` con `pytest.mark.historia("US-RT-02")` |
| 9 | Guardas: `import-linter`, listas de excepciones, trinquete DesignReviewer y CBO | `pyproject.toml`, `tests/unit/inc12/` |
| 10 | Docs: `ADR-040`, modelo del BC (`ACT-DOC-02`), matriz, `CHANGELOG` (avisar migración), reporte | `docs/` |

## Riesgos

- Las pruebas existentes que crean actividades sin comisiones necesitan comisiones: se ajustan fixtures.
- `iniciar_evaluacion` y Analytics están cerca de los umbrales de DesignReviewer/CBO: medir apenas estén.
- La migración recorre todos los streams; para el volumen real (decenas) es trivial.
