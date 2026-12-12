# Plan de Implementación — US-RT-07

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/correctiva-rt/US-RT-07.md` · **Issue:** #772

## Diseño

**A. Editar un verdadero/falso exige la respuesta** (`BAN-PR-02`)
- `RespuestaCorrectaFaltante(ReglaViolada)` en `entities/errors.py` (422 por el manejador único de `ADR-029`, sin
  cambios en el router).
- `PreguntaPlantillaVerdaderoFalso.nueva_version` pasa a recibir `respuesta_correcta: bool | None` y levanta el
  error si es `None`, después de comprobar que la pregunta está activa. La regla queda en la entidad.
- `EditarPreguntaUseCase._version_siguiente` deja de convertir con `bool(respuesta)` y pasa el valor tal cual. Un
  `False` explícito sigue siendo una respuesta; `None` ya no se vuelve `False`.
- La opción múltiple no cambia: sin `opciones` sigue levantando `OpcionesInvalidas`.
- Sin cambios en el esquema de la API, el contrato (`openapi.json`) ni el frontend.

**B. Tests de las operaciones de materias** (`BAN-PR-05`): solo tests, sin código de `src/`.
- Integración contra la API y la base: renombrar, reactivar y eliminar, con administrador, docente y materia
  inexistente. El borrado físico verifica además que el banco desaparece.
- Integración del repositorio: `actualizar` guarda nombre y `activa`; `eliminar` borra la materia y su banco sin
  tocar otras.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| 1 | Error de dominio y regla en la entidad; el caso de uso pasa el valor sin convertirlo | `src/banco_preguntas/entities/errors.py`, `entities/pregunta_plantilla.py`, `use_cases/editar_pregunta.py` |
| 2 | Tests unitarios de la entidad y del caso de uso (incluye `False` explícito y la reproducción del defecto) | `tests/unit/banco_preguntas/entities/`, `tests/unit/banco_preguntas/use_cases/` |
| 3 | Integración de la edición de verdadero/falso contra la API (reproducción `BAN-DI-02`) | `tests/integration/banco_preguntas/api/test_edicion_verdadero_falso_integration.py` |
| 4 | Integración de renombrar, reactivar y eliminar materias contra la API | `tests/integration/banco_preguntas/api/test_administrar_materias_integration.py` |
| 5 | Integración del repositorio de materias (`actualizar`, `eliminar`) | `tests/integration/banco_preguntas/frameworks/test_materia_repository_escritura_integration.py` |
| 6 | Steps BDD de los 9 escenarios | `tests/step_defs/banco_preguntas/test_us_rt_07_steps.py` |
| 7 | Quality gates (`scripts/calidad.sh`, mypy, import-linter, cobertura) | — |
| 8 | Modelo de Banco de Preguntas, matriz y `CHANGELOG` | `docs/design/domain/BC-banco-preguntas-modelo.md`, `docs/traceability/matrix.md`, `CHANGELOG.md` |

## Cuidados

- **El test de reproducción falla contra `v1.2.1`:** la tarea 3 se corre primero contra el código sin cambiar para
  comprobar que muestra el 200 con `false`, y después con el cambio.
- **Firma de `nueva_version`:** al ampliar el tipo a `bool | None`, mypy marca los llamadores; hoy el único es el
  caso de uso y los tests unitarios de la entidad.
- **Bases:** los tests de integración y BDD vacían la base a la que apunte `DATABASE_URL`; usar solo
  `cognion_mf04b_test`, con la variable en la misma línea.
- **Trinquete del DesignReviewer en 164:** el cambio no agrega clases ni métodos largos; si sube, se separa por
  responsabilidad.
