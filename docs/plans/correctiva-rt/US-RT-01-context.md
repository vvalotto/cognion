# Contexto de Ejecución — US-RT-01

## Fuentes
- **Fuente HU:** `docs/specs/correctiva-rt/US-RT-01.md` (aprobada por Víctor el 2026-12-09), Issue [#766](https://github.com/vvalotto/cognion/issues/766)
- **Fuente arquitectura:** `CLAUDE.md`, `ADR-028`, `ADR-029`, `ADR-031`, `ADR-033`, `docs/design/domain/BC-banco-preguntas-modelo.md`
- **Hallazgos de origen:** `BAN-DI-01` y `ACT-DI-03` (`docs/revision-tecnica-2026-12/`); reproducciones en `corridas/2026-12-08-78b9179/reproducciones/`
- **UX:** `docs/design/ux/wireframes-banco-preguntas.md` §2.10 y `banco-pregunta-en-uso.html` (aprobados el 2026-12-09)

## Historia de Usuario
- **ID:** US-RT-01 — Una pregunta en uso no se reescribe ni se da de baja
- **Tipo:** corrección de dos defectos críticos con cambio de comportamiento (backend y frontend mínimo, sin migración)
- **Puntos:** 8 · **Patrón activo:** `clean-architecture-bc`
- **Iteración:** Iteración correctiva — Revisión técnica, historia 1 de 4 (rama `feature/US-RT-01-preguntas-en-uso`)

## Decisiones de Ejecución
- **BDD:** Sí (la spec trae los escenarios; el cambio de comportamiento lo justifica). **skip_bdd:** false. **Fases:** 0 a 9.
- **Base de datos:** `DATABASE_URL` inline a una base `*_test` descartable; nunca la de desarrollo.
- **ADR nuevo:** `ADR-039` (versionado de preguntas), en Fase 8.

## Umbrales
pylint ≥ 8.0 · CC ≤ 10 · MI ≥ 20 · cobertura ≥ 95 % · `max_cbo = 12`

## Rutas
- Plan: docs/plans/correctiva-rt/US-RT-01-plan.md · Reporte: docs/reports/correctiva-rt/US-RT-01-report.md · Quality: quality/reports/correctiva-rt/US-RT-01-quality.json
- Feature: tests/features/banco_preguntas/US-RT-01-pregunta-en-uso.feature
- Steps: tests/step_defs/banco_preguntas/
