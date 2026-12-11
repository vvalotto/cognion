@US-RT-01
Feature: Una pregunta en uso no se reescribe ni se da de baja (US-RT-01)
  Como docente
  Quiero que editar una pregunta ya usada no cambie lo que vieron los estudiantes, y que no se pueda dar de baja una pregunta que una actividad necesita
  Para que las evaluaciones hechas conserven su resultado y ninguna actividad quede sin poder iniciarse

  Background:
    Given un docente asignado a una comisión de la materia, con estudiantes

  # --- A. Editar crea una versión nueva ---

  @backend @happy-path
  Scenario: Editar una pregunta ya respondida no cambia la revisión
    Given un estudiante que eligió «París» en una pregunta y quedó correcta
    When el docente reordena las opciones de la pregunta
    Then la revisión del estudiante sigue mostrando «París» y correcta

  @backend @happy-path
  Scenario: La edición crea una versión nueva
    Given una pregunta activa
    When el docente cambia su texto
    Then existe una pregunta nueva, activa, con otro id y la misma posición en el listado
    And la anterior queda inactiva con su contenido original

  @backend @happy-path
  Scenario: Edición sin cambios
    Given una pregunta activa
    When el docente guarda sin cambiar nada
    Then no se crea ninguna versión y se devuelve la misma pregunta

  @backend @happy-path
  Scenario: Evaluación en curso durante la edición
    Given un estudiante con una evaluación iniciada que incluye la pregunta
    When el docente reordena las opciones y el estudiante responde
    Then su respuesta se corrige contra las opciones que él vio

  @backend @happy-path
  Scenario: El sorteo no usa la versión anterior
    Given una pregunta editada
    When un estudiante inicia una evaluación
    Then el sorteo incluye la versión nueva y no la anterior

  @backend @error
  Scenario: Ediciones simultáneas
    Given una pregunta activa
    When llegan dos ediciones a la vez
    Then una crea la versión nueva y la otra recibe 409
    And hay una sola versión activa

  # --- B. Una pregunta que una actividad necesita no se da de baja ---

  @backend @error
  Scenario: Baja de una pregunta que una actividad necesita
    Given una actividad abierta que sortea 5 preguntas de un tema con exactamente 5 activas
    When el docente da de baja una de ellas
    Then se rechaza con 409 que nombra la actividad
    And la pregunta sigue activa

  @backend @happy-path
  Scenario: Baja con margen
    Given una actividad abierta que sortea 5 preguntas de un tema con 6 activas
    When el docente da de baja una
    Then se da de baja

  @backend @happy-path
  Scenario Outline: Actividad que ya no puede iniciarse
    Given una actividad <estado> que sortearía todas las preguntas del tema
    When el docente da de baja una pregunta del tema
    Then se da de baja

    Examples:
      | estado    |
      | cerrada   |
      | vencida   |
      | eliminada |

  @backend @error
  Scenario Outline: Baja de una pregunta de una sesión en vivo sin terminar
    Given una sesión en vivo <estado> que incluye la pregunta
    When el docente intenta darla de baja
    Then se rechaza con 409 que nombra la sesión

    Examples:
      | estado    |
      | en espera |
      | en curso  |

  @backend @happy-path
  Scenario Outline: Sesión en vivo terminada
    Given una sesión en vivo <estado> que incluyó la pregunta
    When el docente da de baja la pregunta
    Then se da de baja

    Examples:
      | estado     |
      | finalizada |
      | cancelada  |

  @backend @error
  Scenario: Cambiar el tema deja a una actividad sin preguntas
    Given una actividad abierta que sortea 5 preguntas del tema X con exactamente 5 activas
    When el docente edita una de ellas pasándola al tema Y
    Then se rechaza con 409 y no se crea ninguna versión

  @backend @happy-path
  Scenario: Cambiar solo el texto con el conjunto justo
    Given una actividad abierta con el conjunto justo
    When el docente cambia solo el texto de una pregunta del conjunto
    Then se crea la versión nueva

  # --- C. Resguardo al iniciar una evaluación ---

  @backend @error
  Scenario: Iniciar sin preguntas suficientes
    Given una actividad abierta cuyo conjunto activo tiene menos preguntas que las que sortea
    When un estudiante la inicia
    Then recibe 409 con el motivo y no se crea ninguna evaluación

  # --- Autorización ---

  @backend @error
  Scenario Outline: Sin autorización
    Given un docente sin la materia de la pregunta
    When intenta <operacion>
    Then recibe 403

    Examples:
      | operacion         |
      | editarla          |
      | darla de baja     |
