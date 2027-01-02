# BL-023 — Tercera tanda de la revisión técnica sobre `v1.2.2` (`v1.2.3`)

| Campo | Valor |
|-------|-------|
| Tipo | Iteración correctiva (no es un incremento del plan original) |
| Fecha apertura | 2026-12-13 |
| Fecha cierre | 2026-12-14 |
| Git tag inicial | `v1.2.2` (`BL-022`) |
| Git tag cierre | `v1.2.3` |
| Milestone | [Iteración correctiva 3 — Revisión técnica](https://github.com/vvalotto/cognion/milestone/24) (3 Issues cerrados, 0 abiertos; cerrado al publicar la versión) |
| Estado | ✅ Completado, con los límites de *No verificado* |
| DoD | [Plan](../../docs/plans/correctiva-rt-3/plan.md): las tres historias mergeadas; suite, contratos y guardas en verde; UAT sin hallazgos 🔴; documentación viva al día |

---

## Descripción

Tercera tanda de la revisión técnica de diciembre de 2026 (`docs/revision-tecnica-2026-12/`). Sin funcionalidad nueva ni migraciones.

- `US-RT-11` (#776): limpieza de los hallazgos menores de CodeGuard (líneas de más de 100 caracteres, complejidad de dos funciones, código sin uso).
- `US-RT-08` (#773): dar de baja una cuenta le corta la sesión en el siguiente pedido y en el canal en vivo; un docente solo ve lo de sus comisiones (revisión y sesiones en vivo); una sola regla de acceso del docente en Actividad Evaluativa.
- `US-RT-10` (#775): una materia dada de baja se consulta pero no admite crear (pregunta, importación, comisión, actividad, sesión en vivo: 422); un solo servicio de autorización de materia en Banco y un solo control de comisión en Identidad, con `docente_id` obligatorio; los informes cuentan lo no respondido como incorrecto, igual que la nota final, y lo dicen en siete pantallas.
- Hallazgo del UAT, arreglado en la rama de cierre: el banco de una materia dada de baja quedaba en «Cargando…»; ahora se abre (solo `frontend/`).

**Efecto visible:** los porcentajes de las evaluaciones con preguntas en blanco bajan respecto de `v1.2.2` (quien respondió 1 de 4 pasa de 100 % a 25 %).

---

## Inventario de Configuration Items

| CI | Artefacto | Tipo | Descripción |
|----|-----------|------|-------------|
| CI-D82 | `docs/plans/correctiva-rt-3/`, `docs/specs/correctiva-rt/` (`US-RT-08`, `US-RT-10`, `US-RT-11`), `docs/reports/correctiva-rt/`, `docs/plans/correctiva-rt/` | Documento | Plan, specs, planes y reportes |
| CI-D83 | `docs/design/ux/wireframes-analytics.md` §7, `docs/adr/` (enmienda de `ADR-013`), `CHANGELOG.md` (`[1.2.3]`) | Documento | Rótulo de los informes, sesión y notas de la versión |
| CI-C48 | `src/banco_preguntas/`, `src/identidad/`, `src/actividad_evaluativa/`, `src/analytics/frameworks/adapters/`, `src/shared/`, `src/composicion/adaptadores.py` | Código de backend | Las tres correcciones |
| CI-F18 | `frontend/src/components/CriterioSinResponder.tsx`, `frontend/src/pages/analytics/`, `frontend/src/pages/banco-preguntas/Banco.tsx` | Código de frontend | Rótulo de los informes y banco de una materia de baja |
| CI-T35 | `tests/` de las historias, `tests/uat/transversal/capa2_bl023.py` | Tests | Unitarios, integración, BDD y UAT |
| CI-T36 | `quality/reports/designreviewer/BL-023-designreviewer.json`, `quality/reports/uat/correctiva-v1.2.3/` | Herramienta | Salida de cierre y evidencia del UAT |

---

## Métricas al cerrar

**Backend** (suite completa local sobre `develop` en `2f4d2c89` y CI del PR #796):
- `pytest`: **3772 pasan**, 4 omitidos, 0 fallos (`BL-022`: 3712)
- Cobertura: **98.13 %** (`BL-022`: 97.90 %)
- `ruff check src/`: 0 violaciones · `mypy src/`: 0 errores (444 archivos) · `lint-imports`: **12 contratos cumplidos, 0 rotos**

**Frontend:** `vitest run`: **1014 pasan** (126 archivos; `BL-022`: 1012) · Playwright en verde en el CI.

**Diseño:** DesignReviewer: **0 CRITICAL**, 160 advertencias (`BL-022`: 161); el trinquete bajó a 160 en este cierre.

**Migraciones de esquema:** ninguna nueva (25 en total).

> **Nota del 2026-12-25** (revisión de métricas; el resto de la baseline no cambió): faltaba la métrica de proceso. Las 3 historias (`US-RT-08`, `US-RT-10` y `US-RT-11`) tienen una mediana de 131,3 min de `implement-us`; tiempo de reloj, con esperas de tests y aprobaciones; ningún ajuste (`US-ADJ`). Los tres trackers no registran todas las fases básicas.

---

## UAT

Capa 1 (CI), Capa 2 (HTTP) y navegador real en `quality/reports/uat/correctiva-v1.2.3/report.md`: un hallazgo 🟡 (banco de una materia dada de baja), corregido; sin hallazgos 🔴.

## No verificado

Celular real; uso en una clase real; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; instalar la imagen publicada en un servidor.

---

## Publicación (2026-12-14)

PR [#798](https://github.com/vvalotto/cognion/pull/798) a `main` (`9279051`), mergeado sin esperar su CI completo porque `main` tenía el mismo contenido que `develop` y su suite ya había pasado ahí (PR [#796](https://github.com/vvalotto/cognion/pull/796) y [#797](https://github.com/vvalotto/cognion/pull/797)). Tag `v1.2.3`. CD del tag en verde:
imagen `ghcr.io/vvalotto/cognion:v1.2.3` y [release](https://github.com/vvalotto/cognion/releases/tag/v1.2.3) con
`cognion-1.2.3-instalacion.tar.gz`. La imagen publicada no se instaló en ningún servidor.
