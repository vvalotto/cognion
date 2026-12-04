@US-12.3.3
Feature: La respuesta debe tener la forma de su pregunta (US-12.3.3)
  Como estudiante que rinde una evaluación o participa de una sesión en vivo
  Quiero que una respuesta que no corresponde a la pregunta se rechace sin contarse
  Para no perder intentos ni puntaje por un envío que no se puede corregir

  @backend @error
  Scenario: Período abierto rechaza una forma de otro tipo
    Given una evaluación en curso cuya pregunta actual es de opción múltiple
    When el estudiante responde {"valor": true}
    Then recibe 422
    And la respuesta no se registra
    And sus intentos disponibles no cambian

  @backend @error
  Scenario: Sesión en vivo rechaza una forma de otro tipo
    Given una sesión en vivo con las opciones de una pregunta de Verdadero/Falso a la vista
    When el estudiante responde {"opcion_indice": 0}
    Then recibe 422
    And el histograma y su puntaje no cambian

  @backend @happy-path
  Scenario: Una respuesta bien formada se corrige como antes
    Given una evaluación en curso cuya pregunta actual es de opción múltiple
    When el estudiante elige la opción correcta
    Then la respuesta se registra como correcta
