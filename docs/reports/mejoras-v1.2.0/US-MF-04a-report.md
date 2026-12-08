# Reporte — US-MF-04a: El docente cierra y reabre una comisión

**Requerimiento:** sin `RF` (pedido del 2026-11-11) · **Issue:** #619 (la historia se partió en `04a`, `04b` y `04c`) · **ADR:** revisa [`ADR-034`](../../adr/ADR-034-estructura-academica-en-identidad.md)
**Spec:** [`US-MF-04a`](../../specs/mejoras-v1.2.0/US-MF-04a.md) · **Fecha:** 2026-12-06
**Estado:** implementada; falta el PR a `develop`.

## Qué se hizo

- **Pantalla:** en el detalle de la comisión del docente, tarjeta de estado con «Cerrar comisión» / «Reabrir comisión»
  y confirmación (`ConfirmarModal`), etiqueta «Cerrada» con quién y cuándo, y aviso con las cantidades cuando hay
  trabajo en curso. El link de invitación y «Nueva sesión en vivo» quedan deshabilitados. En la lista de comisiones de la
  materia figura «Cerrada». El estudiante de una comisión cerrada ve un aviso, no puede iniciar ni unirse y conserva la
  revisión y el PDF.
- **API:** `POST /comisiones/{id}/cerrar` y `/reabrir`, solo docente asignado (administrador 403). 404 si no existe,
  409 si ya estaba en ese estado, 422 si está deshabilitada o hay trabajo en curso (con `evaluaciones` y `sesiones`).
  La lectura de la comisión suma `cerrada`, `cerrada_en/por`, `reabierta_en/por` y los nombres.
- **Bloqueos (422 `comision_cerrada`):** crear actividad que indique la comisión, iniciar evaluación, crear / iniciar /
  unirse a sesión en vivo, link grupal, invitación individual y autoregistro. Notificaciones no avisa a comisiones cerradas.
- **Dominio:** `Comision.cerrar/reabrir/exigir_abierta`; casos de uso `CerrarComision` y `ReabrirComision`. Identidad
  consulta el trabajo en curso por un puerto declarado como consumidor (`EvaluacionConsultaPort.trabajo_en_curso`,
  `ADR-033`); Actividad Evaluativa lo cuenta sobre su event store. Sin `ignore_imports` nuevos.
- **Migración:** `b3c5e7a91d24`, cinco columnas nulas en `comision`; aplica y revierte bien. Las comisiones existentes
  quedan abiertas.

## Criterios de aceptación

- [x] Cerrar, reabrir, cerrar dos veces (409), docente no asignado y administrador (403), deshabilitada (422).
- [x] No se cierra con evaluación suspendida o sesión en espera (422 con cantidades).
- [x] Bloqueos de actividad, evaluación, sesión en vivo, link, invitación individual y autoregistro.
- [x] Actividad de toda la materia: se crea; el estudiante de la comisión cerrada no la inicia, el de la abierta sí.
- [x] El estudiante conserva revisión y constancia; sin avisos a la comisión cerrada.

## Verificación

- 3338 tests de backend (3 omitidos), cobertura 97,49 %; 976 de Vitest; `tsc -b`, `oxlint`, ruff, mypy y 12 contratos de
  `import-linter` en verde; DesignReviewer en 165 (tope 165). Escenarios BDD backend en `tests/step_defs/identidad/`.
- Evidencia: `quality/reports/mejoras-v1.2.0/US-MF-04a-quality.json`.
- **No verificado:** recorrido en navegador real de las tres pantallas y UAT; no se corrió pylint ni CodeGuard.

## Hallazgos durante la implementación

- `ComisionQueryRepository` armaba `Comision` sin los campos de cierre: el listado no mostraba «Cerrada» y los avisos
  seguían llegando. Lo encontraron los tests de integración y BDD; corregido.
- `CerrarComision` marcaba la comisión antes de mirar el trabajo en curso; ahora valida, consulta y recién cierra.

## Riesgos aceptados y límites

- **Carrera cerrar / iniciar:** una evaluación iniciada justo mientras se cierra queda en curso y puede terminar. El
  chequeo de comisión cerrada va después de «retomar la existente», así que retomar nunca se bloquea.
- **Link grupal anterior al cierre:** sigue sirviendo para registrarse hasta que vence (24 h como máximo); no se revoca
  al cerrar.
- Sin motivo del cierre ni avisos a los estudiantes, por decisión.

## Pendiente

`US-MF-04b` (motor de cálculo y reporte PDF, `ADR-038`) y `US-MF-04c` (parámetros configurables). Crear sus Issues y
renombrar #619 a `04a`.
