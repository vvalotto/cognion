# BL-020 — Mejoras funcionales sobre `v1.1.0` (`v1.2.0`)

| Campo | Valor |
|-------|-------|
| Tipo | Plan de mejoras funcionales (no es un incremento del plan original) |
| Fecha apertura | 2026-12-05 |
| Fecha cierre | 2026-12-07 |
| Git tag inicial | `v1.1.0` (`BL-019`) |
| Git tag cierre | `v1.2.0` |
| Milestone | [Mejoras funcionales v1.2.0](https://github.com/vvalotto/cognion/milestone/19) (6 Issues cerrados, 0 abiertos; cerrado al publicar la versión) |
| Estado | ✅ Completado, con los límites de *No verificado* |
| DoD | [Plan](../../docs/plans/mejoras-v1.2.0/plan.md) §6: historias mergeadas; suite, contratos y guardas en verde; UAT en navegador real sin hallazgos 🔴; documentación viva al día |

---

## Descripción

- `US-MF-01` (#616): importar preguntas al banco desde un archivo JSON (`RF-07`, `ADR-036`), con el skill `generar-preguntas`.
- `US-MF-02` (#617): eliminar actividades que nadie inició.
- `US-MF-03` (#618): el estudiante exporta a PDF su evaluación finalizada (`ADR-037`).
- `US-MF-04a` (#619): cerrar y reabrir una comisión (revisa `ADR-034`).
- `US-MF-04b` (#749): resultado final por estudiante de una comisión cerrada y reporte en PDF (`ADR-038`).
- `US-MF-04c` (#750): criterio del cálculo configurable por comisión, con vista previa.
- Dependencias de desarrollo con alertas, actualizadas (PR #753).

---

## Inventario de Configuration Items

| CI | Artefacto | Tipo | Descripción |
|----|-----------|------|-------------|
| CI-D76 | `docs/specs/mejoras-v1.2.0/`, `docs/plans/mejoras-v1.2.0/`, `docs/reports/mejoras-v1.2.0/` | Documento | Plan, specs, planes y reportes de las historias |
| CI-D77 | `docs/adr/ADR-036` a `ADR-038`, `docs/design/ux/` (wireframes y prototipos nuevos), `CHANGELOG.md` (`[1.2.0]`) | Documento | Decisiones, diseño aprobado y notas de la versión |
| CI-C45 | `src/banco_preguntas/`, `src/actividad_evaluativa/`, `src/identidad/`, `src/analytics/`, `src/notificaciones/`, tres migraciones en `migrations/versions/` | Código de backend | Las cuatro mejoras |
| CI-F15 | `frontend/src/` (importación, eliminación, descarga de PDF, cierre de comisión, resultado y parámetros) | Código de frontend | Pantallas de las mejoras |
| CI-T29 | `tests/` de las historias, `tests/uat/transversal/capa2_bl020.py` | Tests | Unitarios, integración, BDD y UAT |
| CI-T30 | `quality/reports/designreviewer/BL-020-designreviewer.json`, `quality/reports/uat/mejoras-v1.2.0/` | Herramienta | Salida de cierre y evidencia del UAT |

---

## Métricas al cerrar

**Backend** (CI de `develop`, corrida 47929549916):
- `pytest`: **3450 pasan**, 4 omitidos, 0 fallos (`BL-019`: 3076)
- Cobertura: **97.42 %** (`BL-019`: 97.18 %)
- `ruff check src/`: 0 violaciones · `mypy src/`: 0 errores (432 archivos) · `pylint src/`: **9.59/10** (igual que `BL-019`)
- `lint-imports`: **12 contratos cumplidos, 0 rotos**
- `pip-audit`: sin vulnerabilidades conocidas (`quality-agents`, instalado desde una URL, no se audita)

**Frontend:** `vitest run`: **998 pasan** (123 archivos; `BL-019`: 921) · Playwright: 13 de 13 · `npm audit`: 0 vulnerabilidades.

**Diseño:** DesignReviewer: **0 CRITICAL**, 165 advertencias sobre 432 archivos (`BL-019`: 166 sobre 366). El tope del trinquete subió 2 en
`US-MF-03`, con su motivo en `quality/designreviewer-limite.json`.

**Migraciones de esquema:** tres nuevas (cierre de comisión, resultado de cierre, parámetros de cálculo); 23 en total.

**Proceso:** las 6 historias tienen una mediana de 117,5 min de `implement-us` (tiempo de reloj, con esperas de tests y aprobaciones);
ningún ajuste (`US-ADJ`) en este plan.

---

## UAT de cierre

`quality/reports/uat/mejoras-v1.2.0/report.md` (diseño en `design.md`), sobre `develop` en `3bf4d79`:

- Capa 2 HTTP: mejoras 41/41 y regresión de las UAT anteriores, todas correctas.
- Los mismos datos servidos por `v1.1.0` y por la versión nueva: 1396 consultas, sin diferencias inesperadas.
- Navegador (escritorio y 375 px emulados): los circuitos de las cuatro mejoras, sesión en vivo y reporte de desempeño.
- Actualización de una base de `v1.1.0` con respaldo y ensayo de restauración.
- Sin hallazgos 🔴 ni 🟡. Tres 🟢 de presentación.

**No verificado** (riesgo aceptado):
- **Uso en una clase real.**
- **Servidor con dominio, certificado y firewall** (Issue #624), incluidos `desplegar` y `rollback` con las migraciones nuevas.
- **Celular real** y **envío real de correo**.

---

## Publicación (2026-12-07)

PR [#755](https://github.com/vvalotto/cognion/pull/755) a `main` (`a88d66e`) con el CI en verde y tag `v1.2.0`. CD del tag en verde:
imagen `ghcr.io/vvalotto/cognion:v1.2.0` y [release](https://github.com/vvalotto/cognion/releases/tag/v1.2.0) con
`cognion-1.2.0-instalacion.tar.gz`. La imagen publicada no se instaló en ningún servidor.

---

## Actualización de la matriz de trazabilidad

`RF-07` pasa a **Validado** (desde JSON, `ADR-036`). Las mejoras sin `RF` asignado quedan anotadas como validadas en `BL-020`.

---

## Pendiente que queda abierto

- [#624](https://github.com/vvalotto/cognion/issues/624): instalación y ensayo en el servidor.
- Los tres 🟢 del UAT.
- `RF-18` (KPIs históricos), diferido.
- Hallazgos de severidad Baja `VT-05`, `FE-05` y `FE-06`.
- Dependencias: salto a Vitest 5 (PRs #612 y #615).
- [#496](https://github.com/vvalotto/cognion/issues/496) y [#500](https://github.com/vvalotto/cognion/issues/500).
- Nube (Iteraciones 2 y 3 del Incremento 8): sin cambios.

---

## Retrospectiva

- **Lo que funcionó:** partir la cuarta mejora en tres historias que se pudieron probar y mergear por separado; fijar el resultado del
  cierre como foto con sus parámetros, que hizo verificable cada número.
- **Lo que costó:** la suite completa tarda unos 30 minutos; la Mac con carga alta hizo fallar tests y mediciones que en el CI pasan.
- **Qué ajustar:** un script de comparación tiene que fallar si no recibe lo que espera; el de H7 dio «0 diferencias» comparando dos
  veces la página del frontend.
