@US-13.1.1
Feature: Inscripción de un estudiante en comisiones (US-13.1.1)
  Como estudiante
  Quiero una sola cuenta con varias inscripciones
  Para cursar varias materias, y recursar, sin crear otra cuenta ni perder mi historial

  # --- A. Anotarse ---

  @backend @happy-path
  Scenario: Cursar dos materias a la vez
    Given un estudiante inscripto en una comisión abierta de Ingeniería de Software
    When se lo inscribe en una comisión abierta de Gestión de Proyectos
    Then tiene dos inscripciones activas, una en cada comisión

  @backend
  Scenario: No dos comisiones abiertas de la misma materia
    Given un estudiante inscripto en la comisión A, abierta, de Ingeniería de Software
    When se lo inscribe en la comisión B, abierta, de Ingeniería de Software
    Then se rechaza porque ya cursa la materia y sigue inscripto solo en A

  @backend
  Scenario: Recursar en otra comisión
    Given un estudiante inscripto en la comisión A de Ingeniería de Software, ya cerrada
    When se lo inscribe en la comisión B, abierta, de la misma materia
    Then queda inscripto en B y conserva su inscripción en A

  @backend
  Scenario: Dos pedidos simultáneos para la misma materia
    Given un estudiante sin inscripciones y dos comisiones abiertas de la misma materia
    When llegan a la vez un pedido para anotarlo en cada una
    Then se acepta uno solo y el otro se rechaza porque ya cursa la materia

  @backend
  Scenario: No se puede anotar en una comisión cerrada
    Given un estudiante y una comisión cerrada
    When se lo inscribe en esa comisión
    Then se rechaza porque la comisión está cerrada

  @backend
  Scenario: No se puede anotar en una comisión dada de baja
    Given un estudiante y una comisión deshabilitada
    When se lo inscribe en esa comisión
    Then se rechaza porque la comisión está deshabilitada

  # --- B. Dejar la materia ---

  @backend
  Scenario: Dejar la materia no borra la inscripción
    Given un estudiante con una inscripción activa en la comisión A
    When se la da de baja
    Then la inscripción queda de baja, con la fecha y quién lo hizo
    And el estudiante puede anotarse en otra comisión abierta de la misma materia

  @backend
  Scenario: Volver a la comisión que se dejó
    Given un estudiante que dejó la comisión A, todavía abierta
    When se lo vuelve a inscribir en A
    Then se reactiva la misma inscripción y no se crea otra

  @backend
  Scenario: No se da de baja dos veces
    Given un estudiante con la inscripción en A ya dada de baja
    When se la vuelve a dar de baja
    Then se rechaza porque la inscripción no está activa

  # --- C. Lo que ya existía sigue funcionando ---

  @backend
  Scenario: Quien dejó la comisión no figura en ella
    Given una comisión con dos estudiantes, uno con la inscripción dada de baja
    When se listan sus estudiantes y los destinatarios de sus avisos
    Then solo aparece el que tiene la inscripción activa

  @backend
  Scenario: Una comisión con una inscripción de baja no se borra
    Given una comisión cuya única inscripción está dada de baja
    When el administrador la elimina
    Then queda deshabilitada y la inscripción se conserva

  @backend
  Scenario: El autoregistro crea la cuenta con su inscripción
    Given una comisión abierta
    When un estudiante se autoregistra en ella
    Then queda con una inscripción activa en esa comisión
    And ve la materia de esa comisión, igual que antes

  @backend
  Scenario: El registro por invitación crea la cuenta con su inscripción
    Given una invitación vigente de una comisión abierta
    When un estudiante se registra con esa invitación
    Then queda con una inscripción activa en esa comisión

  # --- D. Migración ---

  @backend @migracion
  Scenario: La migración conserva a cada estudiante en su comisión
    Given una base de la versión anterior con estudiantes en comisiones abiertas y cerradas
    When se aplica la migración
    Then cada estudiante tiene una sola inscripción, activa, en la comisión que tenía

  @backend @migracion
  Scenario: No se vuelve atrás si algún estudiante tiene más de una inscripción
    Given una base migrada con un estudiante inscripto en dos materias
    When se intenta deshacer la migración
    Then se niega explicando por qué y no se pierde ninguna inscripción
