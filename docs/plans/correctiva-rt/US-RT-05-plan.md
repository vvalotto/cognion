# Plan de Implementación — US-RT-05

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/correctiva-rt/US-RT-05.md` · **Issue:** #770

## Diseño

**A. Una sola regla de alta** (`IDE-PR-03`)
- `Comision.exigir_admite_estudiantes()`: `ComisionDeshabilitada` si no está activa, `ComisionCerrada` si está cerrada.
- La llaman `AutoregistrarEstudiante`, `RegistrarEstudiante` (nuevo `ComisionRepositoryPort` en el constructor; carga la comisión de la invitación **antes** de validar el resto), `GenerarInvitacion` y `GenerarInvitacionGrupal`. Reemplaza los `exigir_abierta()` sueltos (el método queda para `reabrir`/otros usos si los hay).

**B. Invitación de un solo uso** (`IDE-PR-05`)
- `InvitacionRepositoryPort.obtener_individual_bloqueada(invitacion_id)`: relee la invitación individual con `SELECT ... FOR UPDATE` (y `populate_existing`); el segundo registro espera al primero y la encuentra usada. Desvío respecto del plan inicial (`UPDATE` condicionado): consumir antes de crear la cuenta quemaba la invitación si el alta fallaba por correo repetido, porque el error controlado confirma lo escrito.
- `RegistrarEstudiante`: lee y bloquea la individual → vigencia → comisión admite → correo → clave → hash → guardar usuario → marcar usada. Un registro rechazado antes de consumir no gasta la invitación; la grupal sigue con `incrementar_usos`.

**C. Baja de comisión** (`IDE-PR-04`, `APP-PR-01`)
- `InvitacionRepositoryPort.existe_de_comision(comision_id) -> bool`.
- `EvaluacionConsultaPort.comision_tiene_actividad(comision_id, materia_id) -> bool` (actividades de la comisión en cualquier estado y sesiones en vivo no eliminadas en cualquier estado). Adaptador de composición → `EvaluacionesDeActividad.comision_tiene_actividad` en `publico.py`, que usa los repositorios de consulta que ya tiene.
- `EliminarComision`: baja lógica si hay estudiantes, invitaciones o actividad/sesiones; física si no. No toca las invitaciones.

**D. Baja de estudiante** (`APP-PR-01`)
- `EvaluacionConsultaPort.tiene_participaciones_en_vivo(estudiante_id)`; en Actividad Evaluativa, `ranking_por_sesion` con ese estudiante (`publico.EvaluacionesDeActividad.estudiante_participo_en_vivo`).
- `EliminarCuenta`: estudiante con evaluaciones **o** participaciones → baja lógica.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| 1 | Test de reproducción (integración): registro en comisión cerrada/de baja, 8 registros simultáneos, borrar comisión con invitación/actividad, baja de estudiante en vivo — fallan contra `v1.2.1` | `tests/integration/identidad/api/` |
| 2 | `Comision.exigir_admite_estudiantes` y su uso en los cuatro casos de uso | `entities/comision.py`, `use_cases/` |
| 3 | `obtener_individual_bloqueada` (puerto + repo SQL) y reordenar `RegistrarEstudiante`; composición | `entities/ports/invitacion_repository_port.py`, `frameworks/repositories/invitacion_repository.py`, `frameworks/dependencies.py` |
| 4 | Puertos nuevos de Identidad (`existe_de_comision`, `comision_tiene_actividad`, `tiene_participaciones_en_vivo`); `publico.py` de Actividad Evaluativa y adaptador de `composicion/adaptadores.py` | `src/identidad`, `src/actividad_evaluativa/publico.py`, `src/composicion/adaptadores.py` |
| 5 | `EliminarComision` y `EliminarCuenta` con las consultas nuevas | `use_cases/` |
| 6 | Unitarios (entidad, cuatro altas, consumo, bajas) y actualizar fakes/tests existentes | `tests/unit/identidad/`, `tests/unit/inc1/`, `tests/unit/inc12/` |
| 7 | Integración `IDE-PR-09`: editar/activar cuentas y comisiones, eliminar comisión (física y lógicas) | `tests/integration/identidad/api/` |
| 8 | Steps BDD de los 10 escenarios | `tests/step_defs/identidad/test_us_rt_05_steps.py` |
| 9 | Quality gates | — |
| 10 | Modelo de Identidad, componentes, matriz (RF de cuentas/comisiones), `CHANGELOG` | `docs/` |

## Cuidados

- Los tests de la tarea 1 se escriben primero y deben fallar contra el código actual.
- Los fakes de `tests/unit/` se actualizan al tocar un puerto; el constructor de `RegistrarEstudiante` cambia (siete archivos de tests lo construyen).
- CBO ≤ 12 y trinquete de DesignReviewer en 161: si `EliminarComision` crece, las tres consultas de «¿la usa alguien?» pasan a un método privado.
- Concurrencia: con `ASGITransport` y `asyncio.gather` sobre PostgreSQL real; solo con `cognion_mf04b_test` inline.
- Sin migración y sin cambio de API: no hay que regenerar `openapi.json`.
