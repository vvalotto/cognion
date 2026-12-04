# Contexto de Ejecución — US-ADJ-70

## Fuentes
- **Fuente HU:** `docs/specs/ajustes/US-ADJ-70.md` (aprobada el 2026-12-03)
- **Fuente Arquitectura:** `docs/rf/ARQ_v1.md`, `CLAUDE.md`, `ADR-013`

## Historia de Usuario
- **ID:** US-ADJ-70
- **Título:** El servidor no publica páginas rotas y una opción fuera de rango se rechaza
- **Tipo:** corrección de dos defectos (`RI-06`, `RI-07`)
- **Puntos:** 1
- **Prioridad:** antes de `BL-019`

## Decisiones de Ejecución
- **BDD:** Sí — cambia comportamiento observable (404 y 422)
- **skip_bdd:** false
- **Fases a ejecutar:** 0 a 9

## Perfil Activo
- **Perfil:** clean-architecture-bc
- **Patrón arquitectónico:** clean-architecture
- **Umbrales de calidad:** los del perfil y los gates de `CLAUDE.md` (DesignReviewer con trinquete, `lint-imports`, mypy)

## Rutas de Artefactos
- Contexto: docs/plans/inc12/US-ADJ-70-context.md
- BDD feature: tests/features/transversal/US-ADJ-70-servidor-y-opcion-fuera-de-rango.feature
- Plan: docs/plans/inc12/US-ADJ-70-plan.md
- Reporte: docs/reports/inc12/US-ADJ-70-report.md
- Quality report: quality/reports/inc12/US-ADJ-70-quality.json
