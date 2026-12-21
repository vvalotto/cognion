@US-13.3.3
Feature: Reapertura de comisión con conflicto (US-13.3.3)
  Como docente o administrador
  Quiero que una comisión no vuelva a estar abierta si eso deja a alguien en dos de la misma materia
  Para no romper la regla de una sola comisión por materia

  # Los avisos de las dos pantallas se prueban con Vitest.

  # --- B. Reapertura ---

  @backend @error-handling
  Scenario: No se reabre una comisión si un inscripto ya cursa la materia en otra
    Given una comisión cerrada con un inscripto que cursa la materia en otra comisión abierta
    When el docente la reabre
    Then responde 422 "comision_con_estudiantes_en_otra"
    And la respuesta nombra al estudiante con el horario de la otra comisión
    And la comisión sigue cerrada

  @backend @error-handling
  Scenario: El rechazo lista a todos los que chocan, por nombre
    Given una comisión cerrada con dos inscriptos que cursan la materia en otras comisiones abiertas
    When el docente la reabre
    Then responde 422 "comision_con_estudiantes_en_otra"
    And la respuesta lista a los dos ordenados por nombre

  @backend @error-handling
  Scenario: Una cuenta inactiva también cuenta como conflicto
    Given una comisión cerrada con un inscripto que cursa la materia en otra comisión abierta
    And la cuenta de ese estudiante está inactiva
    When el docente la reabre
    Then responde 422 "comision_con_estudiantes_en_otra"

  @backend @happy-path
  Scenario: Resuelto el conflicto, la comisión se reabre
    Given una comisión cerrada con un inscripto que cursa la materia en otra comisión abierta
    And ese estudiante deja la otra comisión
    When el docente la reabre
    Then responde 200 y la comisión queda abierta

  @backend @happy-path
  Scenario Outline: Inscripciones que no bloquean la reapertura
    Given una comisión cerrada con un inscripto que además está en <otra>
    When el docente la reabre
    Then responde 200 y la comisión queda abierta

    Examples:
      | otra                                           |
      | una comisión de otra materia                   |
      | una comisión cerrada de la misma materia       |
      | una comisión deshabilitada de la misma materia |

  @backend
  Scenario: Quien fue dado de baja de la comisión no bloquea la reapertura
    Given una comisión cerrada de la que un estudiante fue dado de baja y ahora cursa en otra
    When el docente la reabre
    Then responde 200 y la comisión queda abierta

  # --- C. Reactivación ---

  @backend @error-handling
  Scenario: No se reactiva una comisión si un inscripto ya cursa la materia en otra
    Given una comisión deshabilitada con un inscripto que cursa la materia en otra comisión abierta
    When el administrador la reactiva
    Then responde 422 "comision_con_estudiantes_en_otra"
    And la comisión sigue deshabilitada

  @backend
  Scenario: Reactivar una comisión cerrada no se controla
    Given una comisión cerrada y deshabilitada con un inscripto que cursa la materia en otra
    When el administrador la reactiva
    Then responde 200
    And al reabrirla el docente responde 422 "comision_con_estudiantes_en_otra"

  # --- D. Simultaneidad ---

  @backend
  Scenario: Una inscripción simultánea con la reapertura no deja a nadie en dos comisiones
    Given una comisión cerrada con un inscripto y otra abierta de la misma materia
    When el docente la reabre a la vez que el estudiante se anota en la otra
    Then el estudiante queda cursando una sola
