@US-RT-09
Feature: Recuperación de contraseña y envío de correo fuera del request (US-RT-09)
  Como administrador del sistema
  Quiero que nadie pueda llenar la casilla de otra persona y que ningún correo haga esperar a quien creó una actividad
  Para publicar fuera de la red local sin que el correo sea un punto débil ni una demora

  @backend @happy-path
  Scenario: El cuarto pedido de recuperación de un correo en 15 minutos no manda nada
    Given una cuenta que ya pidió 3 recuperaciones en los últimos 15 minutos
    When pide una cuarta
    Then responde 202 con el mensaje de siempre y no se crea token ni se manda correo

  @backend
  Scenario: Un origen no puede recorrer correos
    Given un origen que ya hizo 10 pedidos de recuperación en 15 minutos con correos distintos
    When hace otro con un correo nuevo
    Then responde 202 con el mensaje de siempre y no se manda correo

  @backend
  Scenario: Pasada la ventana se puede volver a pedir
    Given una cuenta que llegó al tope de pedidos
    When pasan 15 minutos y pide otra recuperación
    Then se manda el correo

  @backend
  Scenario: El límite no revela si la cuenta existe
    Given un correo sin cuenta y otro con cuenta, ambos al tope de pedidos
    When se piden dos recuperaciones más
    Then las dos respuestas son idénticas

  @backend
  Scenario: La recuperación responde sin esperar al correo
    Given un servidor de correo que tarda en responder
    When se pide la recuperación de una cuenta existente
    Then el pedido responde 202 sin esperar al envío y el correo sale después

  @backend
  Scenario: Crear una actividad no espera a los 60 avisos
    Given una comisión de 60 estudiantes y un canal de correo lento
    When el docente crea la actividad
    Then responde 201 sin esperar a ningún envío y los 60 avisos salen después

  @backend
  Scenario: Un correo que falla no corta a los demás ni al request
    Given un aviso a varios estudiantes y un envío que falla
    When se despachan los envíos
    Then los demás llegan, el fallo queda en el log y el request ya había respondido

  @backend
  Scenario: Al apagar la aplicación se esperan los envíos pendientes
    Given envíos pendientes en el despachador
    When la aplicación se apaga
    Then se esperan hasta 10 segundos y los que no terminan se cancelan y se registran
