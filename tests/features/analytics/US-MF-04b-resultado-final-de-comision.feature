@US-MF-04b
Feature: El docente obtiene el resultado final de cada estudiante al cerrar la comisión (US-MF-04b)
  Como docente asignado a una comisión cerrada
  Quiero ver el resultado final de cada estudiante y descargar un reporte en PDF
  Para volcar la nota sin armarla a mano y conservar con qué criterio se calculó

  Background:
    Given una comisión cerrada con un docente asignado

  @backend @happy-path
  Scenario: Resultado final con ambos componentes
    Given tres estudiantes con evaluaciones finalizadas y una sesión en vivo
    When el docente pide el resultado final
    Then cada estudiante tiene evaluaciones, en vivo y final con una decimal
    And el final es el promedio simple de los dos componentes

  @backend @edge-case
  Scenario: Una evaluación no realizada cuenta 0
    Given un estudiante que hizo una de dos actividades de período abierto con todas correctas
    When el docente pide el resultado final
    Then su componente de evaluaciones es 5,0

  @backend @edge-case
  Scenario: Una pregunta sin respuesta cuenta como incorrecta
    Given un estudiante con una evaluación finalizada de cuatro preguntas, una correcta y una sin responder
    When el docente pide el resultado final
    Then su componente de evaluaciones es 2,5

  @backend @edge-case
  Scenario: En vivo relativo al máximo
    Given tres estudiantes con 300, 150 y 0 puntos acumulados en vivo
    When el docente pide el resultado final
    Then reciben 10,0, 5,0 y 0,0 en el componente en vivo

  @backend @edge-case
  Scenario: Los puntos de varias sesiones se acumulan
    Given un estudiante con 100 puntos en una sesión y 100 en otra, y otro con 200 en la primera y ninguno en la segunda
    When el docente pide el resultado final
    Then ambos reciben 10,0 en el componente en vivo

  @backend @edge-case
  Scenario: Nadie sumó puntos en vivo
    Given una sesión en vivo en la que ningún estudiante sumó puntos
    When el docente pide el resultado final
    Then todos reciben 0,0 en el componente en vivo

  @backend @edge-case
  Scenario: Sin sesiones en vivo
    Given una comisión que no tuvo sesiones en vivo
    When el docente pide el resultado final
    Then el final es el de las evaluaciones
    And el componente en vivo no tiene dato

  @backend @edge-case
  Scenario: Sin actividades de período abierto
    Given una comisión con solo sesiones en vivo
    When el docente pide el resultado final
    Then el final es el del componente en vivo
    And el componente de evaluaciones no tiene dato

  @backend @edge-case
  Scenario: Sin ningún componente
    Given una comisión sin actividades ni sesiones
    When el docente pide el resultado final
    Then el final de cada estudiante no tiene dato

  @backend @edge-case
  Scenario: Redondeo una sola vez
    Given un estudiante con componentes de 7,25 y 8,0 sin redondear
    When el docente pide el resultado final
    Then el final es 7,6

  @backend @happy-path
  Scenario: La foto no cambia
    Given un resultado ya calculado
    When el docente lo pide de nuevo
    Then recibe la misma foto con la misma fecha de cálculo

  @backend @edge-case
  Scenario: Reabrir y cerrar de nuevo
    Given un resultado ya calculado
    And la comisión se reabre, suma datos nuevos y se cierra otra vez
    When el docente pide el resultado final
    Then se calcula una foto nueva
    And la foto anterior se conserva

  @backend @edge-case
  Scenario: Dos pedidos simultáneos
    Given una comisión cerrada sin foto
    When llegan dos pedidos a la vez
    Then queda una sola foto

  @backend @edge-case
  Scenario: Comisión abierta
    Given una comisión que no está cerrada
    When el docente pide el resultado final
    Then se rechaza con 409

  @backend @edge-case
  Scenario: Docente no asignado
    Given un docente que no está asignado a la comisión
    When pide el resultado o el PDF
    Then se rechaza con 403

  @backend @edge-case
  Scenario: Comisión sin estudiantes
    Given una comisión cerrada sin estudiantes
    When el docente pide el resultado final
    Then se rechaza con 422

  @backend @happy-path
  Scenario: Descargar el PDF
    Given un resultado calculado
    When el docente descarga el reporte
    Then recibe un PDF con la cabecera, el método de cálculo y la tabla de estudiantes
    And el PDF lista las actividades y sesiones consideradas

  @frontend @happy-path
  Scenario: El docente ve el resultado y descarga el reporte
    Given el docente en el detalle de una comisión cerrada
    When abre la tarjeta de resultado final
    Then ve la tabla con evaluaciones, en vivo y final
    And puede descargar el reporte en PDF

  @frontend @edge-case
  Scenario: Falla el cálculo
    Given el docente en el detalle de una comisión cerrada
    When el servidor no puede calcular el resultado
    Then ve un aviso de error con la opción de reintentar

  @frontend @edge-case
  Scenario: Comisión abierta no muestra resultado
    Given el docente en el detalle de una comisión abierta
    Then no ve la tarjeta de resultado final
