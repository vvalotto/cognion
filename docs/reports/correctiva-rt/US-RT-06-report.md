# Reporte — US-RT-06: Avisos de actividad — destinatarios, fallas y redacción

**Hallazgos:** revisión técnica 2026-12 (`NOT-DI-01`, `NOT-DI-04`, `NOT-DI-06`, `NOT-DI-08`, `NOT-DI-10`) · **Issue:** #771 · **Spec:** `docs/specs/correctiva-rt/US-RT-06.md` · **Plan:** `docs/plans/correctiva-rt/US-RT-06-plan.md`

## Qué cambió

- **Cuentas deshabilitadas:** `listar_estudiantes_con_email` excluye a los estudiantes con `deshabilitada`; `listar_estudiantes` no se toca.
- **Un solo caso de uso:** `AvisarActividadUseCase` reemplaza a `NotificarApertura/Cierre/EliminacionUseCase`. El aviso es un objeto (`AvisoDeActividad`); los destinatarios se resuelven igual para los tres; la consulta de comisiones y destinatarios queda dentro de la protección, además del envío. `publico.AvisosDeNotificaciones` conserva sus firmas.
- **Redacción:** `redactar` (función pura) pone las fechas en `dd/mm/aaaa hh:mm` de Argentina y distingue «programada» (apertura futura) de «disponible».

## Desvíos respecto de la spec y el plan

1. Para no subir `FeatureEnvyAnalyzer` (tope 17) el envío a un destinatario quedó en un objeto interno `_Envio.enviar_a`, y `AvisoDeActividad.descripcion` y `DestinatarioNotificacion.descripcion` arman los textos del log. El texto del log no cambia en lo que informa (tipo, actividad, estudiante y correo).
2. El total de DesignReviewer bajó de 164 a 161 y se bajó el trinquete.
3. Se borraron los tres tests de los casos de uso viejos y se reemplazaron por `test_avisar_actividad.py`; se actualizó `tests/ubicacion_legada.txt`.

## Tests

Reproducción: sin el filtro, 2 de 3 tests de integración de cuentas deshabilitadas fallan; `NOT-DI-01` se reprodujo contra los casos de uso anteriores (la consulta que falla se propagaba). Nuevos: 14 unitarios, 3 de integración y 9 escenarios BDD. Unitarios 2113, integración de inc4, inc5, identidad y notificaciones con BDD 184. Calidad en `quality/reports/correctiva-rt/US-RT-06-quality.json`.

## Pendiente

- No se mide la demora del envío con una comisión de 60 ni se saca del request (`NOT-PR-04`, decisión del servidor de correo real).
- Cambia el texto de los correos: sin pantalla, sin verificación en navegador; el envío real de correo sigue sin probarse.
- La suite completa de integración y BDD corre en el CI del PR. Se valida al cerrar `BL-022`.
