# Reporte — US-RT-02: Una actividad la rinden solo los estudiantes de sus comisiones

**Hallazgos:** revisión técnica 2026-12 (`ACT-DI-01`, `ACT-DOC-02`, `ANA-SO-01`) · **Issue:** #767 · **Spec:** `docs/specs/correctiva-rt/US-RT-02.md` · **Decisión:** [`ADR-040`](../../adr/ADR-040-comision-obligatoria-en-la-actividad.md) · **Fecha:** 2026-12-10

## Qué cambió

- **La comisión es obligatoria al crear una actividad** (`ComisionesRequeridas`, 422; el esquema de la API exige al menos una). Una materia sin comisiones no admite actividades.
- **Solo rinden los de sus comisiones.** `IniciarEvaluacion` (que también retoma) comprueba la pertenencia antes que el período, la comisión cerrada o una evaluación previa y rechaza con `EstudianteFueraDeLaActividad` (403, mensaje genérico). Un estudiante sin comisión no rinde ninguna.
- **Una sola regla**, en la entidad: `es_de_comision(comisiones_ids, comision_id)` y `esta_abierta(ahora)`. La usan el listado del estudiante, el inicio y Analytics (actividades abiertas, de una comisión, completitud); el frontend ya no interpreta «vacío = todas».
- **Evento `ComisionesAsignadas`** (esquema v1) y **migración de datos** `b3c5e7a9d1f4`: las actividades sin comisiones reciben todas las de su materia al migrar. Idempotente; informa las de materias sin comisiones; la bajada borra los eventos agregados (`ADR-002`: no se reescribe nada).
- **Frontend:** el formulario exige marcar comisiones (con «Marcar todas») y la pantalla «Esta actividad no es de tu comisión» recibe el 403.
- OpenAPI y tipos regenerados.

## Desvíos respecto de la spec y el plan

1. `asignar_comisiones` quedó fuera de la entidad (subía CBO/WMC por encima de los umbrales críticos): el evento solo lo escribe la migración. Se retiró también `ComisionesYaAsignadas`.
2. `es_de_comision` pasó de método a función de módulo para no subir el LCOM de la entidad.
3. Escenarios BDD y steps viejos adaptados: «actividad sin restricción de comisión» (`US-ADJ-47`) pasó a «actividad de las dos comisiones»; en `US-MF-04a` las actividades de una comisión cerrada se arman por eventos porque la API ya no las admite.
4. La migración fallaba con tipos ambiguos de `asyncpg` (`:actividad_id` como uuid y texto); se corrigió con casts explícitos al probarla.

## Tests

Unitarios 2073, integración 800, BDD 659 (13 escenarios nuevos de `US-RT-02`), Vitest 1005. Cobertura combinada 97,27 %.

## Verificación en navegador real

Sobre la base descartable `cognion_mf04b_test`: el formulario deshabilita «Crear actividad» sin comisión marcada, crea la actividad con una y el estudiante de otra comisión ve «Esta actividad no es de tu comisión»; por API, el de la comisión de la actividad inicia (200) y el de otra recibe 403.

## Pendiente

- Corre la migración al actualizar (`cognion.sh migrar`); no se probó contra datos reales de un servidor.
- No hay forma de cambiar las comisiones de una actividad existente (fuera de alcance).
- La matriz marca la US dentro de `RF-11` y `RF-12`; se valida al cerrar `BL-021`.
