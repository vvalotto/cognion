@US-RT-05
Feature: Bajas de comisiones y de cuentas (US-RT-05)
  Como administrador
  Quiero que borrar no deje datos colgados
  Para no tener datos que apuntan a algo inexistente

  # Las altas por invitación y el link grupal se retiraron en US-13.3.4.

  # --- Bajas que miran lo que las usa ---

  @backend
  Scenario: Comisión con actividades o sesiones en vivo
    Given una comisión sin estudiantes con una actividad o una sesión en vivo
    When el administrador la elimina
    Then queda dada de baja y la actividad o la sesión siguen apuntando a una comisión existente

  @backend
  Scenario: Comisión sin nada que la use
    Given una comisión sin estudiantes, actividades ni sesiones
    When el administrador la elimina
    Then se borra y responde 204

  @backend
  Scenario: Estudiante que participó en una sesión en vivo
    Given un estudiante que figura en el ranking de una sesión en vivo
    When el administrador elimina su cuenta
    Then queda deshabilitada y el ranking conserva su nombre
