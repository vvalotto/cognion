# ADR-041 — El cierre de una actividad se puede repetir y la nota final cuenta solo actividades terminadas

**Estado:** Propuesto (pendiente de aprobación de Víctor, 2026-12-10)
**Fecha:** 2026-12-10
**Origen:** revisión técnica de 2026-12 ([`docs/revision-tecnica-2026-12/`](../revision-tecnica-2026-12/)), hallazgos `ACT-DI-02`, `ACT-DI-10`, `ANA-DI-01`; spec [`US-RT-03`](../specs/correctiva-rt/US-RT-03.md). Enmienda a `ADR-038` (qué actividades entran). Se apoya en `ADR-002` y `ADR-040`.

---

## Contexto

- **Cierre a medias.** `CerrarActividad` agregaba el evento de cierre y después finalizaba una a una las evaluaciones sin terminar. Si una choca por concurrencia con el estudiante, el cierre devolvía 409 pero la actividad ya quedaba cerrada, con evaluaciones sin finalizar; repetirlo daba `ActividadYaCerrada` y no había forma de terminarlas. Una actividad cerrada a mano seguía aceptando respuestas, porque responder y reanudar solo miraban las fechas.
- **Nota que cuenta lo que no pudo rendirse.** Analytics tomaba las actividades de la comisión «sin mirar fechas»: una programada o abierta contaba como 0 (`ANA-DI-01`).

## Opciones consideradas

- **Compensar o deshacer el cierre si falla la cascada.** El evento de cierre ya está persistido y los eventos no se reescriben (`ADR-002`).
- **Cierre repetible (elegida).** El efecto del cierre es idempotente: repetirlo no agrega eventos ni avisos, pero termina lo que haya quedado.
- **Bloquear el cierre de la comisión con actividades sin terminar (elegida)** frente a excluirlas de la nota sin avisar: el docente decide antes de congelar la foto.

## Decisión

1. **Una actividad está *terminada* si fue cerrada a mano o pasó su `fecha_cierre`** (función `esta_terminada(actividad, ahora)`); está *abierta* solo dentro de su período y sin cierre manual (`esta_abierta`). Responder y reanudar usan `esta_abierta` (`FueraDePeriodo`).
2. **`CerrarActividad` es repetible:** el primer cierre agrega `ActividadEvaluativaCerrada` y avisa por correo; cada llamada finaliza las evaluaciones que queden y tolera un choque de concurrencia por evaluación. Repetirlo responde 200 sin eventos ni correo nuevos.
3. **El verificador de vencimientos (Regla 2)** finaliza también las evaluaciones de actividades cerradas a mano y no se corta por un choque (se reintenta en la corrida siguiente).
4. **La nota final y la vista previa cuentan solo actividades terminadas** y no eliminadas.
5. **No se cierra una comisión con actividades abiertas o programadas:** 422 `comision_con_trabajo_en_curso` con la cantidad de actividades (además de evaluaciones y sesiones).

## Consecuencias

- ✅ Cierra `ACT-DI-02`, `ACT-DI-10` y `ANA-DI-01`; ya no hay ceros por actividades que no se pudieron rendir.
- ⚠️ El cierre repetido ya no es un error: cambia el contrato de `POST /actividades/{id}/cerrar` (antes 422). La instantánea OpenAPI no cambia.
- ⚠️ Para cerrar una comisión el docente debe cerrar o eliminar sus actividades no terminadas.
- Sin migración de datos ni evento nuevo.
