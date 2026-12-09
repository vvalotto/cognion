# Reporte — US-RT-01: Una pregunta en uso no se reescribe ni se da de baja

**Hallazgos:** revisión técnica 2026-12 · **Issue:** #766 · **Spec:** `docs/specs/correctiva-rt/US-RT-01.md` · **Decisión:** [`ADR-039`](../../adr/ADR-039-versionado-de-preguntas-y-pregunta-en-uso.md) · **Fecha:** 2026-12-09

## Qué cambió

- **Editar crea una versión nueva.** `nueva_version` en las dos entidades devuelve una pregunta con otro `id` (mismo banco y tipo, misma `fecha_creacion`); el caso de uso da de baja la anterior tras verificar el uso. Sin cambios devuelve la misma y no guarda. El reemplazo es un `UPDATE … WHERE activa` con una fila afectada exigida: dos ediciones simultáneas dejan una sola versión activa.
- **Una pregunta en uso no sale de su conjunto.** `VerificarPreguntaEnUsoService` aplica una sola regla a la baja y al cambio de unidad o tema: `PreguntaEnUso` (409, `detail.codigo = "pregunta_en_uso"`) si una actividad que todavía puede iniciarse quedaría con menos preguntas que las que sortea o, solo en la baja, si una sesión en vivo en espera o en curso la contiene.
- **Banco sin importar Actividad Evaluativa:** `UsoDePreguntasPort` + `frameworks/conexiones.py` + adaptador en `src/composicion/` (`ADR-033`); +2 entradas fijadas en el contrato de composición y en su guarda.
- **Resguardo al iniciar:** `ActividadSinPreguntasSuficientes` (409) en vez del `ValueError` de `random.sample` (500).
- **Frontend:** baja y edición muestran el motivo del servidor; un 409 que no es de uso muestra «Esta pregunta ya fue modificada».
- OpenAPI y tipos regenerados (solo cambian las descripciones de dos operaciones). Sin migración.

## Desvíos respecto de la spec y el plan

1. **La entidad no se da de baja a sí misma.** El plan decía que `nueva_version` dejaba `activa = False`; un test mostró que, si la verificación rechazaba, la pregunta en memoria quedaba inactiva. Ahora lo hace el caso de uso después de verificar.
2. **Sesión en vivo identificada por fecha de creación** (no tiene nombre); el wireframe §2.10 se ajustó antes de implementar.
3. **Guardas de arquitectura:** `_tiene_la_pregunta` usa `SesionEnVivoCreada.desde_payload` (la guarda de eventos prohíbe leer `payload` por clave en repositorios) y `_streams_vigentes` pasó a función de módulo para no subir el LCOM.
4. **Refactor para el trinquete de DesignReviewer** (subía de 165 a 169): se extrajeron `_version_siguiente` y tres funciones del verificador. Sin cambio de comportamiento.

## Tests

- Unitarios: verificador (13), entidades, casos de uso de editar y eliminar, guard de `iniciar_evaluacion`; los fakes de `inc2` e `inc6` se actualizaron.
- Integración (`tests/integration/banco_preguntas/api/`, 7): lugar en el listado, edición sin cambios, ediciones simultáneas, baja bloqueada por sesión y por actividad, cambio de tema, 409 al iniciar.
- BDD (`tests/step_defs/banco_preguntas/test_us_rt_01_steps.py`): los 20 escenarios `@backend`.
- Vitest: 3 casos nuevos (baja en uso, edición en uso, «ya fue modificada»).

## Regresión

Suite completa (base `_test` descartable): 3493 pasan, 4 saltados. En la primera corrida fallaron 2 tests de `test_pregunta_repository_integration.py` que ejercían el `.editar()` anterior; se pasaron a `nueva_version` + `reemplazar` y verifican también que la anterior queda inactiva con su contenido (10 pasan). Cobertura 97 %.

## Pendiente

- **No verificado en navegador real** (CORS, cascada CSS): corresponde al UAT del cierre de la versión.
- La matriz marca la US dentro de `RF-05`; se valida al cerrar `BL-021`.
