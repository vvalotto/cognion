# Contexto de Ejecución — US-MF-04c

## Fuentes
- **Fuente HU:** `docs/specs/mejoras-v1.2.0/US-MF-04c.md` (aprobada por Víctor el 2026-12-07), Issue [#750](https://github.com/vvalotto/cognion/issues/750)
- **Fuente arquitectura:** `CLAUDE.md`, `ADR-038`, `ADR-032`, `ADR-033`, `ADR-031`, `ADR-029`, `ADR-028`, plan §4.4
- **UX:** `docs/design/ux/wireframes-identidad.md` §8 y `identidad-parametros-del-calculo.html` (aprobado el 2026-12-07)

## Historia de Usuario
- **ID:** US-MF-04c — Parámetros del cálculo del resultado final por comisión
- **Tipo:** nueva funcionalidad (backend, frontend y migración)
- **Puntos:** 5 · **Patrón activo:** `clean-architecture-bc`
- **Iteración:** plan de mejoras funcionales sobre `v1.1.0`, etapa 3 (rama `feature/US-MF-04c-parametros-del-calculo`)

## Decisiones de Ejecución
- **BDD:** Sí. **skip_bdd:** false. **Fases:** 0 a 9.
- **Base de datos:** `DATABASE_URL` inline a una base `*_test` descartable. Migración nueva: tabla `parametros_de_calculo`.

## Umbrales
pylint ≥ 8.0 · CC ≤ 10 · MI ≥ 20 · cobertura ≥ 95 % · `max_cbo = 12`

## Rutas
- Plan: docs/plans/mejoras-v1.2.0/US-MF-04c-plan.md · Reporte: docs/reports/mejoras-v1.2.0/US-MF-04c-report.md · Quality: quality/reports/mejoras-v1.2.0/US-MF-04c-quality.json
- Feature: tests/features/analytics/US-MF-04c-parametros-del-calculo.feature
- Steps: tests/step_defs/analytics/
