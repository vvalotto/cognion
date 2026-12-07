# Reporte — US-MF-04b: Resultado final por estudiante de una comisión cerrada y reporte en PDF

**Requerimiento:** sin `RF` (pedido del 2026-11-11) · **Issue:** #749 · **ADR:** [`ADR-038`](../../adr/ADR-038-resultado-final-de-comision-y-politica-de-calculo.md)
**Spec:** [`US-MF-04b`](../../specs/mejoras-v1.2.0/US-MF-04b.md) · **Fecha:** 2026-12-07
**Estado:** implementada; falta mergear el PR a `develop`.

## Qué se hizo

- **Cálculo:** motor puro en `src/analytics/entities/calculo/` (componentes de evaluaciones y en vivo, política
  `ponderada-v1` en un registro, parámetros como datos). Un decimal, redondeado una sola vez.
- **Foto:** tabla `resultado_de_cierre`, una por `(comision_id, cerrada_en)`, tomada al primer pedido tras el cierre;
  con pedidos simultáneos queda una sola. Migración `c4d6f8b2a135`.
- **API:** `GET /analytics/comisiones/{id}/resultado-final` y `.../resultado-final/reporte.pdf`, solo docente asignado
  (403; 404 si no existe, 409 si está abierta, 422 sin estudiantes).
- **PDF:** adaptador `fpdf2`; la pieza común con la constancia pasó a `shared/frameworks/pdf/` y la hora de Argentina a
  `shared/entities/`.
- **Pantalla:** tarjeta «Resultado final» en el detalle de la comisión cerrada, con tabla, descarga y reintento.

## Criterios de aceptación

Los 17 escenarios de backend pasan en `tests/step_defs/analytics/`; los 3 de pantalla los cubre Vitest.

## Verificación

- 2021 tests unitarios (3 omitidos), 1390 de integración y BDD, 987 de Vitest; ruff, mypy, 12 contratos de
  `import-linter`, DesignReviewer en 165 (tope 165) sin bloqueantes, `tsc -b` y `oxlint`.
- Rendimiento (`ADR-038`), con 10.800 evaluaciones y comisión de 60: 1,76 s la primera vez y 0,67 s desde la foto.
  Se mide a pedido: `MEDIR_RENDIMIENTO=1`, `--no-cov`.
- Evidencia: `quality/reports/mejoras-v1.2.0/US-MF-04b-quality.json` (ahí, qué no se midió).
- **No verificado:** recorrido en navegador real y UAT; la cobertura global la mide el CI.

## Hallazgos durante la implementación

- DesignReviewer bloqueó con 2 críticas (CBO y WMC): se separaron la toma de la foto, la lectura de período abierto y
  el puerto de actividades de la comisión.
- La lectura nueva exige `preguntas_asignadas` en `EvaluacionIniciada`. El dominio siempre lo escribió; varias semillas
  de tests no, y se completaron.
- El doble de comisión de `scripts/medir_reportes_analytics.py` no implementaba el método nuevo y rompía la guarda de
  `ADR-032`.

## Riesgos y límites

- El componente en vivo es relativo al grupo: un cambio de padrón antes del cierre mueve las notas de los demás.
- La primera generación tiene poco margen respecto del límite (1,76 s de 2 s), medida en la Mac de desarrollo.
- Los estudiantes se ordenan por el nombre tal como está cargado (no hay apellido separado).

## Pendiente

`US-MF-04c` (#750, parámetros por comisión) y el cierre `BL-020` / `v1.2.0`.
