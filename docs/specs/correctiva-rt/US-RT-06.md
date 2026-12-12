# US-RT-06: Avisos de actividad — destinatarios, fallas y redacción

**Estado**: `Aprobada` (Víctor, 2026-12-12)
**Iteración / Sprint**: Iteración correctiva 2 — Revisión técnica, historia 2 de 3
**Tipo**: `fix` (backend; sin pantallas nuevas)
**Bounded Context**: `Notificaciones` y, para la consulta de destinatarios, `Identidad`
**Agregados afectados**: ninguno (Notificaciones no persiste)
**Hallazgos**: `NOT-DI-01` (crítica), `NOT-DI-04`, `NOT-DI-06`, `NOT-DI-08` y `NOT-DI-10` de la [revisión técnica](../../revision-tecnica-2026-12/notificaciones/04-diseno.md)
**Pasos del plan**: `NOT-PR-05`, `NOT-PR-02`, `NOT-PR-03` ([plan](../../plans/correctiva-rt-2/plan.md))
**Issue**: [#771](https://github.com/vvalotto/cognion/issues/771)

---

## Fuente de verdad UX

No cambia ninguna pantalla. Cambia el texto de los correos que reciben los estudiantes; no hay prototipo asociado y el texto se fija en esta spec (sección C).

---

## Descripción (lenguaje de negocio)

Como **docente**,
quiero **que crear, cerrar o eliminar una actividad nunca falle por un problema al avisar a los estudiantes, y que los avisos lleguen solo a quien corresponde y se lean bien**,
para **no repetir una operación que ya se hizo y para que el estudiante entienda cuándo abre la actividad**.

---

## Especificación del comportamiento

### A. Las cuentas deshabilitadas no reciben avisos (`NOT-PR-05`)

- La consulta de destinatarios de una comisión (`listar_estudiantes_con_email`, que solo usa Notificaciones) excluye a los estudiantes con la cuenta `deshabilitada`. Siguen en su comisión: no cambia ninguna otra lista (Analytics, Banco y cierre de comisión usan `listar_estudiantes`, que no se toca).

### B. Un solo caso de uso, con todo protegido (`NOT-PR-02`)

- Los tres casos de uso (apertura, cierre, eliminación) se reemplazan por uno, `AvisarActividadUseCase`, que recibe un **aviso de actividad** (objeto de valor con el tipo —apertura, cierre o eliminación—, la actividad, la materia, el título, las comisiones y, para la apertura, las fechas).
- Una sola resolución de destinatarios: comisiones indicadas o, si no hay, las activas de la materia; materia sin comisiones → no se envía nada. Es la misma regla para los tres avisos (hoy la eliminación la resuelve distinto).
- **Todo** queda dentro de la protección: si falla la consulta de comisiones o de destinatarios, o un envío, se registra un `warning` y el aviso **no lanza**. Un fallo de envío a un destinatario no corta a los demás (sin cambios). Reproduce `NOT-DI-01`: hoy con un puerto que falla, el caso de uso propaga la excepción.
- La interfaz pública (`AvisosDeNotificaciones.avisar_apertura`, `avisar_cierre`, `avisar_eliminacion`) **no cambia de firma**: arma el aviso y lo entrega al caso de uso. El adaptador de Actividad Evaluativa no se toca.

### C. Redacción del correo (`NOT-PR-03`)

- Las fechas salen como `dd/mm/aaaa hh:mm` en hora de Argentina (`hora_argentina`, `ADR-037`), no en ISO/UTC.
- Apertura con la fecha de apertura **ya pasada o actual**: asunto «Nueva actividad disponible: {título}» y texto «Se abrió una nueva actividad de evaluación.» (sin cambios salvo las fechas).
- Apertura con la fecha de apertura **futura**: asunto «Nueva actividad programada: {título}» y texto «Se programó una nueva actividad de evaluación. Todavía no se puede rendir: abre el {apertura}.», con Materia, Título, Apertura y Cierre.
- Cierre y eliminación: sin cambios de texto.
- El correo sigue sin llevar el identificador de la actividad (solo va al log).

---

## Criterios de aceptación

```gherkin
Escenario: Una cuenta deshabilitada no recibe el aviso
  Dado una comisión con dos estudiantes, uno con la cuenta deshabilitada
  Cuando se avisa la apertura de una actividad de esa comisión
  Entonces el correo llega solo al estudiante habilitado

Escenario: Falla la consulta de destinatarios
  Dado una consulta de destinatarios que lanza un error
  Cuando se avisa el cierre de una actividad
  Entonces el aviso no lanza y deja un warning en el log

Escenario: Falla la consulta de comisiones de la materia
  Dado una consulta de comisiones que lanza un error
  Cuando se avisa la eliminación de una actividad
  Entonces el aviso no lanza y deja un warning en el log

Escenario: Un envío que falla no corta a los demás
  Dado dos destinatarios y un envío que falla para el primero
  Cuando se avisa la apertura
  Entonces el segundo recibe el correo

Escenario: Los tres avisos resuelven igual los destinatarios
  Dado una materia con una comisión y sin comisiones indicadas
  Cuando se avisa apertura, cierre y eliminación
  Entonces los tres llegan a los estudiantes de esa comisión

Escenario: Materia sin comisiones
  Dado una materia sin comisiones y sin comisiones indicadas
  Cuando se avisa cualquiera de los tres
  Entonces no se envía nada

Escenario: Fechas en hora de Argentina
  Dado una actividad que abre a las 17:00 UTC y cierra a las 20:00 UTC
  Cuando se avisa la apertura
  Entonces el correo dice apertura 14:00 y cierre 17:00 en el formato dd/mm/aaaa hh:mm

Escenario: Actividad que abre más adelante
  Dado una actividad cuya apertura es futura
  Cuando se avisa la apertura
  Entonces el asunto dice «programada» y el texto dice cuándo abre y que todavía no se puede rendir

Escenario: Actividad que ya abrió
  Dado una actividad cuya apertura ya pasó
  Cuando se avisa la apertura
  Entonces el asunto dice «disponible» y el texto dice «Se abrió»
```

---

## Fuera de alcance

- Sacar el envío del request o enviar en segundo plano (`NOT-PR-04`, decisión pendiente del servidor de correo real).
- Avisar al abrir una actividad programada (hoy se avisa al crear): se corrige solo el texto.
- Reintentos de un correo que no sale; cambiar el puerto de canal (`NOT-DI-07`); sacar el correo del log (`NOT-DI-09`).

## Riesgos y cuidados

- Hay tests que fijan el formato ISO de las fechas y los nombres de los tres casos de uso; se actualizan.
- `listar_estudiantes_con_email` solo la usa `destinatarios_de` de Identidad (verificado), así que filtrar ahí no afecta otras listas.
- Sin migración ni cambio de API (`openapi.json` igual).
