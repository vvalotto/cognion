# Reporte — US-MF-04c: El docente configura los parámetros del cálculo del resultado final

**Requerimiento:** sin `RF` (pedido del 2026-11-11) · **Issue:** #750 · **ADR:** [`ADR-038`](../../adr/ADR-038-resultado-final-de-comision-y-politica-de-calculo.md) (enmendado)
**Spec:** [`US-MF-04c`](../../specs/mejoras-v1.2.0/US-MF-04c.md) · **Fecha:** 2026-12-07
**Estado:** implementada; falta mergear el PR a `develop`.

## Qué se hizo

- **Parámetros por comisión:** tabla `parametros_de_calculo` (migración `d7e9a1c3b246`); sin fila rigen los de la
  política. El peso admite hasta dos decimales.
- **API:** `GET` y `PUT /analytics/comisiones/{id}/parametros-de-calculo` y
  `POST .../resultado-final/vista-previa`, solo docente asignado (403; 404; 409 si está cerrada, salvo la consulta;
  422 por peso inválido o, en la vista previa, sin estudiantes).
- **Cierre:** la foto toma los parámetros guardados en lugar de valores fijos.
- **Pantalla:** tarjeta «Cálculo del resultado final» en la comisión abierta, con vista previa; la tabla se comparte
  con el resultado final. La comisión cerrada dice además qué se hizo con la no realizada.
- **PDF:** el párrafo «Cómo se calculó» ya no afirma que la no realizada suma 0 cuando no se promedia.

## Criterios de aceptación

Los 13 escenarios de backend pasan en `tests/step_defs/analytics/`; los 4 de pantalla los cubre Vitest.

## Verificación

- Backend: 2334 pasan y 4 se omiten (unitarios completos; integración y BDD de Analytics y `inc4`; integración de
  `inc12`). Cobertura de `src/analytics`: 98,56 %.
- Frontend: 998 pasan; `tsc -b` y `oxlint`.
- `ruff`, `mypy`, 12 contratos de `import-linter`, DesignReviewer en 165 (tope 165) sin bloqueantes.
- Evidencia: `quality/reports/mejoras-v1.2.0/US-MF-04c-quality.json` (ahí, qué no se midió).
- **No verificado:** recorrido en navegador real y UAT; la suite completa y la cobertura global las corre el CI.

## Hallazgos durante la implementación

- DesignReviewer superó el tope por 4 advertencias: la vista previa pasó al controller de resultados (es una consulta
  de resultados) y el estado de la comisión se verifica con una función aparte.
- El texto del PDF heredado de `US-MF-04b` era incorrecto para el criterio «no se promedia».

## Riesgos y límites

- Con «no se promedia», quien no rindió ninguna evaluación puede quedar con un final alto solo por las sesiones en
  vivo (decisión de Víctor).
- La vista previa cuenta como no realizadas las evaluaciones en curso y las actividades todavía sin rendir.
- Guardar mientras otro docente cierra puede quedar de un lado u otro del cierre.

## Pendiente

El cierre `BL-020` / `v1.2.0`: UAT, matriz a Validado, `README.md`, `docs/INSTALACION.md` y `CLAUDE.md`.
