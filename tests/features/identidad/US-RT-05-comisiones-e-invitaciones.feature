@US-RT-05
Feature: Bajas, invitaciones y comisiones cerradas (US-RT-05)
  Como administrador y docente
  Quiero que nadie se sume a una comisión cerrada o dada de baja y que borrar no deje datos colgados
  Para no tener cuentas en comisiones que ya no corresponden ni datos que apuntan a algo inexistente

  # --- A. Una sola regla de alta ---

  @backend @happy-path
  Scenario: Autoregistro en una comisión dada de baja
    Given una comisión dada de baja
    When un estudiante se autoregistra en ella
    Then se rechaza porque la comisión está deshabilitada y no se crea la cuenta

  @backend
  Scenario: Invitación anterior al cierre de la comisión
    Given una invitación emitida y la comisión después cerrada
    When un estudiante se registra con esa invitación
    Then se rechaza porque la comisión está cerrada, no se crea la cuenta y la invitación no se consume

  @backend
  Scenario: Invitación de una comisión dada de baja
    Given una invitación emitida y la comisión después dada de baja
    When un estudiante se registra con esa invitación
    Then se rechaza porque la comisión está deshabilitada y no se crea la cuenta

  @backend
  Scenario: No se generan invitaciones en una comisión dada de baja
    Given una comisión dada de baja con un docente asignado
    When el docente genera una invitación individual o un link grupal
    Then se rechaza porque la comisión está deshabilitada

  # --- B. Invitación de un solo uso ---

  @backend
  Scenario: Una invitación individual sirve una sola vez aunque lleguen juntos
    Given una invitación individual vigente
    When ocho estudiantes distintos la usan al mismo tiempo
    Then se crea una sola cuenta y los otros siete reciben invitación ya usada

  @backend
  Scenario: Un registro rechazado no gasta la invitación
    Given una invitación individual vigente y un correo ya registrado
    When un estudiante se registra con ese correo
    Then se rechaza por correo repetido y la invitación sigue vigente

  # --- C y D. Bajas que miran lo que las usa ---

  @backend
  Scenario: Comisión con una invitación pendiente
    Given una comisión sin estudiantes con una invitación pendiente
    When el administrador la elimina
    Then queda dada de baja, responde 200 y la invitación se conserva

  @backend
  Scenario: Comisión con actividades o sesiones en vivo
    Given una comisión sin estudiantes ni invitaciones con una actividad o una sesión en vivo
    When el administrador la elimina
    Then queda dada de baja y la actividad o la sesión siguen apuntando a una comisión existente

  @backend
  Scenario: Comisión sin nada que la use
    Given una comisión sin estudiantes, invitaciones, actividades ni sesiones
    When el administrador la elimina
    Then se borra y responde 204

  @backend
  Scenario: Estudiante que participó en una sesión en vivo
    Given un estudiante que figura en el ranking de una sesión en vivo
    When el administrador elimina su cuenta
    Then queda deshabilitada y el ranking conserva su nombre
