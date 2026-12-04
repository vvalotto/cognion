# BL-019 — Incremento 12: Calidad de diseño, Iteraciones 3 y 4 (`v1.1.0`)

| Campo | Valor |
|-------|-------|
| Tipo | Incremento de calidad (sin funcionalidad nueva; cambios de comportamiento declarados en el `CHANGELOG`) |
| Fecha apertura | 2026-11-28 |
| Fecha cierre | 2026-12-04 |
| Git tag inicial | `v1.0.1` (`BL-018`) |
| Git tag cierre | `v1.1.0` |
| Milestone | [Incremento 12 — Calidad de diseño](https://github.com/vvalotto/cognion/milestone/21) (24 Issues cerrados, 0 abiertos; se cierra al publicar la versión) |
| Estado | ✅ Completado, con **un criterio de versión estable pendiente** (uso en clase) y los límites de *No verificado* |
| DoD | Hallazgos Alta y Media de la revisión de diseño resueltos o decididos; guardas sin excepciones pendientes; suite, calidad y seguridad sin regresión respecto de `BL-018`; UAT de regresión sin hallazgos 🔴 |

---

## Descripción

Segunda y última entrega del **Incremento 12 — Calidad de diseño**. Sin BC ni RF nuevos. Destino previsto de la versión: un servidor de la Facultad (todavía no instalada).

- **Iteración 3 — Los eventos.** `US-12.3.1`: cada evento guardado lleva la versión de su esquema (`DM-02`; migración `a2b8d4f61c09`). `US-12.3.2`: los eventos son tipos que cada agregado emite y aplica, con un solo instante por hecho (`DM-01`, `DM-03`, `DM-06`). `US-12.3.3`: el tipo de pregunta se resuelve en Banco de Preguntas; una respuesta mal formada se rechaza con 422 (`DM-05`).
- **Iteración 4 — Las fronteras entre contextos.** `US-12.4.1` a `12.4.3`: interfaz pública por contexto y dependencias en un solo sentido (`ADR-033`, `ADR-034`). `US-12.4.4`: Analytics lee solo los eventos que cada reporte necesita (`ADR-032`). Frontend: tipos generados desde OpenAPI (`FE-01`), hook de consulta (`FE-02`), aviso de sesión vencida (`FE-03`) y `Content-Security-Policy` (`FE-04`).
- **Transversales.** Actualización y respaldo del servidor (`ADR-035`: `AQ-02`, `DO-06`), ubicación e índice de tests (`VT-04`), trinquete de DesignReviewer y retiro de ArchitectAnalyst del cierre (`IQ-02`, `IQ-03`), documentación (`PR-03`, `PR-04`, `DC-04`), métricas del proceso (`PR-01`, `PR-05`).
- **Cierre.** Revisión independiente de lo cambiado desde `v1.0.1`: hallazgos `RI-01` a `RI-07`, todos corregidos (`US-ADJ-70` para los dos últimos). Dependencias del frontend con alertas, actualizadas.

---

## Criterio de versión estable

Definido en [`inc12-proceso.md`](../../docs/plans/inc12/inc12-proceso.md).

| # | Criterio | Estado |
|---|----------|--------|
| 1 | Alcance: hallazgos Alta y Media resueltos o decididos | ✅ |
| 2 | Guardas: `import-linter` sin excepciones pendientes de migrar | ✅ |
| 3 | Regresión: suite en verde y UAT en navegador real | ✅ |
| 4 | Uso en una clase real o un ensayo completo | ⏳ **Pendiente.** Decisión de Víctor (2026-12-04): no se hace ahora; queda para más adelante |
| 5 | Baseline registrada y `v1.1.0` publicada | ✅ con este cierre y su tag |

**Decisión (Víctor, 2026-12-04):** publicar `v1.1.0` y cerrar `BL-019` con el criterio 4 pendiente, para desplegarla en un servidor de la Facultad. Se descartó publicarla como beta. La **congelación funcional se mantiene** mientras el criterio 4 no se cumpla o Víctor no decida otra cosa.

---

## Inventario de Configuration Items

| CI | Artefacto | Tipo | Descripción |
|----|-----------|------|-------------|
| CI-D74 | `docs/specs/inc12/`, `docs/plans/inc12/`, `docs/reports/inc12/`, `docs/rf/PLAN_v2.md` | Documento | Specs, planes y reportes de las Iteraciones 3 y 4 y plan vigente |
| CI-D75 | `docs/adr/ADR-032` a `ADR-035`, `ADR-002` y `ADR-013` (enmendados), `docs/INSTALACION.md`, `CHANGELOG.md` (`[1.1.0]`) | Documento | Decisiones, guía de instalación y notas de la versión |
| CI-C44 | `src/<bc>/publico.py`, `src/composicion/`, `src/actividad_evaluativa/entities/`, `src/analytics/`, `migrations/versions/a2b8d4f61c09_*` | Código de backend | Eventos tipados y versionados, fronteras entre contextos, lectura acotada de Analytics |
| CI-F14 | `frontend/src/` (`useConsulta`, tipos generados, aviso de sesión) | Código de frontend | Contrato con la API, carga de datos y sesión vencida |
| CI-T26 | `tests/unit/inc12/`, `tests/**/transversal/`, `tests/uat/transversal/` | Tests | Guardas de eventos y de fronteras, ubicación de tests, scripts de UAT |
| CI-T27 | `scripts/calidad.sh`, `scripts/trinquete_designreviewer.py`, `quality/designreviewer-limite.json`, `deploy/servidor/`, `.github/workflows/` | Tooling | Trinquete, actualización y respaldo del servidor, CI |
| CI-T28 | `quality/reports/designreviewer/BL-019-designreviewer.json`, `quality/reports/uat/inc12/bl019/` | Herramienta | Salida de cierre y evidencia del UAT |

---

## Métricas al cerrar

**Backend** (CI del PR #738, mismo código de `src/` que se publica):
- `pytest`: **3076 pasan**, 1 omitido, 0 fallos (`BL-018`: 2831)
- Cobertura: **97.18 %** (`BL-018`: 96.72 %)
- `ruff check src/`: 0 violaciones · `mypy src/`: 0 errores (366 archivos) · `pylint src/`: **9.59/10** (`BL-018`: 9.58)
- `lint-imports`: **12 contratos cumplidos, 0 rotos** (`BL-018`: 9); quedan las 18 importaciones que `ADR-026` acepta para Analytics
- `pip-audit`: sin vulnerabilidades conocidas

**Frontend:** `vitest run`: **921 pasan** (115 archivos; `BL-018`: 894) · Playwright: 13 de 13 · `tsc -b`: 0 errores · `oxlint`: 0 errores y 51 advertencias (las mismas 51 de `BL-018`) · `npm audit`: 0 vulnerabilidades.

**Diseño:** DesignReviewer: **0 CRITICAL**, 166 advertencias sobre 366 archivos, `should_block: false`. La baja desde 346 (`BL-018`) incluye el ajuste de dos umbrales (`IQ-02`): no es toda mejora del código. ArchitectAnalyst ya no forma parte del cierre (`IQ-03`).

**Migraciones de esquema:** una nueva (`a2b8d4f61c09`, versión de esquema de los eventos); 20 en total.

**Rendimiento (Mac):** 30 logins simultáneos en 1,31 s (`BL-018`: 1,51 s). Con 10.800 evaluaciones guardadas, los reportes de comisión, estudiante y actividad responden entre 0,04 y 0,28 s; los dos de toda la materia, 2,1 s.

---

## UAT de cierre

UAT de regresión (`quality/reports/uat/inc12/bl019/report.md`, diseño en `design.md`) sobre `develop` en `f7d6324`, con una instalación nueva y una copia migrada de datos anteriores:

- Los mismos datos servidos por `v1.0.1` y por la versión nueva: 1868 consultas, **0 diferencias**; 153 agregados reconstruidos sin errores.
- Capa 2 HTTP: scripts de las UAT anteriores y de esta, todos correctos.
- Navegador (escritorio y 375 px emulados): los circuitos de administración, docente y estudiante, sesión en vivo y reportes.
- Respaldo y ensayo de restauración con conteos iguales.
- Sin hallazgos 🔴 ni 🟡 del producto. Dos 🟢 de presentación que ya estaban en `1.0.1`.

La corrida local de la suite tuvo 2 fallas por la ubicación de los scripts nuevos de la propia UAT; corregida, la suite pasó entera en el CI.

**No verificado** (riesgo aceptado):
- **Uso en una clase real o ensayo completo** (criterio 4).
- **Servidor con dominio, certificado y firewall** (Issue #624): la primera instalación en el servidor de la Facultad es también su primer ensayo, incluida la actualización y el `rollback`.
- **Celular real.**
- **Vencimiento real del token** a las 8 horas (se simuló alterando el token).
- **Copia externa del respaldo contra otra máquina** y `deploy/gcp/`.
- **Job `release` del CD e imagen `ghcr.io/vvalotto/cognion:v1.1.0`:** se ejecutan recién con el tag.

---

## Actualización de la matriz de trazabilidad

Sin cambios de estado de ningún RF ni RNF. La cabecera de `docs/traceability/matrix.md` registra el cierre. Los escenarios de administrabilidad renegociados están en `ADR-035`.

---

## Pendiente que queda abierto

- **Criterio 4 de versión estable:** ensayo o clase real, y con él la decisión de levantar la congelación funcional.
- [#624](https://github.com/vvalotto/cognion/issues/624): instalación y ensayo en el servidor.
- Hallazgos de severidad Baja `VT-05`, `FE-05` y `FE-06`.
- `DM-04`: marcado como *No se hace*.
- Dependencias: salto a Vitest 5 (PRs #612 y #615).
- [#496](https://github.com/vvalotto/cognion/issues/496) y [#500](https://github.com/vvalotto/cognion/issues/500).
- **Incremento 11 — Mejoras funcionales** (#616 a #619), previsto como `v1.2.0`.
- Nube (Iteraciones 2 y 3 del Incremento 8): sin cambios.

---

## Retrospectiva

- **Lo que funcionó:** escribir las guardas con sus excepciones declaradas antes de cada iteración y vaciarlas con las historias; comparar lo que sirven dos versiones sobre los mismos datos como prueba de regresión; la revisión independiente antes del cierre, que encontró defectos que la suite no veía.
- **Lo que costó:** la suite completa tarda más de 20 minutos y cada error de ubicación o de formato se paga caro; en la UAT puse los scripts nuevos en una carpeta que la guarda prohíbe.
- **Qué ajustar:** el `ruff` de `scripts/calidad.sh` solo mira `src/`; los scripts de `tests/` pueden llegar con errores de lint sin aviso.
