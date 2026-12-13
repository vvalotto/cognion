# Plan de Implementación — US-RT-11

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/correctiva-rt/US-RT-11.md` · **Issue:** #776

## Diseño

Refactor sin cambio de comportamiento. Lo que fija la limpieza es una guarda de tests que falla contra `develop` y pasa al terminar (`tests/unit/transversal/test_limpieza_codeguard.py`); los escenarios BDD reusan sus verificaciones.

**A. Código sin uso.** Se borra `notificaciones/frameworks/dependencies.py`, las 3 factories de `analytics/frameworks/dependencies.py`, `get_event_store` y `get_comision_consulta_port` de `actividad_evaluativa/frameworks/dependencies.py`, y `ObtenerMateriaUseCase` con su test (`tests/unit/inc2/test_obtener_materia_use_case.py`). Después de borrar se quitan los imports que queden sin uso.

**B. Líneas largas.** Se parten las 99 líneas de `src/` a mano (docstrings y paréntesis de imports), sin cambiar el texto. Se quita `E501` de `ignore` en `[tool.ruff.lint]` y se exceptúa `tests/**` y `scripts/**`, para que quede vigilada solo en `src/`.

**C. Complejidad.**
- `Settings._validar_entorno_estricto`: las reglas del secreto, de las cuentas SMTP por materia y de los orígenes pasan a métodos chicos (`_errores_secreto`, `_errores_smtp`, `_errores_urls`) que devuelven listas de errores, como ya hace `_errores_email_modo`. Los mensajes, su orden y el modo `local` no cambian.
- `SQLAlchemyCuentaQueryRepository.listar`: el armado de filtros pasa a una función de módulo `_filtros_de_cuentas(estado, busqueda, incluir_inactivas)` y el armado de joins a `_aplicar_joins(consulta, rol)`; `listar` queda con la paginación.

**D. Función repetida.** `_a_evento_almacenado` pasa a `src/analytics/frameworks/adapters/_eventos.py` y los dos adaptadores la importan. La de Actividad Evaluativa no se toca.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| 1 | Guarda de la limpieza (falla contra `develop`): sin referencias a lo borrado, ninguna línea de `src` de más de 100, `E501` activa, complejidad ≤ 10 de las dos funciones, `_a_evento_almacenado` una sola vez en Analytics | `tests/unit/transversal/test_limpieza_codeguard.py` |
| 2 | Borrar el código sin uso y su test | los de la sección A |
| 3 | Bajar la complejidad de `_validar_entorno_estricto` y `listar` | `src/settings.py`, `src/identidad/frameworks/repositories/cuenta_query_repository.py` |
| 4 | Unificar `_a_evento_almacenado` en Analytics | `src/analytics/frameworks/adapters/` |
| 5 | Partir las líneas largas y activar `E501` | `src/**`, `pyproject.toml` |
| 6 | Feature y steps BDD de los 5 escenarios | `tests/features/transversal/US-RT-11-limpieza-codeguard.feature`, `tests/step_defs/transversal/test_us_rt_11_steps.py` |
| 7 | Quality gates (`scripts/calidad.sh --backend`, mypy, ruff, import-linter, `radon`) | — |
| 8 | `CHANGELOG`, matriz y reporte | `CHANGELOG.md`, `docs/traceability/matrix.md` |

## Cuidados

- **La guarda se corre primero contra `develop`** para ver que falla (red) y recién después se limpia.
- **Sin cambio de comportamiento:** corro toda la suite al final (unitarios, integración y BDD contra `cognion_mf04b_test`, inline); si un test existente tiene que cambiar, frenamos y te consulto.
- **Partir líneas sin cambiar el texto:** `ruff format` no parte docstrings; se hace a mano, y un test de configuración (`tests/unit/`) compara los mensajes de `Settings` para asegurar que no cambian.
- **Trinquete del DesignReviewer en 161:** al crear funciones chicas puede subir `FeatureEnvy` o `LCOM`; si sube, se resuelve por responsabilidad, sin subir el tope. Si baja, se baja el trinquete.
- **`E501` en el pre-commit:** el hook de `ruff` corre sobre lo que se commitea; con `E501` activa también atrapa líneas nuevas largas.
