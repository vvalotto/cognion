# BL-022 — Segunda tanda de la revisión técnica sobre `v1.2.1` (`v1.2.2`)

| Campo | Valor |
|-------|-------|
| Tipo | Iteración correctiva (no es un incremento del plan original) |
| Fecha apertura | 2026-12-11 |
| Fecha cierre | 2026-12-12 |
| Git tag inicial | `v1.2.1` (`BL-021`) |
| Git tag cierre | `v1.2.2` |
| Milestone | [Iteración correctiva 2 — Revisión técnica](https://github.com/vvalotto/cognion/milestone/23) (3 Issues cerrados, 0 abiertos; cerrado al publicar la versión) |
| Estado | ✅ Completado, con los límites de *No verificado* |
| DoD | [Plan](../../docs/plans/correctiva-rt-2/plan.md): las tres historias mergeadas; suite, contratos y guardas en verde; UAT sin hallazgos 🔴; documentación viva al día |

---

## Descripción

Segunda tanda de la revisión técnica de diciembre de 2026 (`docs/revision-tecnica-2026-12/`). Sin funcionalidad nueva ni migraciones.

- `US-RT-07` (#772): editar un verdadero/falso exige su respuesta correcta (antes quedaba en «Falso» sin avisar) y tests de materias.
- `US-RT-06` (#771): los avisos de actividad no llegan a cuentas deshabilitadas, no hacen fallar la operación, un solo caso de uso protegido y fechas en hora de Argentina.
- `US-RT-05` (#770): una sola regla de alta (comisión activa y abierta) para el registro, el autoregistro y las invitaciones; la invitación individual sirve una sola vez; eliminar una comisión o un estudiante mira lo que los usa (invitaciones, actividades, sesiones y participaciones en vivo); tests de editar, activar y eliminar cuentas y comisiones.
- Hallazgo del UAT, arreglado en la rama de cierre: el registro con una comisión cerrada o de baja mostraba «link no correcto»; ahora lo dice con claridad (solo `frontend/`).

---

## Inventario de Configuration Items

| CI | Artefacto | Tipo | Descripción |
|----|-----------|------|-------------|
| CI-D80 | `docs/plans/correctiva-rt-2/`, `docs/specs/correctiva-rt/` (`US-RT-05` a `US-RT-07`), `docs/reports/correctiva-rt/`, `docs/plans/correctiva-rt/` | Documento | Plan, specs, planes y reportes |
| CI-D81 | `docs/design/domain/BC-identidad-modelo.md`, `docs/architecture/10-componentes-identidad.md`, `CHANGELOG.md` (`[1.2.2]`) | Documento | Modelo, componentes y notas de la versión |
| CI-C47 | `src/identidad/`, `src/banco_preguntas/`, `src/notificaciones/`, `src/actividad_evaluativa/publico.py`, `src/composicion/adaptadores.py` | Código de backend | Las tres correcciones |
| CI-F17 | `frontend/src/lib/invitacion-motivos.ts`, `frontend/src/pages/identidad/RegistroError.tsx` | Código de frontend | Mensajes de comisión cerrada o de baja |
| CI-T33 | `tests/` de las historias, `tests/uat/transversal/capa2_bl022.py` | Tests | Unitarios, integración, BDD y UAT |
| CI-T34 | `quality/reports/designreviewer/BL-022-designreviewer.json`, `quality/reports/uat/correctiva-v1.2.2/` | Herramienta | Salida de cierre y evidencia del UAT |

---

## Métricas al cerrar

**Backend** (CI de `develop`, corrida 49030252106):
- `pytest`: **3712 pasan**, 4 omitidos, 0 fallos (`BL-021`: 3605)
- Cobertura: **97.90 %** (`BL-021`: 97.48 %)
- `ruff check src/`: 0 violaciones · `mypy src/`: 0 errores (440 archivos) · `lint-imports`: **12 contratos cumplidos, 0 rotos**

**Frontend:** `vitest run`: **1012 pasan** (125 archivos; `BL-021`: 1005) · Playwright en verde en el CI.

**Diseño:** DesignReviewer: **0 CRITICAL**, 161 advertencias (`BL-021`: 164); el trinquete bajó 3 en `US-RT-06` y se mantuvo en `US-RT-05` y `US-RT-07`.

**Migraciones de esquema:** ninguna nueva (25 en total).

> **Nota del 2026-12-25** (revisión de métricas; el resto de la baseline no cambió): faltaba la métrica de proceso. Las 3 historias (`US-RT-05` a `US-RT-07`) tienen una mediana de 22,4 min de `implement-us`; tiempo de reloj, con esperas de tests y aprobaciones; ningún ajuste (`US-ADJ`).

---

## UAT

Capa 1 (CI), Capa 2 (HTTP) y navegador real en `quality/reports/uat/correctiva-v1.2.2/report.md`: un hallazgo 🟡 (mensaje del registro con la comisión cerrada), corregido; sin hallazgos 🔴.

## No verificado

Celular real; uso en una clase real; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; instalar la imagen publicada en un servidor.

---

## Publicación (2026-12-12)

PR [#790](https://github.com/vvalotto/cognion/pull/790) a `main` (`c379223`), mergeado sin esperar su CI porque `main` tiene el mismo commit que `develop` y su suite ya había pasado ahí (CI de `develop` en `d2ea461`; el arreglo de frontend pasó en el PR [#789](https://github.com/vvalotto/cognion/pull/789)). Tag `v1.2.2`. CD del tag en verde:
imagen `ghcr.io/vvalotto/cognion:v1.2.2` y [release](https://github.com/vvalotto/cognion/releases/tag/v1.2.2) con
`cognion-1.2.2-instalacion.tar.gz`. La imagen publicada no se instaló en ningún servidor.
