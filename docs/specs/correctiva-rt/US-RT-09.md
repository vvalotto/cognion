# US-RT-09: Recuperación de contraseña y envío de correo fuera del request

**Estado**: `Aprobada` (Víctor, 2026-12-14, spec y 8 escenarios BDD)
**Iteración / Sprint**: Iteración adaptativa (`v1.2.4`) — revisión técnica, historia 1
**Tipo**: `fix` + `refactor` (backend; sin cambios de pantalla)
**Bounded Context**: Identidad, Notificaciones y `shared` (envío); Actividad Evaluativa solo como quien pide los avisos
**Hallazgos**: `IDE-DI-11` (`IDE-PR-08`), `NOT-DI-03` (`NOT-PR-04`) de la [revisión técnica](../../revision-tecnica-2026-12/)
**Issue**: [#774](https://github.com/vvalotto/cognion/issues/774)
**Decisiones aprobadas (Víctor, 2026-12-14)**: el envío sale del request y sigue en una tarea del **mismo proceso** (sin cola ni infraestructura nueva, compatible con `IM-05`); los pedidos de recuperación se limitan **por cuenta y por origen, en memoria**.

---

## Fuente de verdad UX

No toca `frontend/`. La pantalla de recuperación ya responde el mismo mensaje genérico y no cambia; el docente que crea o cierra una actividad deja de esperar los envíos, sin cambio visible más que la rapidez.

---

## Descripción (lenguaje de negocio)

Como **administrador del sistema**,
quiero **que nadie pueda llenar la casilla de otra persona pidiendo recuperaciones de contraseña, y que ningún correo haga esperar a quien creó o cerró una actividad**,
para **poder publicar fuera de la red local sin que el correo sea un punto débil ni una demora**.

---

## Especificación del comportamiento

Estado verificado contra `develop` (`bbc76ad0`).

### A. Límite de pedidos de recuperación (`IDE-PR-08`)

Hoy `POST /identidad/recuperar-password/solicitar` no tiene tope: cada pedido sobre una cuenta existente invalida los tokens anteriores, crea uno nuevo y manda un correo. Se puede mandar un correo por segundo a la casilla de otra persona.

- **Por cuenta:** como máximo **3 pedidos por correo en 15 minutos**. Se cuenta el correo ingresado (normalizado a minúsculas), exista o no la cuenta.
- **Por origen:** como máximo **10 pedidos por dirección de origen en 15 minutos**, con cualquier correo. El origen es la dirección del cliente que ve la aplicación; detrás de Caddy sale de `X-Forwarded-For`, que `uvicorn --proxy-headers` solo acepta de los proxies declarados (`FORWARDED_ALLOW_IPS`).
- **Un pedido de más** responde **el mismo `202` y el mismo mensaje genérico** (`INV-ID-17`: no revela nada), **no crea token ni manda correo** y deja un aviso en el log con el origen (sin el correo).
- La ventana es **deslizante** y se cuenta en memoria del proceso (la aplicación es un solo proceso, `IM-05`): se pierde al reiniciar. Los topes y la ventana son configurables (`RECUPERACION_MAX_POR_CORREO`, `RECUPERACION_MAX_POR_ORIGEN`, `RECUPERACION_VENTANA_MINUTOS`) con esos valores por omisión. Las entradas vencidas se descartan al consultar, así que la memoria no crece sin tope.
- Confirmar la recuperación (`/confirmar`) no cambia.

### B. El envío sale del request (`NOT-PR-04`, `IDE-PR-08`)

Hoy el correo de recuperación y los tres avisos de actividad (apertura, cierre y eliminación) se mandan **dentro del request**, uno por destinatario y cada uno con su conexión SMTP. Con 60 alumnos el docente espera 60 envíos seguidos, y la demora de la recuperación delata si la cuenta existe (`IDE-DI-11`). **Visto en el código, no medido contra un servidor real.**

- Un **despachador de envíos** en `shared` (al que entrega el mensaje `SmtpCanalEnvio(fuera_del_request=True)`) recibe una tarea ya armada (a quién, asunto y cuerpo), la deja en el proceso y **devuelve el control al instante**. Los avisos de actividad y la recuperación lo usan; el resto de Notificaciones e Identidad no cambia.
- **Qué queda dentro del request:** todo lo que necesita la base (resolver destinatarios, buscar la cuenta, guardar el token), porque la sesión del request se cierra al responder. Solo la parte SMTP pasa al segundo plano.
- **Los destinatarios de un aviso se envían de a pocos a la vez** (hasta 5 conexiones simultáneas) y un fallo en uno se registra y no corta a los demás, como hoy.
- **Ninguna falla del envío vuelve al request ni se pierde en silencio:** se registra con `warning` y el detalle. No hay reintentos: un correo que no salió no sale (igual que hoy). El token de recuperación queda guardado y se puede volver a pedir.
- **Al apagar la aplicación** (`lifespan`) se espera a los envíos pendientes hasta 10 segundos; lo que no termine se cancela y se registra.
- **En los tests** el despachador corre el envío en el momento (modo `inmediato`, configurado en `tests/conftest.py`) para que sigan siendo deterministas; los tests propios del despachador usan el modo real.
- Con `EMAIL_MODO=consola` el comportamiento es el de siempre (escribe en el log), ahora también fuera del request.
- Se **enmienda `ADR-006`**: la integración directa entre contextos se mantiene (no se agrega un bus de eventos) y se deja asentado que el envío sale del request, con la medición como evidencia. La revisión que `ADR-006` pedía para el Incremento 4 queda hecha.

### C. Medición (`NOT-PR-04`)

La decisión del Issue era «medir con 60 destinatarios». Se mide con un canal de prueba que tarda 200 ms por correo:

- **Antes:** crear una actividad con 60 destinatarios espera `60 × 200 ms` ≈ 12 s dentro del request.
- **Después:** el request responde sin esperar a ningún envío y los 60 correos salen en segundo plano.

Queda como test de integración que falla si el request vuelve a esperar al canal y como cifras en el reporte. **No** se mide contra un servidor de correo real (no hay uno definido): eso sigue en «No verificado».

---

## Criterios de aceptación

```gherkin
Escenario: El cuarto pedido de recuperación de un correo en 15 minutos no manda nada
  Dado una cuenta que ya pidió 3 recuperaciones en los últimos 15 minutos
  Cuando pide una cuarta
  Entonces responde 202 con el mensaje de siempre y no se crea token ni se manda correo

Escenario: Un origen no puede recorrer correos
  Dado un origen que ya hizo 10 pedidos de recuperación en 15 minutos con correos distintos
  Cuando hace otro con un correo nuevo
  Entonces responde 202 con el mensaje de siempre y no se manda correo

Escenario: Pasada la ventana se puede volver a pedir
  Dado una cuenta que llegó al tope de pedidos
  Cuando pasan 15 minutos y pide otra recuperación
  Entonces se manda el correo

Escenario: El límite no revela si la cuenta existe
  Dado un correo sin cuenta y otro con cuenta, ambos al tope de pedidos
  Cuando se piden dos recuperaciones más
  Entonces las dos respuestas son idénticas

Escenario: La recuperación responde sin esperar al correo
  Dado un servidor de correo que tarda en responder
  Cuando se pide la recuperación de una cuenta existente
  Entonces el pedido responde 202 sin esperar al envío y el correo sale después

Escenario: Crear una actividad no espera a los 60 avisos
  Dado una comisión de 60 estudiantes y un canal de correo lento
  Cuando el docente crea la actividad
  Entonces responde 201 sin esperar a ningún envío y los 60 avisos salen después

Escenario: Un correo que falla no corta a los demás ni al request
  Dado un aviso a varios estudiantes y un envío que falla
  Cuando se despachan los envíos
  Entonces los demás llegan, el fallo queda en el log y el request ya había respondido

Escenario: Al apagar la aplicación se esperan los envíos pendientes
  Dado envíos pendientes en el despachador
  Cuando la aplicación se apaga
  Entonces se esperan hasta 10 segundos y los que no terminan se cancelan y se registran
```

---

## Fuera de alcance

- Una cola persistente o un proceso aparte (`NOT-PR-04` lo descarta mientras sea un solo proceso): un correo se puede perder si la aplicación se cae justo después de responder.
- Reintentos de envío y respuesta a rebotes.
- Limitar el resto de los endpoints públicos (ingreso, registro): el ingreso ya tiene bloqueo por intentos (`US-ADJ-59`).
- Las invitaciones individuales por correo (un solo destinatario por pedido) siguen dentro del request.
- `NOT-DI-04` (unificar los tres avisos) y `NOT-DI-07`, `NOT-DI-09`.

## Riesgos

- **Un correo puede no salir** si la aplicación se detiene entre la respuesta y el envío (se espera hasta 10 s al apagarla, pero no si se cae). Es el costo de no tener cola; queda declarado en el `CHANGELOG`, `ADR-006` y el reporte.
- **El límite en memoria no cuenta entre reinicios** y no se comparte entre procesos: hoy hay uno solo, y una guarda de `IM-05` lo vigila.
- **El origen depende de los proxies declarados.** Si `FORWARDED_ALLOW_IPS` no incluye a Caddy, todos los pedidos aparecen con la IP del proxy y el tope por origen limitaría a todos juntos. El `docker-compose.yml` del servidor ya lo fija a la red interna; se agrega a la guía de instalación una línea que lo explica.
- Los tests que esperan un correo apenas termina el request siguen verdes porque el modo `inmediato` es el de los tests.
