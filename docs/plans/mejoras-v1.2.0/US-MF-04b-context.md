# Contexto de Ejecución — US-MF-04b

## Fuentes
- **Fuente HU:** `docs/specs/mejoras-v1.2.0/US-MF-04b.md` (aprobada por Víctor el 2026-12-07), Issue [#749](https://github.com/vvalotto/cognion/issues/749)
- **Fuente arquitectura:** `CLAUDE.md`, `ADR-038`, `ADR-037`, `ADR-032`, `ADR-033`, `ADR-031`, `ADR-029`, `ADR-028`, plan §3 y §4.4
- **UX:** `docs/design/ux/wireframes-identidad.md` §7 y `identidad-resultado-final-comision.html` (aprobado el 2026-12-07)

## Historia de Usuario
- **ID:** US-MF-04b — Resultado final de la comisión y reporte PDF
- **Tipo:** nueva funcionalidad (backend, frontend y migración)
- **Puntos:** 8 (estimados al iniciar) · **Patrón activo:** `clean-architecture-bc`
- **Iteración:** plan de mejoras funcionales sobre `v1.1.0`, etapa 3 (rama `feature/US-MF-04b-resultado-final-y-reporte`)

## Decisiones de Ejecución
- **BDD:** Sí. **skip_bdd:** false. **Fases:** 0 a 9.
- **Base de datos:** `DATABASE_URL` inline a una base `*_test` descartable. Migración nueva: tabla `resultado_de_cierre`.

## Umbrales
pylint ≥ 8.0 · CC ≤ 10 · MI ≥ 20 · cobertura ≥ 95 % · `max_cbo = 12`

## Rutas
- Plan: docs/plans/mejoras-v1.2.0/US-MF-04b-plan.md · Reporte: docs/reports/mejoras-v1.2.0/US-MF-04b-report.md · Quality: quality/reports/mejoras-v1.2.0/US-MF-04b-quality.json
- Feature: tests/features/analytics/US-MF-04b-resultado-final-de-comision.feature
- Steps: tests/step_defs/analytics/
