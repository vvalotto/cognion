@US-13.2.3
Feature: Dejar la materia y cambiar de comisión (US-13.2.3)
  Como estudiante
  Quiero dejar una materia o pasarme a otra comisión de la misma materia
  Para corregir una elección sin perder lo que ya rendí

  # --- A. Dejar la materia ---

  @backend @happy-path
  Scenario: Dejar una materia que curso
    Given un estudiante anotado en una comisión abierta, con una actividad abierta
    When deja la materia
    Then su inscripción queda dada de baja, con la fecha y con él como autor
    And ya no la ve entre las que cursa
    And ya no ve esa actividad
    And la comisión se le vuelve a ofrecer

  @backend
  Scenario: Lo rendido no se borra
    Given un estudiante que terminó una evaluación en la comisión que cursa
    When deja la materia
    Then su evaluación sigue guardada, con sus respuestas

  @backend
  Scenario: Dejar una materia no toca las otras
    Given un estudiante que cursa dos materias
    When deja una de ellas
    Then sigue cursando la otra

  @backend
  Scenario Outline: Inscripciones que no se pueden dejar
    Given un estudiante <situación>
    When intenta dejar esa comisión
    Then se rechaza
    And sus inscripciones quedan como estaban

    Examples:
      | situación                               |
      | que no está anotado en esa comisión     |
      | que ya había dejado esa comisión        |
      | anotado en una comisión que se cerró    |

  @backend
  Scenario: Dejar una comisión que no existe
    Given un estudiante sin inscripciones
    When intenta dejar una comisión que no existe
    Then recibe que la comisión no existe

  # --- B. Cambiar de comisión ---

  @backend @happy-path
  Scenario: Cambiarme a otra comisión de la misma materia
    Given un estudiante anotado en la comisión de los lunes de una materia
    And otra comisión abierta de esa materia, los martes
    When se cambia a la de los martes
    Then queda con inscripción activa solo en la de los martes
    And su inscripción en la de los lunes queda dada de baja

  @backend
  Scenario: Volver a la comisión de la que me había cambiado
    Given un estudiante que se cambió de la comisión de los lunes a la de los martes
    When se cambia otra vez a la de los lunes
    Then se reactiva su inscripción en la de los lunes, sin crear otra
    And su inscripción en la de los martes queda dada de baja

  @backend
  Scenario: Cambiarme no me da otro intento
    Given una actividad abierta dirigida a las comisiones de los lunes y de los martes
    And un estudiante de la comisión de los lunes que ya la terminó
    When se cambia a la de los martes
    Then ve esa actividad como finalizada
    And si la inicia recibe su misma evaluación, no una nueva

  @backend
  Scenario: Cambiarme a la comisión en la que ya estoy
    Given un estudiante anotado en una comisión abierta
    When intenta cambiarse a esa misma comisión
    Then se rechaza porque ya cursa la materia
    And sus inscripciones quedan como estaban

  @backend
  Scenario: Cambiarme en una materia que no curso
    Given un estudiante sin inscripciones
    And una comisión ofrecida
    When intenta cambiarse a esa comisión
    Then se rechaza como regla incumplida
    And no se crea ninguna inscripción

  @backend
  Scenario Outline: Si el destino no se ofrece, sigo donde estaba
    Given un estudiante anotado en la comisión de los lunes de una materia
    And otra comisión de esa materia <situación>
    When intenta cambiarse a esa otra comisión
    Then se rechaza como regla incumplida
    And sigue anotado en la de los lunes

    Examples:
      | situación                   |
      | cerrada                     |
      | dada de baja                |
      | sin ningún docente asignado |

  @backend
  Scenario: Cambiarme en una materia dada de baja
    Given un estudiante anotado en una comisión de una materia que se dio de baja
    And otra comisión abierta de esa materia
    When intenta cambiarse a esa otra comisión
    Then se rechaza como regla incumplida
    And sigue anotado en la suya

  @backend
  Scenario: Cambiarme a una comisión que no existe
    Given un estudiante anotado en una comisión abierta
    When intenta cambiarse a una comisión que no existe
    Then recibe que la comisión no existe
    And sus inscripciones quedan como estaban

  @backend
  Scenario: Dos cambios a la vez
    Given un estudiante anotado en una comisión, con otras dos abiertas de esa materia
    When pide cambiarse a las dos al mismo tiempo
    Then queda con una sola inscripción activa en esa materia

  # --- C. Evaluación a medias ---

  @backend
  Scenario Outline: No me puedo ir con una evaluación sin terminar
    Given un estudiante que empezó la evaluación "Parcial 1" en la comisión que cursa y la tiene <estado>
    When intenta <acción>
    Then se rechaza porque tiene sin terminar "Parcial 1"
    And sus inscripciones quedan como estaban

    Examples:
      | estado     | acción               |
      | en curso   | dejar la materia     |
      | suspendida | dejar la materia     |
      | en curso   | cambiar de comisión  |
      | suspendida | cambiar de comisión  |

  @backend
  Scenario Outline: Cuando la termino, me puedo ir
    Given un estudiante que empezó y terminó una evaluación en la comisión que cursa
    When intenta <acción>
    Then se acepta

    Examples:
      | acción              |
      | dejar la materia    |
      | cambiar de comisión |

  @backend
  Scenario: Una evaluación sin terminar de otra materia no me frena
    Given un estudiante que cursa dos materias
    And tiene una evaluación sin terminar en la primera
    When deja la segunda
    Then se acepta

  # --- D. Cursadas anteriores ---

  @backend
  Scenario: Una materia que dejé
    Given un estudiante que dejó una comisión
    When consulta sus comisiones
    Then esa comisión aparece entre las anteriores como "la_dejaste", con su materia, horario, docente y la fecha en que la dejó

  @backend
  Scenario: Una comisión que se cerró
    Given un estudiante anotado en una comisión que después se cerró
    When consulta sus comisiones
    Then esa comisión aparece entre las anteriores como "cerrada", con la fecha de cierre
    And no aparece entre las que cursa

  @backend
  Scenario: Una comisión que se dio de baja
    Given un estudiante anotado en una comisión que después se dio de baja
    When consulta sus comisiones
    Then esa comisión aparece entre las anteriores como "cerrada", sin fecha

  @backend
  Scenario: Una que dejé y después se cerró
    Given un estudiante que dejó una comisión que después se cerró
    When consulta sus comisiones
    Then esa comisión aparece entre las anteriores como "la_dejaste"

  @backend
  Scenario: Orden de las anteriores
    Given un estudiante que dejó dos materias en fechas distintas
    When consulta sus comisiones
    Then recibe primero la que dejó más recientemente

  # --- Permisos ---

  @backend
  Scenario: Solo dejo lo mío
    Given dos estudiantes anotados en la misma comisión
    When el primero deja la materia
    Then el segundo sigue cursándola

  @backend
  Scenario Outline: Solo un estudiante deja y se cambia
    Given <quién>
    When intenta <acción>
    Then recibe <respuesta>

    Examples:
      | quién              | acción              | respuesta |
      | un docente         | dejar la materia    | 403       |
      | un docente         | cambiar de comisión | 403       |
      | un administrador   | dejar la materia    | 403       |
      | un administrador   | cambiar de comisión | 403       |
      | alguien sin sesión | dejar la materia    | 401       |
      | alguien sin sesión | cambiar de comisión | 401       |
