# ADR-040 — La comisión es obligatoria en una actividad y solo la rinden los estudiantes de sus comisiones

**Estado:** Aceptado (Víctor, 2026-12-08 y 2026-12-10)
**Fecha:** 2026-12-10
**Origen:** revisión técnica de 2026-12 ([`docs/revision-tecnica-2026-12/`](../revision-tecnica-2026-12/)), hallazgos `ACT-DI-01`, `ACT-DOC-02`, `ANA-SO-01`; Issue [#767](https://github.com/vvalotto/cognion/issues/767) (`US-RT-02`). Completa `INV-AE-01..12` del modelo de Actividad Evaluativa con `INV-AE-13`. Toca a `ADR-002` (corregir datos sin reescribirlos).

---

## Contexto

`comisiones_ids` de una actividad de período abierto se usaba solo para filtrar el listado del estudiante, y **vacío significaba «todas las comisiones de la materia»**. `IniciarEvaluacion` no comprobaba nada: cualquier estudiante que recibiera el identificador de una actividad —de otra comisión o de otra materia— la iniciaba, veía sus preguntas y su corrección, y sus resultados entraban en las métricas (reproducido en la revisión). Además la regla «¿es de esta comisión?» estaba copiada en siete lugares (listado, Analytics, completitud, resultado final, el frontend).

## Opciones consideradas

- **A. Mantener «vacío = todas» y agregar el chequeo de materia/comisión al iniciar.** Conserva la ambigüedad: el vacío obliga a resolver las comisiones de la materia *en cada lectura* y deja que una comisión creada después herede actividades viejas.
- **B. Comisión obligatoria (elegida).** Una actividad siempre dice de quién es.
- **Datos existentes:** (i) reescribir el evento inicial — prohibido por `ADR-002`; (ii) pantalla para que el docente las asigne — más alcance y las deja sin poder iniciarse hasta entonces; (iii) un evento nuevo `ComisionesAsignadas` agregado por una migración de datos (elegida).

## Decisión

1. **La comisión es obligatoria.** Crear una actividad sin al menos una comisión se rechaza (`ComisionesRequeridas`, 422; también el esquema de la API exige una). Una materia sin comisiones no admite actividades. Siguen valiendo `US-ADJ-57` (comisión propia del docente) y `US-MF-04a` (comisión cerrada).
2. **Solo rinden los de sus comisiones.** `IniciarEvaluacion`, que también retoma, comprueba que la comisión del estudiante sea una de las de la actividad *antes* de mirar el período, la comisión cerrada o una evaluación previa: quien no corresponde no se entera del período. Rechazo: `EstudianteFueraDeLaActividad` (403, «Esta actividad no es de tu comisión», sin revelar de qué comisiones es). Un estudiante sin comisión no rinde ninguna.
3. **Una sola regla, en la actividad:** `es_de_comision(comision_id)` y `esta_abierta(ahora)`. Sin comisiones no es de ninguna. El listado del estudiante, el inicio y Analytics (actividades abiertas, de una comisión, completitud) la usan; el frontend ya no interpreta el vacío.
4. **Evento `ComisionesAsignadas`** (versión de esquema 1) con las comisiones; solo completa una actividad que no tenía (`ComisionesYaAsignadas`). Lo agrega una **migración de datos** (`b3c5e7a9d1f4`) a cada actividad sin comisiones con **todas las comisiones que su materia tiene al migrar** (lo que veía hasta ahora). Idempotente, sin avisos, incluye las eliminadas; informa las actividades de una materia sin comisiones, que quedan sin comisiones (nadie las rinde). La bajada borra esos eventos.
5. **Quien ya había iniciado una evaluación de una actividad ajena** (por el defecto) conserva lo respondido pero no puede retomarla.

## Consecuencias

- ✅ Cierra `ACT-DI-01`: una actividad no se ve ni se rinde fuera de sus comisiones.
- ✅ La regla tiene un solo lugar; ya no hay que acordarse de ella al agregar otra lectura.
- ⚠ **Hay una migración de datos** en la actualización (`cognion.sh migrar`). Una comisión creada *después* de migrar no ve las actividades anteriores: es lo correcto, el docente crea las nuevas para ella.
- ⚠ No hay forma de cambiar las comisiones de una actividad existente (agregar o quitar); queda fuera de esta historia.
- ⚠ Analytics sigue importando la entidad de la actividad bajo las excepciones de `ADR-026`; no se agregó una entrada en `publico.py` porque la lectura de eventos ya está declarada allí.
