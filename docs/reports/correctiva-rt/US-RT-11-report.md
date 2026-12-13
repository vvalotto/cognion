# US-RT-11 — Limpieza de hallazgos menores de CodeGuard

Issue #776 · Iteración correctiva 3 · Rama `feature/US-RT-11-limpieza-codeguard`

## Qué se hizo
- **Código sin uso borrado:** `src/notificaciones/frameworks/dependencies.py`, `ObtenerMateriaUseCase` (y su test) y siete fábricas de dependencias de Analytics y Actividad Evaluativa.
- **Complejidad:** `Settings._validar_entorno_estricto` se partió en funciones por tipo de chequeo (mismos mensajes y orden) y el `listar` de cuentas separó sus filtros.
- **Duplicado:** `a_evento_almacenado` está una sola vez en Analytics; se quitó una excepción de `import-linter`.
- **Líneas largas:** ~100 líneas de `src/` acortadas o reflujadas a 100 caracteres. 12 imports de ruta larga y 2 descripciones de la API llevan `# noqa: E501`.
- **Vigilancia:** `E501` activo en `src/`; exceptuados `tests/**` y `scripts/**`.
- **Guardas:** `tests/unit/transversal/test_limpieza_codeguard.py` y 5 escenarios BDD.

## Evidencia
Ver `quality/reports/correctiva-rt/US-RT-11-quality.json`: 3720 tests pasan (cobertura 98,04 %), `mypy`, `ruff` e `import-linter` limpios, DesignReviewer 161/161 sin bloqueantes, descripción de la API idéntica.

## Incidencias
- Un primer corte de `Settings` subió WMC a 28 (CRITICAL de DesignReviewer): se movieron los chequeos a funciones de módulo.
- Se reajustaron a mano algunos párrafos que el reflujo automático dejó con líneas huérfanas.
- Al acortar dos descripciones de endpoints cambió la API publicada; se restauraron con `# noqa: E501`.
