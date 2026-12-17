@US-13.2.1
Feature: Registro sin materia (US-13.2.1)
  Como estudiante
  Quiero registrarme sin elegir materia ni comisión
  Para crear mi cuenta primero y elegir después qué curso

  # --- A. Autoregistro ---

  @backend @happy-path
  Scenario: Registrarse con nombre, correo y contraseña
    Given un correo que no está registrado
    When una persona se registra como estudiante con su nombre, ese correo y una contraseña válida
    Then se crea su cuenta activa, sin ninguna inscripción
    And puede iniciar sesión con ese correo y esa contraseña

  @backend
  Scenario: Registrarse sin que exista ninguna materia
    Given un sistema sin materias ni comisiones
    When una persona se registra como estudiante con datos válidos
    Then se crea su cuenta

  @backend
  Scenario: Correo ya registrado
    Given una cuenta registrada con un correo
    When otra persona se registra como estudiante con ese correo
    Then el registro se rechaza porque el correo está en uso
    And no se crea una segunda cuenta

  @backend
  Scenario: Contraseña que no cumple las reglas
    Given un correo que no está registrado
    When una persona se registra como estudiante con una contraseña débil
    Then el registro se rechaza por la contraseña
    And no se crea ninguna cuenta con ese correo

  @backend
  Scenario: Un cliente viejo que todavía manda la comisión
    Given una comisión abierta
    When una persona se registra como estudiante mandando el identificador de esa comisión
    Then se crea su cuenta, sin ninguna inscripción
    And no figura entre los estudiantes de esa comisión

  @backend
  Scenario: Ya no hay lista pública de materias
    Given una materia con una comisión abierta
    When alguien sin sesión pide la lista de materias del autoregistro
    Then recibe que ese recurso no existe

  @backend
  Scenario: Ya no hay lista pública de comisiones
    Given una materia con una comisión abierta
    When alguien sin sesión pide las comisiones de esa materia para el autoregistro
    Then recibe que ese recurso no existe

  # --- B. Alta por el administrador ---

  @backend @happy-path
  Scenario: El administrador da de alta a un estudiante
    Given un administrador con sesión iniciada
    When crea una cuenta con perfil estudiante
    Then se crea la cuenta, sin ninguna inscripción
    And esa persona puede iniciar sesión como estudiante

  @backend
  Scenario: El administrador usa un correo ya registrado
    Given un administrador con sesión iniciada y una cuenta registrada con un correo
    When crea una cuenta con perfil estudiante y ese correo
    Then el alta se rechaza porque el correo está en uso

  @backend
  Scenario: El administrador usa una contraseña débil
    Given un administrador con sesión iniciada
    When crea una cuenta con perfil estudiante y una contraseña débil
    Then el alta se rechaza por la contraseña

  @backend
  Scenario Outline: Solo el administrador da de alta estudiantes
    Given un <rol> con sesión iniciada
    When intenta crear una cuenta con perfil estudiante
    Then el alta se rechaza por falta de permiso

    Examples:
      | rol        |
      | docente    |
      | estudiante |

  # --- C. Una cuenta sin inscripciones ---

  @backend
  Scenario: Sin inscripciones no tiene materias ni actividades
    Given un estudiante recién registrado
    And una actividad abierta dirigida a una comisión
    When lista sus materias y sus actividades
    Then recibe las dos listas vacías

  @backend
  Scenario: Sin inscripciones no puede rendir
    Given un estudiante recién registrado
    And una actividad abierta dirigida a una comisión
    When intenta iniciar esa actividad
    Then el inicio se rechaza porque no pertenece a la actividad

  @backend
  Scenario: Sin inscripciones no recibe avisos
    Given un estudiante recién registrado
    And otro estudiante inscripto en una comisión abierta
    When el docente crea una actividad para esa comisión
    Then el aviso le llega solo al estudiante inscripto

  # --- D. Lo que no cambia ---

  @backend
  Scenario: El link de invitación sigue inscribiendo
    Given un link de invitación vigente de una comisión abierta
    When una persona se registra con ese link
    Then queda inscripta en esa comisión
