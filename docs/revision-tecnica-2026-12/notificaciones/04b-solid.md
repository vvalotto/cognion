# Notificaciones — Principios SOLID

> Commit `78b9179`, 2026-12-08. Un incumplimiento es **Mayor** solo si tiene un costo concreto.

## Conclusión

| Principio | Resultado |
|---|---|
| **S** — Responsabilidad única | No se cumple en los casos de uso |
| **O** — Abierto/cerrado | No se cumple para un aviso nuevo ni para un canal nuevo |
| **L** — Sustitución | Se cumple; el texto de un contrato quedó atrasado |
| **I** — Segregación de interfaces | Se cumple dentro del contexto |
| **D** — Inversión de dependencias | Se cumple en las capas internas; un detalle en el armado |

El problema de fondo es el mismo que `NOT-DI-04`: **falta separar qué se avisa de cómo se envía a
los destinatarios**. Resolverlo cubre S y buena parte de O.

## S — Responsabilidad única

| Clase | Motivos de cambio | Veredicto |
|---|---|---|
| `NotificarAperturaUseCase`, `NotificarCierreUseCase`, `NotificarEliminacionUseCase` | Tres cada una: a quién se avisa, qué dice el correo y qué pasa si falla | No cumple (`NOT-SO-01`) |
| `AvisosDeNotificaciones` | Arma y delega | Cumple |
| `EmailsDeNotificaciones`, `SmtpCanalEnvio` | Uno | Cumple |

**NOT-SO-01 · Mayor.** La regla de destinatarios y la política de fallas están copiadas en las tres
clases: cambiar cualquiera obliga a tocarlas todas.

## O — Abierto/cerrado

| Cambio probable | Archivos existentes que hay que modificar |
|---|---|
| Un aviso nuevo (por ejemplo, cambio de fecha) | `publico.py`, el puerto `NotificacionPort`, su adaptador y el doble `FakeNotificacionPort`, además del caso de uso de Actividad Evaluativa que lo dispara |
| Un canal además del correo | `CanalEnvioPort`, `DestinatarioNotificacion`, los tres casos de uso y `publico.py` |
| Cambiar cómo se escriben las fechas | Cada caso de uso que las escriba |

El primero ya ocurrió: el aviso de eliminación (`US-MF-02`, commit `e054f49`) sumó un caso de uso
copiado y modificó `publico.py`, `notificacion_port.py` y su adaptador.

**NOT-SO-02 · Mayor** (aviso nuevo). Con un objeto «aviso» y un único caso de uso, un tipo nuevo
sería una redacción nueva.

**NOT-SO-03 · Menor** (canal nuevo). Es `NOT-DI-07`: no hay un segundo canal que lo justifique.

## L — Sustitución

| Puerto | Implementaciones revisadas | Veredicto |
|---|---|---|
| `CanalEnvioPort` | `SmtpCanalEnvio` (modos `smtp` y `consola`) y los dobles de test | Cumple: no captura excepciones, como pide el contrato |
| `ComisionConsultaPort` | `ComisionesDesdeIdentidad` y los dobles de test | Cumple en retornos y en no repetir estudiantes |

**NOT-SO-04 · Menor.** El puerto promete las comisiones «activas»
(`comision_consulta_port.py:31`) y el adaptador devuelve las activas **y no cerradas**
(`composicion/adaptadores.py:69`, `US-MF-04a`). El comportamiento es el pedido; el contrato no lo
dice y los dobles no lo representan.

## I — Segregación de interfaces

| Interfaz | Quién la usa | Veredicto |
|---|---|---|
| `CanalEnvioPort` (1 método) | Los tres casos de uso y `EmailsDeNotificaciones` | Cumple |
| `ComisionConsultaPort` (2 métodos) | Los tres casos de uso usan los dos | Cumple |
| `publico.py` (2 clases) | Actividad Evaluativa usa `Avisos…`; Identidad, `Emails…` | Cumple: está bien separada |

Fuera de este contexto: `NotificacionPort`, de Actividad Evaluativa, tiene tres métodos y cada caso
de uso usa uno. Se evalúa en la iteración 4.

## D — Inversión de dependencias

- Los casos de uso dependen solo de puertos. `import-linter` lo hace cumplir.
- La dependencia con Identidad está invertida y se registra desde `src/composicion/`.
- Los adaptadores de Actividad Evaluativa e Identidad dependen de las clases concretas de
  `publico.py`. Es lo decidido en `ADR-033`.

**NOT-SO-05 · Menor.** `publico.py:27` y `:83` crean `SmtpCanalEnvio` directamente, y
`frameworks/dependencies.py`, que debería hacerlo, no se usa. Es `NOT-DI-05`.

## Hallazgo lateral

Al comparar las implementaciones apareció algo que no es de SOLID y quedó anotado como
[`NOT-DI-10`](04-diseno.md): las cuentas deshabilitadas siguen recibiendo avisos.
