@US-13.2.2
Feature: Mis materias: anotarse en una comisión (US-13.2.2)
  Como estudiante
  Quiero ver las materias y comisiones abiertas y anotarme en las que curso
  Para empezar a rendir sin pedirle nada a nadie

  # --- A. Qué ve el estudiante ---

  @backend @happy-path
  Scenario: Ver las comisiones abiertas
    Given un estudiante sin inscripciones
    And una comisión abierta de "Ingeniería de Software" los lunes, con la docente "Ana Ruiz"
    When consulta sus comisiones
    Then esa comisión aparece entre las abiertas, con su materia, su horario y su docente
    And no aparece ninguna entre las que cursa

  @backend
  Scenario Outline: Comisiones que no se ofrecen
    Given un estudiante sin inscripciones
    And una comisión <situación>
    When consulta sus comisiones
    Then esa comisión no aparece entre las abiertas

    Examples:
      | situación                      |
      | cerrada                        |
      | dada de baja                   |
      | de una materia dada de baja    |
      | sin ningún docente asignado    |

  @backend
  Scenario: Lo que curso aparece como cursando y no se vuelve a ofrecer
    Given un estudiante anotado en una comisión abierta
    When consulta sus comisiones
    Then esa comisión aparece entre las que cursa
    And no aparece entre las abiertas

  @backend
  Scenario: Otra comisión de una materia que ya curso se muestra marcada
    Given un estudiante anotado en la comisión de los lunes de una materia
    And otra comisión abierta de esa materia, los martes
    And una comisión abierta de otra materia
    When consulta sus comisiones
    Then la comisión de los martes figura como de una materia que ya cursa
    And la de la otra materia no

  @backend
  Scenario: Orden por materia y horario
    Given comisiones abiertas de dos materias, cargadas en desorden
    When un estudiante consulta sus comisiones
    Then las recibe ordenadas por nombre de materia y después por horario

  # --- B. Anotarse ---

  @backend @happy-path
  Scenario: Anotarse en una comisión abierta
    Given un estudiante sin inscripciones
    And una comisión ofrecida, con una actividad abierta
    When se anota en esa comisión
    Then queda inscripto en ella
    And la ve entre las que cursa
    And ve esa actividad entre las que puede rendir

  @backend
  Scenario: Cursar dos materias a la vez
    Given un estudiante que cursa una materia
    When se anota en una comisión abierta de otra materia
    Then cursa las dos materias

  @backend
  Scenario: Ya curso la materia en otra comisión
    Given un estudiante anotado en la comisión de los lunes de una materia
    When intenta anotarse en la comisión de los martes de esa materia
    Then se rechaza porque ya cursa la materia
    And sigue anotado solo en la de los lunes

  @backend
  Scenario: Anotarme dos veces en la misma comisión
    Given un estudiante anotado en una comisión abierta
    When intenta anotarse otra vez en esa comisión
    Then se rechaza porque ya cursa la materia
    And sigue teniendo una sola inscripción

  @backend
  Scenario: Recursar
    Given un estudiante cuya comisión de una materia se cerró
    And otra comisión abierta de esa materia
    When se anota en la comisión abierta
    Then queda inscripto en ella
    And conserva su inscripción en la cerrada

  @backend
  Scenario: Volver a una comisión que había dejado
    Given un estudiante que dejó una comisión que sigue abierta
    When se vuelve a anotar en ella
    Then se reactiva su inscripción, sin crear otra

  @backend
  Scenario: Dos pedidos a la vez en dos comisiones de la misma materia
    Given un estudiante sin inscripciones
    And dos comisiones abiertas de la misma materia
    When pide anotarse en las dos al mismo tiempo
    Then uno de los pedidos se acepta y el otro se rechaza
    And queda con una sola inscripción activa

  @backend
  Scenario Outline: Comisiones en las que no se puede anotar
    Given un estudiante sin inscripciones
    And una comisión <situación>
    When intenta anotarse en ella llamando a la API
    Then se rechaza como regla incumplida
    And no se crea ninguna inscripción

    Examples:
      | situación                      |
      | cerrada                        |
      | dada de baja                   |
      | de una materia dada de baja    |
      | sin ningún docente asignado    |

  @backend
  Scenario: Comisión que no existe
    Given un estudiante sin inscripciones
    When intenta anotarse en una comisión que no existe
    Then recibe que la comisión no existe

  @backend
  Scenario: Solo me puedo anotar yo
    Given dos estudiantes sin inscripciones y una comisión ofrecida
    When el primero se anota mandando en el pedido el identificador del segundo
    Then queda inscripto el primero
    And el segundo sigue sin inscripciones

  # --- Permisos ---

  @backend
  Scenario Outline: Solo un estudiante consulta y se anota
    Given <quién>
    When intenta <acción>
    Then recibe <respuesta>

    Examples:
      | quién              | acción                  | respuesta |
      | un docente         | consultar sus comisiones | 403      |
      | un docente         | anotarse en una comisión | 403      |
      | un administrador   | consultar sus comisiones | 403      |
      | un administrador   | anotarse en una comisión | 403      |
      | alguien sin sesión | consultar sus comisiones | 401      |
      | alguien sin sesión | anotarse en una comisión | 401      |
