# Contexto de Ejecución — US-MF-01

## Fuentes
- **Fuente HU:** `docs/specs/mejoras-v1.2.0/US-MF-01.md`, Issue [#616](https://github.com/vvalotto/cognion/issues/616)
- **Fuente arquitectura:** `CLAUDE.md`, `docs/rf/ARQ_v1.md`, `ADR-028`, `ADR-031`, `ADR-036`, plan §3 y §4.1
- **UX:** `docs/design/ux/wireframes-banco-preguntas.md` §2.9 y su prototipo

## Historia de Usuario
- **ID:** US-MF-01 — El docente importa preguntas al banco desde un archivo JSON
- **Tipo:** nueva funcionalidad
- **Puntos:** 5 (estimados al iniciar; la spec no los trae) · **Patrón activo:** `clean-architecture-bc`
- **Iteración:** plan de mejoras funcionales sobre `v1.1.0`, etapa 1 (rama `feature/US-MF-01-importar-preguntas-json`)

## Decisiones de Ejecución
- **BDD:** Sí. Los criterios de aceptación están en la spec, aprobada por Víctor el 2026-12-05.
- **skip_bdd:** false
- **Fases a ejecutar:** 0 a 9
- **Base de datos:** `DATABASE_URL` inline a una base `*_test`.

## Umbrales
pylint ≥ 8.0 · CC ≤ 10 · MI ≥ 20 · cobertura ≥ 95 % · `max_cbo = 12`

## Rutas
- Plan: docs/plans/mejoras-v1.2.0/US-MF-01-plan.md · Reporte: docs/reports/mejoras-v1.2.0/US-MF-01-report.md · Quality: quality/reports/mejoras-v1.2.0/US-MF-01-quality.json
- Feature: tests/features/banco_preguntas/US-MF-01-importar-preguntas-desde-json.feature
- Steps: tests/step_defs/banco_preguntas/ (los tests nuevos no van en carpetas por incremento)
