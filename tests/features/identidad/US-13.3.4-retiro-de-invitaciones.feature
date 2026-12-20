@US-13.3.4
Feature: Retiro de las invitaciones (US-13.3.4)
  Como responsable del sistema
  Quiero quitar el link de invitación
  Para no mantener una vía de alta que dejó de tener sentido

  # Las pantallas se prueban con Vitest. La migración (subir y bajar) y la ausencia de
  # referencias en el código se prueban con tests de integración y de guarda.

  @backend @error-handling
  Scenario Outline: Las rutas de las invitaciones ya no existen
    Given una comisión abierta con su docente
    When el docente pide <metodo> <ruta>
    Then la aplicación responde que esa ruta no existe

    Examples:
      | metodo | ruta                                      |
      | POST   | /comisiones/{comision}/invitaciones       |
      | POST   | /comisiones/{comision}/invitaciones/grupal |
      | GET    | /comisiones/{comision}/invitaciones/grupal |
      | POST   | /comisiones/{comision}/invitaciones/grupal/revocar |
      | GET    | /identidad/invitaciones/{token}           |
      | POST   | /identidad/registro                       |

  @backend
  Scenario: La tabla de invitaciones ya no existe
    Given la base con todas las migraciones aplicadas
    Then no hay una tabla de invitaciones

  @backend @happy-path
  Scenario: Un estudiante entra sin ningún link
    Given una comisión abierta con su docente
    When un estudiante crea su cuenta y se anota en la comisión desde "Mis materias"
    Then la ve entre las que cursa
    And ve las actividades de la comisión

  @backend @happy-path
  Scenario: Las inscripciones existentes siguen donde estaban
    Given un estudiante inscripto en una comisión
    When se retiran las invitaciones
    Then el estudiante sigue cursando esa comisión

  @backend @happy-path
  Scenario: Una comisión sin nada que la use se puede eliminar
    Given una comisión sin inscriptos, actividades ni sesiones
    When el administrador la elimina
    Then la comisión se borra
