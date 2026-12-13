# Contexto de Ejecución — US-RT-11

## Fuentes
- **Fuente HU:** `docs/specs/correctiva-rt/US-RT-11.md`, Issue [#776](https://github.com/vvalotto/cognion/issues/776)
- **Fuente arquitectura:** `CLAUDE.md`, `ADR-033`, `docs/plans/correctiva-rt-3/plan.md`
- **Hallazgos de origen:** `*-CG-*` en `docs/revision-tecnica-2026-12/*/01-codeguard.md`

## Historia de Usuario
- **ID:** US-RT-11 — Limpieza de hallazgos menores de CodeGuard
- **Tipo:** refactor sin cambio de comportamiento (backend) · **Patrón activo:** `clean-architecture-bc`
- **Iteración:** Iteración correctiva 3, historia 1 de 3 (rama `feature/US-RT-11-limpieza-codeguard`)

## Decisiones de Ejecución
- **BDD:** pocos escenarios de verificación técnica; se resuelven con tests de guarda (no hay comportamiento de usuario). **Fases:** 0 a 9.
- **Base de datos:** `DATABASE_URL` inline a una base `*_test` descartable; nunca la de desarrollo.
- **Sin ADR nuevo.**

## Umbrales
pylint ≥ 8.0 · CC ≤ 10 · MI ≥ 20 · cobertura ≥ 95 % · `max_cbo = 12` · trinquete DesignReviewer 161

## Rutas
- Plan: docs/plans/correctiva-rt/US-RT-11-plan.md · Reporte: docs/reports/correctiva-rt/US-RT-11-report.md · Quality: quality/reports/correctiva-rt/US-RT-11-quality.json
