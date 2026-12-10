# Reporte — US-RT-03: El cierre de una actividad no queda a medias y la nota final cuenta lo correcto

**Hallazgos:** revisión técnica 2026-12 (`ACT-DI-02`, `ACT-DI-10`, `ANA-DI-01`) · **Issue:** #768 · **Spec:** `docs/specs/correctiva-rt/US-RT-03.md` · **Decisión:** [`ADR-041`](../../adr/ADR-041-cierre-repetible-y-nota-con-actividades-terminadas.md) · **Fecha:** 2026-12-10

## Qué cambió

- **Una actividad cerrada a mano no recibe respuestas ni se reanuda:** responder y reanudar usan `esta_abierta(ahora)` (`FueraDePeriodo`).
- **El cierre se puede repetir:** el primer cierre agrega el evento y avisa por correo; cada llamada finaliza las evaluaciones que queden y tolera un choque de concurrencia por evaluación. Repetirlo responde 200 (antes 422) sin eventos ni correo nuevos.
- **El verificador de vencimientos** finaliza también las evaluaciones de actividades cerradas a mano y un choque no corta la pasada.
- **La nota final y la vista previa cuentan solo actividades terminadas** (cerradas o vencidas, no eliminadas).
- **No se cierra una comisión con actividades abiertas o programadas:** 422 con la cantidad (`actividades`), y el frontend lo muestra con lo que se puede hacer; la vista previa avisa que solo cuentan las terminadas.
- Sin migración ni cambio de OpenAPI.

## Desvíos respecto de la spec y el plan

1. `esta_terminada` es función de módulo (no método) para no subir LCOM/WMC/CBO de la entidad.
2. `_avisar_cierre` se separó para no subir el Feature Envy; el trinquete de DesignReviewer bajó de 165 a 164.
3. Cambió a propósito el contrato de repetir el cierre: se ajustaron el escenario BDD de `US-3.3.2` y su test de integración; el BDD de `US-MF-04a` cierra la actividad antes de cerrar la comisión; `Aula` ganó `sesion_id`.

## Tests

Unitarios 2086, integración (suite completa y tests nuevos), BDD 671 (12 escenarios nuevos), Vitest 1005. Cobertura combinada 97,47 % (3561 tests).

## Pendiente

- **No se verificó en navegador real** el aviso de cierre bloqueado ni el de la vista previa (solo Vitest): el arranque del backend contra la base descartable por la configuración del pane no se pudo hacer sin escribir credenciales en un archivo.
- Se valida al cerrar `BL-021`.
