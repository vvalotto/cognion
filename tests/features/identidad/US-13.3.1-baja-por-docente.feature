@US-13.3.1
Feature: El docente da de baja a un inscripto (US-13.3.1)
  Como docente
  Quiero dar de baja a un estudiante de mi comisión
  Para sacar a quien se anotó por error o no corresponde

  # Los diálogos, la tabla y los avisos se prueban con Vitest.
  # Estos escenarios cubren lo que responde la API.

  # --- A. Dar de baja ---

  @backend @happy-path
  Scenario: El docente asignado da de baja a un inscripto
    Given un estudiante anotado en una comisión de un docente
    When el docente lo da de baja
    Then responde 204 y deja de figurar en el listado de la comisión
    And el estudiante ve esa cursada como anterior con motivo "de_baja"
    And queda registrado que la baja la hizo el docente

  @backend
  Scenario: El administrador puede dar de baja en cualquier comisión
    Given un estudiante anotado en una comisión de un docente
    When el administrador lo da de baja
    Then responde 204 y deja de figurar en el listado de la comisión

  @backend
  Scenario: Quien dejó la materia por su cuenta sigue viendo que la dejó
    Given un estudiante que dejó una comisión
    When consulta sus comisiones
    Then esa cursada anterior tiene motivo "la_dejaste"

  @backend
  Scenario: Lo rendido se conserva y volver a anotarse no da otro intento
    Given un estudiante que rindió una actividad de su comisión
    When el docente lo da de baja
    Then su evaluación sigue guardada
    When vuelve a anotarse en la comisión
    Then ve esa actividad como finalizada

  # --- Rechazos ---

  @backend @error-handling
  Scenario: No se da de baja con una evaluación sin terminar
    Given un estudiante con una evaluación empezada y sin terminar en una actividad de la comisión
    When el docente intenta darlo de baja
    Then responde 409 "tiene_evaluacion_sin_terminar" con el nombre de la actividad
    And sigue anotado en la comisión

  @backend @error-handling
  Scenario: No hay bajas en una comisión cerrada
    Given un estudiante anotado en una comisión que después se cerró
    When el docente intenta darlo de baja
    Then responde 422
    And sigue anotado en la comisión

  @backend @error-handling
  Scenario: Quien no está anotado no se puede dar de baja
    Given un estudiante que dejó una comisión
    When el docente intenta darlo de baja
    Then la baja se rechaza porque no está anotado

  @backend @seguridad
  Scenario: Un docente no asignado no puede dar de baja
    Given un estudiante anotado en una comisión de un docente
    When otro docente intenta darlo de baja
    Then responde 403
    And sigue anotado en la comisión

  @backend @seguridad
  Scenario: Un estudiante no puede dar de baja a otro
    Given un estudiante anotado en una comisión de un docente
    When otro estudiante intenta darlo de baja
    Then responde 403
    And sigue anotado en la comisión

  # --- B. Orden del listado ---

  @backend
  Scenario: El listado de estudiantes sale ordenado por nombre
    Given una comisión con estudiantes anotados en este orden: "Sofía Fernández", "Juan Benítez", "Martín Gómez"
    When el docente consulta el listado
    Then los ve en este orden: "Juan Benítez", "Martín Gómez", "Sofía Fernández"
