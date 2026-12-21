@US-13.3.2
Feature: El administrador inscribe y da de baja a un estudiante (US-13.3.2)
  Como administrador
  Quiero inscribir o dar de baja a un estudiante desde su cuenta
  Para resolver los casos que el estudiante no puede resolver solo

  # La pantalla de la cuenta y sus diálogos se prueban con Vitest.
  # La baja usa el endpoint de US-13.3.1, ya cubierto por sus escenarios.

  # --- A. Ver ---

  @backend @happy-path
  Scenario: El administrador ve las comisiones de un estudiante
    Given un estudiante anotado en una comisión de una materia
    When el administrador consulta las comisiones de la cuenta
    Then la ve entre las que cursa, con su materia y su horario

  # --- B. Inscribir ---

  @backend @happy-path
  Scenario: El administrador inscribe a un estudiante sin comisiones
    Given un estudiante sin comisiones y una comisión abierta con docente
    When el administrador lo inscribe en esa comisión
    Then responde 201
    And el estudiante la ve entre las que cursa

  @backend
  Scenario: Inscribir de nuevo a quien dejó la comisión no le da otro intento
    Given un estudiante que rindió una actividad y dejó la comisión
    When el administrador lo inscribe en esa comisión
    Then responde 201
    And ve esa actividad como finalizada

  # --- C. Cambiar de comisión ---

  @backend @happy-path
  Scenario: El administrador cambia a un estudiante de comisión
    Given un estudiante anotado en una comisión y otra abierta de la misma materia
    When el administrador lo cambia a la otra comisión
    Then responde 200 y cursa solo la nueva
    And la anterior figura como cursada con motivo "de_baja"

  @backend @error-handling
  Scenario: No se cambia de comisión con una evaluación sin terminar
    Given un estudiante con una evaluación sin terminar y otra comisión abierta de la materia
    When el administrador intenta cambiarlo de comisión
    Then responde 409 "tiene_evaluacion_sin_terminar" con el mensaje "Tiene sin terminar Parcial 1."
    And sigue cursando solo la comisión de origen

  # --- E. Rechazos ---

  @backend @error-handling
  Scenario: Inscribir a quien ya cursa la materia
    Given un estudiante anotado en una comisión y otra abierta de la misma materia
    When el administrador intenta inscribirlo en la otra
    Then la inscripción se rechaza porque ya cursa la materia
    And sigue cursando solo la comisión de origen

  @backend @error-handling
  Scenario Outline: Comisiones que no se ofrecen
    Given un estudiante sin comisiones y una comisión <situacion>
    When el administrador intenta inscribirlo en esa comisión
    Then responde 422
    And no cursa ninguna comisión

    Examples:
      | situacion                        |
      | cerrada                          |
      | sin docente                      |
      | de una materia dada de baja      |

  @backend @error-handling
  Scenario: Una cuenta inactiva no se puede inscribir
    Given un estudiante con la cuenta inactiva y una comisión abierta con docente
    When el administrador intenta inscribirlo en esa comisión
    Then responde 422
    And no cursa ninguna comisión

  @backend @error-handling
  Scenario: La cuenta de un docente no se puede inscribir
    Given la cuenta de un docente y una comisión abierta con docente
    When el administrador intenta inscribirla en esa comisión
    Then responde 404

  @backend @seguridad
  Scenario Outline: Solo el administrador usa estas operaciones
    Given un estudiante sin comisiones y una comisión abierta con docente
    When un <perfil> intenta verlo, inscribirlo y cambiarlo
    Then las tres veces responde 403

    Examples:
      | perfil     |
      | docente    |
      | estudiante |

  @backend
  Scenario: Dos inscripciones a la vez en la misma materia dejan una sola
    Given un estudiante sin comisiones y dos comisiones abiertas de la misma materia
    When el administrador lo inscribe en las dos a la vez
    Then queda cursando una sola
