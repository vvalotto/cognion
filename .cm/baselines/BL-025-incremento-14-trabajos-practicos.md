# BL-025 — Incremento 14: evaluación de trabajos prácticos

| Campo | Valor |
|-------|-------|
| Tipo | Incremento |
| Fecha apertura | 2026-12-31 |
| Fecha cierre | 2027-01-02 |
| Git tag inicial | `v1.3.0` (`BL-024`) |
| Git tag cierre | `v1.4.0` |
| Milestone | [Incremento 14](https://github.com/vvalotto/cognion/milestone/26) (7 Issues cerrados, 0 abiertos) |
| Estado | ✅ Completado, con los límites de *No verificado* |
| DoD | [Plan](../../docs/plans/inc14/inc14-trabajos-practicos-plan.md): tres iteraciones integradas; suite, contratos y guardas en verde; UAT sin hallazgos 🔴; documentación viva al día |

---

## Descripción

Los docentes evalúan desde el celular los trabajos prácticos por grupo, Cognión calcula las notas y cada estudiante ve las de su grupo (`RF-27` a `RF-34`). Reemplaza a una planilla. Contexto nuevo: Trabajos prácticos (`ADR-044`).

- **Iteración 1 — Preparar:** definir el trabajo, sus entregas y rúbricas (`US-14.1.1`); grupos y su reparto entre docentes (`US-14.1.2`).
- **Iteración 2 — Evaluar:** evaluar desde el celular (`US-14.2.1`); calcular, cerrar y reabrir (`US-14.2.2`).
- **Iteración 3 — Resultados:** nota final (`US-14.3.1`); resumen, PDF y aviso al cerrar la comisión (`US-14.3.2`); lo que ve el estudiante (`US-14.3.3`).
- **Ajustes de la revisión de Víctor (solo `frontend/`):** tarjeta en los dos inicios y entrada por la materia, en lugar del selector de comisión.

El incremento se integró en una rama propia, para dejar `develop` libre para `1.3.x`. No hizo falta ninguna corrección `1.3.x`.

---

## Inventario de Configuration Items

| CI | Artefacto | Tipo | Descripción |
|----|-----------|------|-------------|
| CI-D86 | `docs/requirements/`, `docs/rf/inc14-*`, `docs/plans/inc14/`, `docs/specs/inc14/`, `docs/reports/inc14/` | Documento | Descubrimiento, requerimientos, plan, specs y reportes |
| CI-D87 | `docs/adr/ADR-044`, `docs/design/`, `docs/architecture/`, `docs/traceability/matrix.md`, `docs/INSTALACION.md`, `CHANGELOG.md` | Documento | Decisión, diseño y documentación viva |
| CI-C51 | `src/trabajos_practicos/`, `src/composicion/` | Código de backend | Contexto nuevo y sus conexiones |
| CI-C52 | `migrations/versions/` de `f7a9` a `d1e3f5a7b9c2` | Migraciones | Tablas de trabajos prácticos |
| CI-F25 | `frontend/src/` | Código de frontend | Pantallas de trabajos prácticos, inicios y menú |
| CI-T39 | `tests/` de las historias, `tests/uat/transversal/capa2_inc14.py`, `sembrar_prueba_inc14.py` | Tests | Unitarios, integración, BDD y UAT |
| CI-T40 | `quality/reports/inc14/`, `quality/reports/uat/inc14/`, `quality/reports/architectanalyst/BL-025-*`, `quality/reports/designreviewer/BL-025-*`, `quality/reports/metricas/` | Herramienta | Evidencia de calidad y del cierre |

---

## Métricas al cerrar

**Backend** (suite completa local en `8ef42d9a`; después solo cambiaron `frontend/`, documentos y la versión):
- `pytest`: **4256 pasan**, 4 omitidos, 0 fallos (`BL-024`: 3829)
- Cobertura: **98,49 %** (`BL-024`: 98,14 %); 99,33 % en `trabajos_practicos`
- `mypy src/`: 0 errores (579 archivos) · `lint-imports`: **13 contratos cumplidos, 0 rotos**

**Frontend:** `vitest run`: **1141 pasan** (`BL-024`: 1025).

**Diseño:** DesignReviewer: **0 CRITICAL**, 161 advertencias (`BL-024`: 151; las 10 de más son de dos analizadores que sumó `quality-agents` 0.5.1). Ninguna en `trabajos_practicos`. ArchitectAnalyst: 5 CRITICAL, los mismos que da `v1.3.0` medida con la misma versión; 0 ciclos, 0 violaciones de capas.

**Proceso:** 7 historias, mediana de 44,8 min de `implement-us` (Incremento 13: 49,4); tiempo de reloj. Ningún ajuste (`US-ADJ`).

**Migraciones de esquema:** cinco nuevas (32 en total), que solo agregan tablas.

---

## UAT

Capa 1, Capa 2 (HTTP, 81/81) sobre una copia migrada de una base de `v1.3.0`, y navegador real, en `quality/reports/uat/inc14/report.md`: sin hallazgos 🔴; dos 🟡 corregidos en la revisión de Víctor y uno ⚪ abierto (el círculo que falta con más de cinco personas). Las notas de una planilla real coincidieron en las Iteraciones 2 y 3: 60 de entregas y 31 finales.

## Revisión funcional

Víctor la empezó el 2027-01-02 sobre una instalación local. Pidió tres cambios de pantalla: dos están en esta versión; el tercero, llevar la estética de trabajos prácticos a toda la aplicación, va en un incremento propio (`docs/design/ux/wireframes-estetica-general.md`). Dos dudas más al usarla, sin cambios en esta versión: el grupo que sigue aparece solo en el recuadro azul y no en la lista (decidió dejarlo así), y una comisión sin trabajo práctico no dice que los grupos se arman después de definirlo (anotado para ese incremento).

## Retrospectiva

- El recorrido desde el inicio no estaba en la maqueta: por eso faltaba la tarjeta y la entrada no seguía el camino de las otras secciones. La próxima maqueta empieza en la pantalla de inicio.
- Calcular las notas contra una planilla real dio más confianza que los casos inventados.

## No verificado

Evaluar en un iPhone y el tiempo que lleva cada grupo (`RNF-USA-3`, queda en Implementado); el trabajo práctico y los grupos reales de Gestión de Proyectos; uso en una clase; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; migración de una base grande.

## Publicación (2027-01-02)

PR [#865](https://github.com/vvalotto/cognion/pull/865) a `develop`, con su CI en verde; PR [#866](https://github.com/vvalotto/cognion/pull/866) a `main` (`f680ae5a`), mergeado sin esperar su CI, con el OK de Víctor, porque el contenido es el mismo que ya había pasado. Tag `v1.4.0`. CD del tag en verde: imagen `ghcr.io/vvalotto/cognion:v1.4.0` y [release](https://github.com/vvalotto/cognion/releases/tag/v1.4.0) con `cognion-1.4.0-instalacion.tar.gz`. La imagen publicada no se instaló en ningún servidor.
