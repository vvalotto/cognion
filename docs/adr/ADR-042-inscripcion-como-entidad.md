# ADR-042 — La inscripción de un estudiante en una comisión es una entidad propia

**Estado:** Aceptado (aprobado por Víctor, 2026-12-16)
**Fecha:** 2026-12-16
**Origen:** Incremento 13, «un estudiante en varias materias» ([`docs/plans/inc13/plan.md`](../plans/inc13/plan.md)); spec [`US-13.1.1`](../specs/inc13/US-13.1.1.md). Reemplaza `INV-ID-05` del modelo de Identidad.

---

## Contexto

El vínculo entre un estudiante y su comisión era una columna, `estudiante.comision_id`: una cuenta pertenecía a una sola comisión y, por lo tanto, a una sola materia. Cursar dos materias, o recursar, exigía otra cuenta y partía el historial.

## Opciones consideradas

- **Cambiar `comision_id` al recursar.** Alcanza para recursar, pero no para cursar dos materias a la vez y pierde en qué comisión estuvo antes.
- **Lista de comisiones dentro de `Comision`.** Cada alta tocaría el aggregate de la comisión y no hay dónde guardar la baja de un estudiante.
- **Entidad `Inscripcion` (elegida).** Una fila por par estudiante–comisión, con su estado.

## Decisión

1. **`Inscripcion(estudiante_id, comision_id, estado, inscripta_en, baja_en, baja_por)`**, con clave primaria el par. `estado` es `activa` o `de_baja`.
2. **Dejar la materia no borra:** la inscripción queda `de_baja` con fecha y autor, y se reactiva si el estudiante vuelve a la misma comisión.
3. **A lo sumo una inscripción activa en una comisión abierta y habilitada por materia.** La regla la valida `InscribirUseCase` con la fila del estudiante bloqueada (`SELECT … FOR UPDATE`): no es un índice único porque depende del estado de la comisión.
4. **Recursar no necesita un caso especial:** la inscripción en una comisión cerrada sigue activa y no cuenta para la regla.
5. **Identidad publica las inscripciones, no «la comisión del estudiante»** (`US-13.1.2`, 2026-12-16, retira el puente con el que salió `US-13.1.1`). Los demás contextos reciben todas las inscripciones, activas y de baja, y deciden con la comisión a la que está dirigida cada actividad o sesión: una evaluación cuenta para una comisión si su actividad está dirigida a ella. `Usuario.comision_vigente_id` queda solo dentro de Identidad, para la administración de cuentas, hasta #814; una guarda de test impide leerlo desde otro contexto.

## Consecuencias

- ✅ Una cuenta puede tener varias materias y conservar su historial de cursadas.
- ✅ Una comisión con inscripciones, aun de baja, no se borra: se deshabilita.
- ⚠️ Un `Estudiante` puede existir sin ninguna inscripción.
- ⚠️ **La vuelta atrás de la migración se niega** en cuanto algún estudiante no tenga exactamente una inscripción; desde ahí se vuelve restaurando el respaldo (`ADR-035`).
- ⚠️ La comisión de una evaluación no se guarda, se deriva de su actividad. Si la actividad está dirigida a A y a B y el estudiante se cambia de A a B, lo rendido le cuenta en B; una actividad sembrada sin comisiones no cuenta para ninguna.
