# Notificaciones — Revisión de arquitectura y diseño detallado

> Commit `78b9179`, 2026-12-08. Leídos los 16 módulos completos, sus consumidores, el envío en
> `shared/frameworks/smtp.py` y `ADR-006`, `023` y `033`. La revisión de noviembre no había mirado
> este contexto en detalle (`13-plan-priorizado.md`).

## Conclusión

**La estructura es buena; el comportamiento ante fallas no cumple lo que el diseño promete.** Las
capas, los puertos y la dirección de dependencias están bien resueltos. Hay **2 hallazgos
críticos** sobre la promesa «un aviso que falla no afecta la operación», ambos reproducidos.

## Decisiones, una por una

| Tema | Evaluación |
|---|---|
| Límites del contexto | Claros: recibe una orden y envía. No tiene agregado ni tablas, y no le hacen falta |
| Capas | Respetadas. No hay `interface_adapters` porque no expone HTTP |
| Puertos | `ComisionConsultaPort` es angosto y pide justo lo necesario. `CanalEnvioPort` habla en términos de email (`NOT-DI-07`) |
| Dependencia con Identidad | Bien resuelta: Notificaciones declara la conexión y `src/composicion/` la registra (`ADR-033`) |
| Interfaz pública | `publico.py` es el único punto de entrada y lo usan los dos consumidores |
| Persistencia y transacciones | No persiste. El envío ocurre **después** de guardar el evento y **dentro** del request |
| Pruebas | Cubren destinatarios, materia sin comisiones y fallo de un envío. No cubren fallo al resolver destinatarios ni un servidor que no responde |

## Hallazgos

### NOT-DI-01 · Crítica — Una falla al resolver destinatarios se propaga

El contrato dice «nunca lanza» (`publico.py:5`, `use_cases/notificar_apertura.py:18`, modelo de
dominio §5). En el código, el `try` cubre solo el envío. La consulta de comisiones y destinatarios
queda afuera (`notificar_apertura.py:47-55`, `notificar_cierre.py:44-52`,
`notificar_eliminacion.py:37-42`).

- **Reproducido:** con un puerto que falla, `NotificarCierreUseCase.execute` propaga la excepción.
- **Efecto:** la actividad ya quedó creada, cerrada o eliminada (el event store confirma solo),
  pero el docente recibe un error y puede repetir la operación.
- **Probabilidad:** baja, porque es una consulta a la misma base que se acaba de usar.

### NOT-DI-02 · Crítica — El envío no tiene tiempo límite

`shared/frameworks/smtp.py:69` abre `smtplib.SMTP(host, port)` sin `timeout`, y no hay uno global
en la aplicación.

- **Reproducido:** contra un servidor que acepta la conexión y no responde, el envío seguía
  colgado a los 20 segundos y solo terminó cuando el servidor cortó.
- **Efecto:** el `try/except` no sirve si no hay excepción. Crear, cerrar o eliminar una actividad,
  la recuperación de contraseña y las invitaciones de Identidad quedan esperando.
- El archivo es de `shared`; el arreglo se anota acá y se confirma en la iteración Transversal.

### NOT-DI-03 · Mayor — Los envíos son secuenciales y dentro del request

Un bucle manda un correo por destinatario, cada uno con su propia conexión SMTP, y el docente
espera a que termine. Con 30 a 60 alumnos por comisión la demora crece en forma lineal. **No está
medida** contra un servidor real, que sigue sin definirse.

`ADR-006` aceptó la llamada directa como deuda consciente, para dos eventos, y pidió revisarla en
el Incremento 4 si aparecían más. Hoy son tres, más el correo de recuperación de Identidad, y no
hay registro de esa revisión.

### NOT-DI-04 · Mayor — Tres casos de uso casi iguales

Los tres resuelven destinatarios y recorren el envío con el mismo `try/except`; cambian asunto y
cuerpo. Ya divergieron: `notificar_eliminacion.py:37` resuelve las comisiones de otra forma que los
otros dos. Cualquier arreglo de `NOT-DI-01` o `NOT-DI-03` hoy hay que hacerlo tres veces.

### NOT-DI-05 · Menor — Dos formas de armar las dependencias, una sin uso

`frameworks/dependencies.py` se declara como composition root, pero nadie lo llama: `publico.py:27`
y `:83` construyen `SmtpCanalEnvio` por su cuenta. Su docstring habla de historias ya terminadas.

### NOT-DI-06 · Mayor — Las fechas del correo salen en formato técnico y en UTC

El aviso de apertura escribe `fecha.isoformat()` (`notificar_apertura.py:62-63`) y las fechas se
guardan en UTC: el alumno lee algo como `2026-12-10T17:00:00+00:00` para las 14:00. Ya existe
`shared/entities/hora_argentina.py`, que usan la constancia y el reporte de cierre. El test actual
exige el formato ISO, así que habrá que cambiarlo.

### NOT-DI-07 · Menor — El puerto de canal está atado al email

RF-14 pide poder sumar otros canales, y la firma es `destinatario_email, asunto, cuerpo,
materia_id`. Otro medio obligaría a cambiar el puerto y `DestinatarioNotificacion`. No conviene
cambiarlo mientras no exista un segundo canal.

### NOT-DI-08 · Mayor — El aviso dice «se abrió» aunque la actividad abra más adelante

El correo sale al **crear** la actividad, con el texto «Se abrió una nueva actividad»
(`notificar_apertura.py:59`). Nada impide crearla con una fecha de apertura futura
(`actividad_evaluativa_periodo_abierto.py:77` solo exige apertura anterior al cierre). El alumno
entra y no la puede rendir.

### NOT-DI-09 · Menor — El log guarda el correo del alumno

El `warning` de envío fallido incluye `estudiante_id` y email. Con el identificador alcanza para
saber a quién no le llegó. El modelo de dominio §5 lo pide así, de modo que cambiarlo es una
decisión.

### NOT-DI-10 · Mayor — Las cuentas deshabilitadas siguen recibiendo avisos

Dar de baja a un estudiante con evaluaciones lo marca `deshabilitada` y conserva su comisión
(`identidad/use_cases/eliminar_cuenta.py:61-63`). La consulta de destinatarios filtra solo por
comisión (`identidad/frameworks/repositories/comision_query_repository.py`,
`listar_estudiantes_con_email`). **Visto en el código, no reproducido.** El arreglo es en
Identidad; se confirma en la iteración 2.

## Decisiones que conviene registrar o revisar

1. Revisar `ADR-006`: seguir con llamada directa o enviar fuera del request.
2. Qué se hace cuando un correo no sale: hoy queda solo en el log, sin reintento
   (`14-componentes-notificaciones.md`, «Sin verificar»).
3. Cuándo se avisa una actividad programada: al crearla o al abrir.
