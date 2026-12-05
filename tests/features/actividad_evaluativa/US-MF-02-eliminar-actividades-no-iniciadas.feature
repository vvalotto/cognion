@US-MF-02
Feature: El docente elimina una actividad que nadie inició (US-MF-02)
  Como docente
  Quiero eliminar una actividad que nadie inició
  Para que no queden a la vista actividades que no aportan información

  Background:
    Given un docente asignado a una comisión de la materia, con estudiantes

  # --- Período abierto ---

  @backend @happy-path
  Scenario Outline: Eliminar una actividad sin evaluaciones, en cualquier estado
    Given una actividad de período abierto <estado> sin evaluaciones
    When el docente la elimina
    Then no figura en las actividades del docente ni en las del estudiante
    And consultarla responde que no existe

    Examples:
      | estado     |
      | programada |
      | en curso   |
      | cerrada    |
      | vencida    |

  @backend @error
  Scenario: Una actividad ya iniciada no se puede eliminar
    Given una actividad de período abierto en curso con una evaluación
    When el docente intenta eliminarla
    Then la eliminación se rechaza con 422
    And la actividad sigue figurando

  @backend @error
  Scenario Outline: Una actividad eliminada no admite ninguna operación
    Given una actividad de período abierto en curso eliminada
    When se intenta <operacion>
    Then se rechaza porque la actividad no existe

    Examples:
      | operacion            |
      | iniciar la evaluación |
      | extender el plazo    |
      | editar el título     |
      | cerrarla             |
      | volver a eliminarla  |

  @backend @happy-path
  Scenario: Eliminar pidiendo aviso envía el correo
    Given una actividad de período abierto en curso sin evaluaciones
    When el docente la elimina con aviso a los estudiantes
    Then cada destinatario del correo de apertura recibe "Actividad eliminada"

  @backend @happy-path
  Scenario: Eliminar sin pedir aviso no envía correo
    Given una actividad de período abierto en curso sin evaluaciones
    When el docente la elimina
    Then no se envía ningún correo

  @backend @edge-case
  Scenario Outline: Una actividad ya terminada no avisa aunque se pida
    Given una actividad de período abierto <estado> sin evaluaciones
    When el docente la elimina con aviso a los estudiantes
    Then la actividad se elimina
    And no se envía ningún correo

    Examples:
      | estado  |
      | cerrada |
      | vencida |

  # --- Sesiones en vivo ---

  @backend @happy-path
  Scenario: Eliminar una sesión en espera avisa a quienes están en la sala
    Given una sesión en vivo en espera con estudiantes unidos
    When el docente elimina la sesión
    Then la sala recibe el aviso de sesión cancelada
    And la sesión no figura en la comisión

  @backend @happy-path
  Scenario: Eliminar una sesión cancelada
    Given una sesión en vivo cancelada
    When el docente elimina la sesión
    Then la sesión no figura en la comisión

  @backend @error
  Scenario Outline: Una sesión que se inició no se puede eliminar
    Given una sesión en vivo <estado>
    When el docente intenta eliminar la sesión
    Then la eliminación se rechaza con 422
    And la sesión sigue figurando en su estado

    Examples:
      | estado     |
      | en curso   |
      | finalizada |

  @backend @error
  Scenario Outline: Una sesión eliminada no admite ninguna operación
    Given una sesión en vivo eliminada
    When se intenta <operacion> la sesión
    Then se rechaza porque la sesión no existe

    Examples:
      | operacion    |
      | unirse a     |
      | consultar    |
      | iniciar      |
      | cancelar     |
      | eliminar     |

  # --- Autorización y estadísticas ---

  @backend @error
  Scenario Outline: Sin autorización no se puede eliminar
    Given <actividad> sin uso
    And un docente <sin_permiso>
    When ese docente intenta eliminarla
    Then la eliminación se rechaza con 403

    Examples:
      | actividad                        | sin_permiso                   |
      | una actividad de período abierto | sin comisiones en la materia  |
      | una sesión en vivo               | no asignado a esa comisión    |

  @backend @edge-case
  Scenario: La completitud no cuenta una actividad eliminada
    Given dos actividades de período abierto en curso sin evaluaciones
    When el docente elimina una
    Then la completitud de la comisión solo considera la otra
