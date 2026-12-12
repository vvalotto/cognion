# Reporte — US-RT-07: Edición de verdadero/falso y tests de materias

**Hallazgos:** revisión técnica 2026-12 (`BAN-DI-02`, `BAN-AA-04`) · **Issue:** #772 · **Spec:** `docs/specs/correctiva-rt/US-RT-07.md` · **Plan:** `docs/plans/correctiva-rt/US-RT-07-plan.md`

## Qué cambió

- **Editar un verdadero/falso exige la respuesta:** `RespuestaCorrectaFaltante` (regla violada, 422) en `entities/errors.py`; `PreguntaPlantillaVerdaderoFalso.nueva_version` acepta `bool | None` y lo levanta con `None` (después de comprobar que la pregunta está activa); el caso de uso deja de convertir con `bool(...)`. Un `False` explícito sigue siendo válido. Sin cambios en el router, el contrato ni el frontend.
- **Tests de materias:** integración de renombrar, reactivar y eliminar por la API (administrador, docente, inexistente, nombre repetido, borrado físico con su banco, baja lógica con preguntas o comisiones) y del repositorio (`actualizar`, `eliminar`).

## Desvíos respecto de la spec y el plan

Ninguno.

## Tests

Reproducción: contra el código de `v1.2.1`, 2 de los 4 casos de integración de edición fallan (200 en lugar de 422); con el cambio pasan. Nuevos: 21 de integración, 8 unitarios y 9 escenarios BDD. Unitarios 2117, integración de inc2 y banco_preguntas con BDD de banco 137, BDD de inc2 42. Calidad en `quality/reports/correctiva-rt/US-RT-07-quality.json`; DesignReviewer 164 (sin subir).

## Pendiente

- Compatibilidad: un cliente que editaba un verdadero/falso sin mandar la respuesta recibe ahora 422 (declarado en el `CHANGELOG`). La pantalla del proyecto siempre la manda.
- No cambia ninguna pantalla: sin verificación en navegador.
- La suite completa de integración y BDD corre en el CI del PR. Se valida al cerrar `BL-022`.
