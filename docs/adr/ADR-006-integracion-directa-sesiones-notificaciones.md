# ADR-006 — Integración directa entre BC Sesiones y BC Notificaciones (vs. evento en memoria)

**Estado:** Aceptado
**Fecha:** 2026-07-08

---

## Contexto

Cuando se abre o cierra una sesión de período abierto, el BC Notificaciones debe enviar un
email al alumno. Se necesita definir cómo el BC Sesiones desencadena esa acción sin violar los
límites de BC.

## Opciones Consideradas

- **Evento en memoria (observer / mediator)** — desacoplaría los BCs correctamente. Descartada
  por ahora: agrega un mecanismo de infraestructura adicional a mantener, que no se justifica
  para un único desarrollador con solo dos integraciones concretas (apertura y cierre de
  sesión).
- **Integración directa** — el Use Case de Sesiones llama directamente al Use Case de
  Notificaciones. Elegida, como deuda técnica consciente.

## Decisión

El Use Case de Sesiones llama directamente al Use Case de Notificaciones al completar la
operación que desencadena la notificación.

## Justificación

Para un sistema con un único desarrollador y dos integraciones concretas, el overhead de un
event bus en memoria no se justifica en esta etapa. Se acepta el acoplamiento resultante como
deuda técnica documentada, no como omisión.

## Impacto en Configuración

No aplica — decisión de integración entre Use Cases, sin artefacto de configuración asociado.

## Consecuencias

- ✅ Implementación simple y directa
- ✅ Sin infraestructura adicional de mensajería
- ⚠️ Acoplamiento entre BC Sesiones y BC Notificaciones — cambios en la interfaz de
  Notificaciones impactan en Sesiones
- ⚠️ Deuda técnica consciente: si Notificaciones crece (más canales, más eventos), conviene
  migrar a evento en memoria — revisar en el Incremento 4 (docs/rf/PLAN_v1.md)

---

## Enmienda 2026-12-14 (`US-RT-09`, hallazgos `NOT-DI-03` e `IDE-DI-11`)

**La integración directa se mantiene; el envío del correo sale del request.**

- **Revisión que este ADR pedía:** hoy hay tres avisos de actividad (apertura, cierre y eliminación) más el correo de recuperación de contraseña de Identidad. Sigue sin justificarse un bus de eventos con un solo proceso y un solo desarrollador: se conserva la llamada directa por la interfaz pública (`ADR-033`).
- **Qué cambió:** hasta ahora cada correo se mandaba dentro del request, uno por destinatario y con su propia conexión SMTP. Con una comisión de 60 alumnos el docente esperaba 60 envíos seguidos (12 s con un servidor que tarda 200 ms por correo), y la demora de la recuperación permitía deducir si una cuenta existe. Ahora `SmtpCanalEnvio(fuera_del_request=True)` entrega el mensaje a un **despachador** del proceso (`shared/frameworks/despachador_de_envios.py`) y vuelve al instante.
- **Qué queda dentro del request:** todo lo que usa la base (resolver destinatarios, buscar la cuenta, guardar el token), porque la sesión se cierra al responder. El envío SMTP no usa la sesión.
- **Cómo corre:** una tarea de `asyncio` por correo, con hasta 5 conexiones a la vez (`ENVIO_CONCURRENCIA`). Un fallo se registra con `warning` y no corta a los demás. Al apagar la aplicación se esperan hasta 10 segundos (`ENVIO_ESPERA_APAGADO_SEGUNDOS`) y lo que no termine se cancela y se registra.
- **Costo aceptado:** no hay cola persistente ni reintentos. Si el proceso se cae entre la respuesta y el envío, ese correo se pierde (el token de recuperación queda guardado y se puede volver a pedir; un aviso de actividad no se reenvía). Es coherente con `IM-05` (un solo proceso) y con que un fallo de envío nunca invalide la operación (`BL-009`).
- **Cuándo revisar de nuevo:** si la aplicación pasa a más de un proceso, o si perder un correo deja de ser aceptable: entonces corresponde una cola persistente (tabla de envíos pendientes) y no el despachador en memoria.
- **Medición:** el test de integración `test_el_aviso_de_una_actividad_no_espera_a_los_60_correos` usa un canal de 200 ms por correo y 60 estudiantes: el aviso vuelve en menos de 1 s en lugar de esperar 12 s. **No** se midió contra un servidor de correo real (no hay uno definido).
