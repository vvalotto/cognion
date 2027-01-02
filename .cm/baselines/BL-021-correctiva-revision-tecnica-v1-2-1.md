# BL-021 — Correcciones de la revisión técnica sobre `v1.2.0` (`v1.2.1`)

| Campo | Valor |
|-------|-------|
| Tipo | Iteración correctiva (no es un incremento del plan original) |
| Fecha apertura | 2026-12-08 |
| Fecha cierre | 2026-12-11 |
| Git tag inicial | `v1.2.0` (`BL-020`) |
| Git tag cierre | `v1.2.1` |
| Milestone | [Iteración correctiva — Revisión técnica](https://github.com/vvalotto/cognion/milestone/22) (4 Issues cerrados, 0 abiertos; cerrado al publicar la versión) |
| Estado | ✅ Completado, con los límites de *No verificado* |
| DoD | [Plan maestro](../../docs/revision-tecnica-2026-12/plan-maestro.md): las cuatro historias mergeadas; suite, contratos y guardas en verde; UAT sin hallazgos 🔴; documentación viva al día |

---

## Descripción

Sale de la revisión técnica por Bounded Context de diciembre de 2026 (`docs/revision-tecnica-2026-12/`). Sin funcionalidad nueva.

- `US-RT-01` (#766): editar una pregunta usada crea una versión y no se da de baja ni se mueve una pregunta que una actividad necesita (`ADR-039`).
- `US-RT-02` (#767): la comisión es obligatoria en la actividad y solo rinden los estudiantes de sus comisiones (`ADR-040`); migración de datos.
- `US-RT-03` (#768): el cierre de una actividad no queda a medias y se puede repetir; la nota final cuenta solo actividades terminadas y la comisión no se cierra con actividades sin terminar (`ADR-041`).
- `US-RT-04` (#769): intentos fallidos de ingreso atómicos, contraseña de hasta 72 bytes, correo normalizado en minúsculas (migración que aborta si dos cuentas chocan) y tiempo límite del envío SMTP.

---

## Inventario de Configuration Items

| CI | Artefacto | Tipo | Descripción |
|----|-----------|------|-------------|
| CI-D78 | `docs/revision-tecnica-2026-12/`, `docs/plans/correctiva-rt/`, `docs/specs/correctiva-rt/`, `docs/reports/correctiva-rt/` | Documento | Revisión, planes, specs y reportes |
| CI-D79 | `docs/adr/ADR-039` a `ADR-041`, `docs/design/domain/` (modelos de Identidad, Banco y Actividad Evaluativa), `CHANGELOG.md` (`[1.2.1]`) | Documento | Decisiones, modelos y notas de la versión |
| CI-C46 | `src/identidad/`, `src/banco_preguntas/`, `src/actividad_evaluativa/`, `src/analytics/`, `src/shared/frameworks/smtp.py`, dos migraciones en `migrations/versions/` | Código de backend | Las cuatro correcciones |
| CI-F16 | `frontend/src/` (avisos de cierre bloqueado y de vista previa, comisión en el alta de actividad) | Código de frontend | Pantallas afectadas |
| CI-T31 | `tests/` de las historias, `tests/uat/transversal/capa2_bl021.py` | Tests | Unitarios, integración, BDD y UAT |
| CI-T32 | `quality/reports/designreviewer/BL-021-designreviewer.json`, `quality/reports/uat/correctiva-v1.2.1/` | Herramienta | Salida de cierre y evidencia del UAT |

---

## Métricas al cerrar

**Backend** (CI de `develop`, corrida 48798341897):
- `pytest`: **3605 pasan**, 4 omitidos, 0 fallos (`BL-020`: 3450)
- Cobertura: **97.48 %** (`BL-020`: 97.42 %)
- `ruff check src/`: 0 violaciones · `mypy src/`: 0 errores (440 archivos) · `pylint src/`: **9.57/10** (`BL-020`: 9.59)
- `lint-imports`: **12 contratos cumplidos, 0 rotos**

**Frontend:** `vitest run`: **1005 pasan** (124 archivos; `BL-020`: 998) · Playwright: 13 de 13.

**Diseño:** DesignReviewer: **0 CRITICAL**, 164 advertencias (`BL-020`: 165); el trinquete bajó 1 en `US-RT-03` y se mantuvo en `US-RT-04`.

**Migraciones de esquema:** dos nuevas (comisiones de las actividades, `US-RT-02`, y correos en minúsculas con su restricción, `US-RT-04`); 25 en total.

**Proceso:** `scripts/metricas_de_proceso.py` agrupa las 4 historias como «Correctiva» (media 87,1 min de reloj, con esperas de tests y aprobaciones); ningún ajuste (`US-ADJ`).

> **Nota del 2026-12-25** (revisión de métricas; el resto de la baseline no cambió): los 87,1 min son la **mediana**, no la media; la media de las 4 historias es 105,1 min.

---

## UAT

Capa 1 (CI), Capa 2 (HTTP) y navegador real en `quality/reports/uat/correctiva-v1.2.1/report.md`: sin hallazgos 🔴 ni 🟡.

## No verificado

Celular real; uso en una clase real; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; la migración de correos sobre los datos reales de un servidor.

---

## Publicación (2026-12-11)

PR [#782](https://github.com/vvalotto/cognion/pull/782) a `main` (`046bb0b`) con el CI en verde y tag `v1.2.1`. CD del tag en verde:
imagen `ghcr.io/vvalotto/cognion:v1.2.1` y [release](https://github.com/vvalotto/cognion/releases/tag/v1.2.1) con
`cognion-1.2.1-instalacion.tar.gz`. La imagen publicada no se instaló en ningún servidor.
