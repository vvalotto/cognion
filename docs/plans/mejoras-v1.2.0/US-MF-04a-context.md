# Contexto de Ejecución — US-MF-04a

## Fuentes
- **Fuente HU:** `docs/specs/mejoras-v1.2.0/US-MF-04a.md` (aprobada por Víctor el 2026-12-06), Issue [#619](https://github.com/vvalotto/cognion/issues/619)
- **Fuente arquitectura:** `CLAUDE.md`, `docs/rf/ARQ_v1.md`, `ADR-028`, `ADR-029`, `ADR-031`, `ADR-033`, `ADR-034`, plan §3 y §4.4
- **UX:** `docs/design/ux/wireframes-identidad.md` §6 y su prototipo `identidad-cierre-comision.html` (aprobado el 2026-12-06)

## Historia de Usuario
- **ID:** US-MF-04a — El docente cierra y reabre una comisión
- **Tipo:** nueva funcionalidad
- **Puntos:** 5 (estimados al iniciar; la spec no los trae) · **Patrón activo:** `clean-architecture-bc`
- **Iteración:** plan de mejoras funcionales sobre `v1.1.0`, etapa 3 (rama `feature/US-MF-04a-cierre-de-comision`)

## Decisiones de Ejecución
- **BDD:** Sí. Los criterios de aceptación están en la spec.
- **skip_bdd:** false
- **Fases a ejecutar:** 0 a 9
- **Base de datos:** `DATABASE_URL` inline a una base `*_test`. Hay una migración nueva (cinco columnas en `comisiones`).

## Umbrales
pylint ≥ 8.0 · CC ≤ 10 · MI ≥ 20 · cobertura ≥ 95 % · `max_cbo = 12`

## Rutas
- Plan: docs/plans/mejoras-v1.2.0/US-MF-04a-plan.md · Reporte: docs/reports/mejoras-v1.2.0/US-MF-04a-report.md · Quality: quality/reports/mejoras-v1.2.0/US-MF-04a-quality.json
- Feature: tests/features/identidad/US-MF-04a-cierre-de-comision.feature
- Steps: tests/step_defs/identidad/ (los tests nuevos no van en carpetas por incremento)
