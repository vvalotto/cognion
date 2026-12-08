@US-MF-04c
Feature: El docente configura los parámetros del cálculo del resultado final (US-MF-04c)
  Como docente asignado a una comisión abierta
  Quiero ajustar cuánto pesan las evaluaciones y qué pasa con las no realizadas, viendo cómo queda
  Para que el resultado final respete el criterio de mi materia

  Background:
    Given una comisión abierta con un docente asignado

  @backend @happy-path
  Scenario: Comisión sin parámetros guardados
    When el docente consulta los parámetros
    Then recibe peso 0,5 y la evaluación no realizada cuenta 0

  @backend @happy-path
  Scenario: Guardar parámetros
    When el docente guarda peso 0,7 sin promediar las no realizadas
    Then al consultarlos recibe peso 0,7 sin promediar las no realizadas

  @backend @happy-path
  Scenario: El cierre usa los parámetros guardados
    Given la comisión tiene guardado peso 0,7
    And un estudiante con 8,0 en evaluaciones y 5,0 en vivo
    When se cierra la comisión y se pide el resultado final
    Then su final es 7,1
    And el resultado indica peso 0,7

  @backend @happy-path
  Scenario: El reporte indica los parámetros usados
    Given una comisión cerrada con peso 0,7 sin promediar las no realizadas
    When el docente descarga el reporte
    Then el PDF dice evaluaciones 70 %, en vivo 30 % y que la no realizada se excluye

  @backend @edge-case
  Scenario: No promediar las no realizadas
    Given la comisión no promedia las no realizadas
    And un estudiante que hizo una de dos actividades, con 8,0
    When se cierra la comisión y se pide el resultado final
    Then su componente de evaluaciones es 8,0

  @backend @edge-case
  Scenario: No hizo ninguna evaluación y no se promedian
    Given la comisión no promedia las no realizadas
    And un estudiante sin evaluaciones y con 10,0 en vivo
    When se cierra la comisión y se pide el resultado final
    Then no tiene dato de evaluaciones y su final es 10,0

  @backend @error-case
  Scenario Outline: Peso inválido
    When el docente guarda peso <peso>
    Then la operación se rechaza con 422
    And los parámetros siguen siendo los de por defecto

    Examples:
      | peso  |
      | 1,2   |
      | -0,1  |
      | 0,555 |

  @backend @error-case
  Scenario: Comisión cerrada
    Given la comisión se cerró
    When el docente guarda parámetros o pide la vista previa
    Then cada operación se rechaza con 409
    And consultar los parámetros sigue permitido

  @backend @edge-case
  Scenario: Un cierre ya hecho no cambia
    Given un resultado calculado con los parámetros por defecto
    And la comisión se reabre y se guarda peso 0,7
    When se cierra de nuevo y se pide el resultado final
    Then hay una foto nueva con peso 0,7
    And la anterior conserva peso 0,5

  @backend @happy-path
  Scenario: Vista previa sin guardar
    Given un estudiante con 8,0 en evaluaciones y 5,0 en vivo
    When el docente pide la vista previa con peso 0,7
    Then su final en la vista previa es 7,1
    And no se guardan parámetros ni foto

  @backend @edge-case
  Scenario: Vista previa con una evaluación en curso
    Given un estudiante con una evaluación en curso y ninguna finalizada
    When el docente pide la vista previa
    Then esa actividad cuenta como no realizada

  @backend @error-case
  Scenario: Vista previa de una comisión sin estudiantes
    Given una comisión abierta sin estudiantes
    When el docente pide la vista previa
    Then la operación se rechaza con 422

  @backend @error-case
  Scenario: Docente no asignado
    Given un docente que no está asignado a la comisión
    When consulta, guarda o pide la vista previa
    Then cada operación se rechaza con 403

  @frontend @happy-path
  Scenario: Formulario en la comisión abierta
    When el docente abre el detalle de la comisión
    Then ve la tarjeta de cálculo con 50 % y «Cuenta 0 en el promedio»

  @frontend @edge-case
  Scenario: Cambiar un valor oculta la vista previa
    Given el docente está viendo la vista previa
    When cambia el peso
    Then la tabla deja de mostrarse hasta pedirla de nuevo

  @frontend @error-case
  Scenario: Valor fuera de rango en pantalla
    When el docente escribe 120 en el peso
    Then ve el motivo junto al campo y no puede guardar ni pedir la vista previa

  @frontend @edge-case
  Scenario: Comisión cerrada sin formulario
    Given la comisión se cerró
    When el docente abre el detalle de la comisión
    Then no ve el formulario
    And la tarjeta de resultado dice qué se hizo con la no realizada
