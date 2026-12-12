# Reporte — US-RT-05: Bajas de comisión y de estudiante, invitaciones y comisiones cerradas

**Hallazgos:** revisión técnica 2026-12 (`IDE-DI-02`, `IDE-DI-03`, `IDE-DI-05`, `IDE-DI-06`, `IDE-DI-09`, `IDE-AA-04`, `APP-DI-01`, `APP-DI-02`) · **Issue:** #770 · **Spec:** `docs/specs/correctiva-rt/US-RT-05.md` · **Plan:** `docs/plans/correctiva-rt/US-RT-05-plan.md`

## Qué cambió

- **Una sola regla de alta:** `Comision.exigir_admite_estudiantes()` (activa y abierta) la usan el autoregistro, el registro por invitación individual o grupal, y la generación de invitaciones y de links grupales. Una invitación emitida antes del cierre o la baja deja de servir y no se consume.
- **Invitación individual de un solo uso:** se relee bloqueando su fila (`SELECT ... FOR UPDATE`); con 8 registros simultáneos queda una cuenta y siete reciben «invitación ya usada».
- **Baja de comisión:** física solo si nada la usa; con estudiantes, invitaciones, actividades o sesiones en vivo es lógica (200) y las invitaciones se conservan. Consulta a Actividad Evaluativa por `EvaluacionConsultaPort.comision_tiene_actividad`.
- **Baja de estudiante:** quien figura en el ranking de una sesión en vivo pasa a baja lógica (`tiene_participaciones_en_vivo`).
- **Tests de editar, activar y eliminar** cuentas y comisiones (`IDE-PR-09`).

## Desvíos respecto de la spec y el plan

1. **La invitación individual no se consume con un `UPDATE` condicionado sino bloqueando su fila.** La suite completa mostró que consumirla antes de crear la cuenta la dejaba gastada si el alta fallaba por correo repetido (el error controlado confirma lo escrito); con el bloqueo el orden original se mantiene y nada se gasta.
2. **`ComisionDeshabilitada` suma su código `comision_deshabilitada`** (la spec decía que ya existía) y el mensaje queda «La comisión está deshabilitada.»; cambia también en cerrar y reabrir.
3. Para no subir DesignReviewer se inlinearon la lectura de la invitación y la de la comisión en `RegistrarEstudiante` y se dejó el cálculo de «¿la usa alguien?» recibiendo ids.

## Tests

Reproducción: 8 de los 10 tests de integración nuevos fallan contra `v1.2.1`. Nuevos: 6 unitarios de la regla y 17 de las altas y bajas, 10 de integración de altas y bajas, 12 de editar/activar/eliminar y 10 escenarios BDD. Unitarios 2144, integración completa 857, BDD completo 711. Calidad en `quality/reports/correctiva-rt/US-RT-05-quality.json`.

## Pendiente

- Sin cambio de pantallas: no hay verificación en navegador; el mensaje nuevo de comisión deshabilitada llega por el canal de error que ya muestran el registro y las invitaciones.
- Una invitación emitida antes de la baja sirve de nuevo si la comisión se reactiva y no venció (queda documentado, no se revocan).
- Se valida al cerrar `BL-022`.
