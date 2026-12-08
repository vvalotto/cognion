# Contexto de Ejecución — US-MF-02

## Fuentes
- **Fuente HU:** `docs/specs/mejoras-v1.2.0/US-MF-02.md`, Issue [#617](https://github.com/vvalotto/cognion/issues/617)
- **Fuente arquitectura:** `CLAUDE.md`, `docs/rf/ARQ_v1.md`, `ADR-002`, `ADR-014`, `ADR-026`, `ADR-031` a `ADR-033`, plan §3 y §4.2
- **UX:** `docs/design/ux/wireframes-actividad-evaluativa.md` §6, `wireframes-actividad-evaluativa-en-vivo.md` §9 y su prototipo

## Historia de Usuario
- **ID:** US-MF-02 — El docente elimina una actividad que nadie inició
- **Tipo:** nueva funcionalidad
- **Puntos:** 5 (estimados al iniciar; la spec no los trae) · **Patrón activo:** `clean-architecture-bc`
- **Iteración:** plan de mejoras funcionales sobre `v1.1.0`, etapa 2 (rama `feature/US-MF-02-eliminar-actividades`)

## Decisiones de Ejecución
- **BDD:** Sí. Los criterios de aceptación están en la spec, aprobada por Víctor el 2026-12-05.
- **skip_bdd:** false
- **Fases a ejecutar:** 0 a 9
- **Base de datos:** `DATABASE_URL` inline a una base `*_test`.

## Umbrales
pylint ≥ 8.0 · CC ≤ 10 · MI ≥ 20 · cobertura ≥ 95 % · `max_cbo = 12`

## Rutas
- Plan: docs/plans/mejoras-v1.2.0/US-MF-02-plan.md · Reporte: docs/reports/mejoras-v1.2.0/US-MF-02-report.md · Quality: quality/reports/mejoras-v1.2.0/US-MF-02-quality.json
- Feature: tests/features/actividad_evaluativa/US-MF-02-eliminar-actividades-no-iniciadas.feature
- Steps: tests/step_defs/actividad_evaluativa/ (los tests nuevos no van en carpetas por incremento)
