# BL-024 — Incremento 13: un estudiante en varias materias

| Campo | Valor |
|-------|-------|
| Tipo | Incremento |
| Fecha apertura | 2026-12-16 |
| Fecha cierre | 2026-12-21 |
| Git tag inicial | `v1.2.3` (`BL-023`) |
| Git tag cierre | `v1.3.0` (2026-12-21) |
| Milestone | [Incremento 13](https://github.com/vvalotto/cognion/milestone/25) (10 Issues cerrados, 0 abiertos) |
| Estado | ✅ Completado, con los límites de *No verificado* |
| DoD | [Plan](../../docs/plans/inc13/plan.md): tres iteraciones mergeadas; suite, contratos y guardas en verde; UAT sin hallazgos 🔴; documentación viva al día |

---

## Descripción

Con una sola cuenta, un estudiante cursa varias materias a la vez y puede recursar en otra comisión, conservando lo rendido en cada cursada (`RF-26`, `ADR-042`). Reemplaza al Issue #764.

- **Iteración 1 — Modelo:** la inscripción es un registro propio (`US-13.1.1`) y el resto del sistema la lee (`US-13.1.2`).
- **Iteración 2 — Estudiante:** registro sin materia (`US-13.2.1`), «Mis materias» (`US-13.2.2`), dejar y cambiar de comisión (`US-13.2.3`), portal con varias comisiones (`US-13.2.4`).
- **Iteración 3 — Docente y administrador:** baja de un inscripto (`US-13.3.1`), inscripciones desde la cuenta (`US-13.3.2`), reapertura con conflicto (`US-13.3.3`), retiro de las invitaciones (`US-13.3.4`, `ADR-043`, `RF-01` retirado).
- **Arreglos del cierre:** la pantalla de inicio saluda por el nombre y el docente ve «Deshabilitada» en una comisión deshabilitada (solo `frontend/`); el CHANGELOG cuenta como documentación para el CI.

**Efecto visible:** los links de invitación ya emitidos dejan de servir. Actualizar exige respaldo y migración.

---

## Inventario de Configuration Items

| CI | Artefacto | Tipo | Descripción |
|----|-----------|------|-------------|
| CI-D84 | `docs/plans/inc13/`, `docs/specs/inc13/`, `docs/reports/inc13/` | Documento | Plan, specs, planes y reportes |
| CI-D85 | `docs/adr/ADR-042`, `ADR-043`, `docs/design/`, `docs/architecture/`, `docs/rf/RF_v1.md`, `docs/traceability/matrix.md`, `docs/INSTALACION.md`, `CHANGELOG.md` (`[Unreleased]`) | Documento | Decisiones, diseño y documentación viva |
| CI-C49 | `src/identidad/`, `src/actividad_evaluativa/`, `src/analytics/`, `src/composicion/` | Código de backend | Inscripciones y retiro de las invitaciones |
| CI-C50 | `migrations/versions/d5e7a9c1b3f6`, `e6f8a0b2c4d7` | Migraciones | Tabla `inscripcion`; borrado de `invitacion` |
| CI-F19 | `frontend/src/` | Código de frontend | «Mis materias», portal, pantallas del docente y del administrador |
| CI-T37 | `tests/` de las historias, `tests/uat/transversal/capa2_inc13.py` | Tests | Unitarios, integración, BDD y UAT |
| CI-T38 | `quality/reports/inc13/`, `quality/reports/uat/inc13/`, `quality/reports/architectanalyst/BL-024-*` | Herramienta | Evidencia de calidad y del cierre |

---

## Métricas al cerrar

**Backend** (suite completa local sobre `develop` en `743e876e` y CI):
- `pytest`: **3829 pasan**, 4 omitidos, 0 fallos (`BL-023`: 3772)
- Cobertura: **98,14 %** (`BL-023`: 98,13 %)
- `ruff check src/`: 0 violaciones · `mypy src/`: 0 errores (463 archivos) · `lint-imports`: **12 contratos cumplidos, 0 rotos**

**Frontend:** `vitest run`: **1025 pasan** (126 archivos; `BL-023`: 1014) · Playwright en verde en el CI.

**Diseño:** DesignReviewer: **0 CRITICAL**, 151 advertencias (`BL-023`: 160); el tope bajó de 159 a 151. ArchitectAnalyst: sin hallazgos reales (ruido conocido de `software_limpio#77`).

**Migraciones de esquema:** dos nuevas (27 en total).

> **Nota del 2026-12-25** (revisión de métricas; el resto de la baseline no cambió): faltaba la métrica de proceso. Las 10 historias del Incremento 13 tienen una mediana de 49,4 min de `implement-us` (`US-RT-09`, que salió en esta versión, 297,5 min); tiempo de reloj, con esperas de tests y aprobaciones; ningún ajuste (`US-ADJ`). También faltaba `quality/reports/designreviewer/BL-024-designreviewer.json`: se generó en esta fecha sobre el mismo `src/` de `v1.3.0` y da las 151 advertencias informadas.

---

## UAT

Capa 1 (CI), Capa 2 (HTTP, 34/34) sobre una copia migrada de una base de `v1.2.3`, y navegador real, en `quality/reports/uat/inc13/report.md`: un hallazgo 🟡 (rótulo de comisión deshabilitada), corregido; sin hallazgos 🔴.

## Revisión funcional (2026-12-22)

Víctor la hizo sobre `v1.3.0` en una instalación local desde cero (base `cognion_validacion`, código de `develop`, igual al del tag salvo documentación), con iPhone e iPad: **sin hallazgos**. Los registros del servidor no tienen errores. En ellos **no aparecen**: reabrir una comisión cuando eso dejaría a un inscripto en dos, la baja de un inscripto por el docente, inscribir o cambiar de comisión desde el administrador, el rechazo de un correo ya registrado y la recuperación de contraseña; los cubren los tests y el UAT, no esta revisión.

## No verificado

Uso en una clase real; migración sobre una base con datos reales; instalar desde la release descargada; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; instalar la imagen publicada en un servidor.

## Publicación (2026-12-21)

Preparación en el PR [#836](https://github.com/vvalotto/cognion/pull/836); PR [#837](https://github.com/vvalotto/cognion/pull/837) a `main` (`192631b0`), mergeado sin esperar su CI porque `main` quedó con el mismo contenido que `develop`, donde la suite ya había pasado. Tag `v1.3.0`. CD del tag en verde: imagen `ghcr.io/vvalotto/cognion:v1.3.0` y [release](https://github.com/vvalotto/cognion/releases/tag/v1.3.0) con `cognion-1.3.0-instalacion.tar.gz`. La imagen publicada no se instaló en ningún servidor.
