# Contexto de Ejecución — US-MF-03

## Fuentes
- **Fuente HU:** `docs/specs/mejoras-v1.2.0/US-MF-03.md`, Issue [#618](https://github.com/vvalotto/cognion/issues/618)
- **Fuente arquitectura:** `CLAUDE.md`, `docs/rf/ARQ_v1.md`, `ADR-028`, `ADR-029`, `ADR-031`, `ADR-033`, `ADR-037`, plan §3 y §4.3
- **UX:** `docs/design/ux/wireframes-actividad-evaluativa.md` §7 y su prototipo `actividad-evaluativa-exportar-pdf.html`

## Historia de Usuario
- **ID:** US-MF-03 — El estudiante exporta a PDF su evaluación
- **Tipo:** nueva funcionalidad
- **Puntos:** 5 (estimados al iniciar; la spec no los trae) · **Patrón activo:** `clean-architecture-bc`
- **Iteración:** plan de mejoras funcionales sobre `v1.1.0`, etapa 3 (rama `feature/US-MF-03-exportar-evaluacion-pdf`)

## Decisiones de Ejecución
- **BDD:** Sí. Los criterios de aceptación están en la spec, aprobada por Víctor el 2026-12-06.
- **skip_bdd:** false
- **Fases a ejecutar:** 0 a 9
- **Base de datos:** `DATABASE_URL` inline a una base `*_test`.
- **Dependencias nuevas:** `fpdf2` (con `Pillow` y `fonttools`) y la fuente DejaVu, autorizadas por Víctor el 2026-12-06 (`ADR-037`).

## Umbrales
pylint ≥ 8.0 · CC ≤ 10 · MI ≥ 20 · cobertura ≥ 95 % · `max_cbo = 12`

## Rutas
- Plan: docs/plans/mejoras-v1.2.0/US-MF-03-plan.md · Reporte: docs/reports/mejoras-v1.2.0/US-MF-03-report.md · Quality: quality/reports/mejoras-v1.2.0/US-MF-03-quality.json
- Feature: tests/features/actividad_evaluativa/US-MF-03-exportar-evaluacion-pdf.feature
- Steps: tests/step_defs/actividad_evaluativa/ (los tests nuevos no van en carpetas por incremento)
