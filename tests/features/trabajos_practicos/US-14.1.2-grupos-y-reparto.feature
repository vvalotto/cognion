@US-14.1.2
Feature: Armar los grupos y repartirlos entre los docentes (US-14.1.2)
  Como docente de una comisión
  Quiero armar los grupos y decir quién evalúa a cada uno
  Para que cada docente sepa qué grupos le tocan

  Background:
    Given un trabajo práctico en mi comisión con seis estudiantes

  # --- A. Armar y sumar ---

  @backend @happy-path
  Scenario: Armar un grupo deja a los demás sin grupo
    When armo un grupo con Ana, Bruno y Carla
    Then el "Grupo 1" lo integran Ana, Bruno y Carla
    And quedan sin grupo Diego, Elena y Fabio

  @backend @happy-path
  Scenario: Los grupos se numeran solos
    Given un grupo con Ana
    When armo un grupo con Bruno
    Then el "Grupo 2" lo integran Bruno

  @backend @happy-path
  Scenario: Sumar a alguien que quedó sin grupo
    Given un grupo con Ana
    When sumo a Bruno al grupo de Ana
    Then el "Grupo 1" lo integran Ana y Bruno

  @backend @error
  Scenario: Un estudiante está en un solo grupo
    Given un grupo con Ana y Bruno
    When armo un grupo con Bruno y Carla
    Then recibo un 409 "ya_tiene_grupo" que nombra a Bruno
    And quedan sin grupo Carla, Diego, Elena y Fabio

  @backend @error
  Scenario: Un grupo necesita estudiantes de la comisión
    When armo un grupo sin estudiantes
    Then la operación se rechaza con 422
    When armo un grupo con alguien que no está inscripto
    Then la operación se rechaza con 422

  @backend @concurrencia
  Scenario: Dos docentes ponen a la vez al mismo estudiante en grupos distintos
    When llegan a la vez dos pedidos para armar un grupo con Ana
    Then uno solo se acepta
    And Ana está en un solo grupo

  # --- B. Cambiar de grupo y bajas ---

  @backend @happy-path
  Scenario: Cambiar a un estudiante de grupo
    Given un grupo con Ana y Bruno
    And un grupo con Carla
    When paso a Bruno al grupo de Carla
    Then el "Grupo 1" lo integran Ana
    And el "Grupo 2" lo integran Bruno y Carla

  @backend @error
  Scenario: El único integrante no se cambia de grupo
    Given un grupo con Ana
    And un grupo con Carla
    When paso a Ana al grupo de Carla
    Then recibo un 409 "unico_integrante"

  @backend @error
  Scenario: Único integrante cuenta solo a los inscriptos
    Given un grupo con Ana y Bruno
    And un grupo con Carla
    And Ana dejó la comisión
    When paso a Bruno al grupo de Carla
    Then recibo un 409 "unico_integrante"

  @backend @happy-path
  Scenario: Quien deja la comisión sale de su grupo, y si vuelve, vuelve a su grupo
    Given un grupo con Ana y Bruno
    And Bruno dejó la comisión
    Then el "Grupo 1" lo integran Ana
    When Bruno vuelve a la comisión
    Then el "Grupo 1" lo integran Ana y Bruno

  # --- C. Docentes ---

  @backend @happy-path
  Scenario: El cambio en una entrega no toca las demás
    Given un grupo con Ana, evaluado por los dos docentes de la comisión
    When dejo solo a la otra docente en la primera entrega
    Then en la primera entrega evalúa solo la otra docente
    And en las demás evalúan los dos
    When quito el cambio de la primera entrega
    Then no hay cambios por entrega

  @backend @error
  Scenario Outline: Asignaciones que se rechazan
    Given un grupo con Ana
    When intento <asignacion>
    Then la operación se rechaza con <codigo>

    Examples:
      | asignacion                                       | codigo |
      | asignar a un docente de otra comisión            | 422    |
      | cambiar una entrega sin elegir docentes          | 422    |
      | cambiar los docentes de una entrega anulada      | 409    |
      | cambiar los docentes de una entrega inexistente  | 404    |

  @backend @happy-path
  Scenario: Cada cambio queda en el historial
    Given un grupo con Ana y Bruno
    And un grupo con Carla
    When sumo a Diego al grupo de Ana
    And paso a Bruno al grupo de Carla
    And asigno a los dos docentes al grupo de Ana
    Then el historial dice qué se hizo, quién y cuándo

  # --- D. Permisos y cierre ---

  @backend @error
  Scenario: Con la comisión cerrada se consulta pero no se cambia
    Given un grupo con Ana
    And mi comisión está cerrada
    When armo un grupo con Bruno
    Then la operación se rechaza con 422
    And el "Grupo 1" lo integran Ana

  @backend @error
  Scenario Outline: Solo los docentes de la comisión ven los grupos
    When <quien> pide los grupos
    Then la operación se rechaza con 403

    Examples:
      | quien                     |
      | un docente de otra comisión de la materia |
      | un estudiante             |

  # --- E. Eliminar cuentas ---

  @backend @happy-path
  Scenario Outline: Una cuenta que figura en un trabajo práctico se deshabilita
    Given un grupo con Ana, evaluado por los dos docentes de la comisión
    And <situacion>
    When el administrador elimina la cuenta de <persona>
    Then la cuenta queda deshabilitada

    Examples:
      | situacion                                  | persona         |
      | Ana dejó la comisión                       | Ana             |
      | la otra docente ya no está en la comisión  | la otra docente |

  @backend @happy-path
  Scenario: Una cuenta que no figura en ninguno se elimina
    When el administrador elimina la cuenta de Fabio
    Then la cuenta ya no existe
