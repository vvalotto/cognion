@US-RT-02
Feature: Una actividad la rinden solo los estudiantes de sus comisiones (US-RT-02)
  Como docente
  Quiero asignar cada actividad a una o más de mis comisiones
  Para que solo sus estudiantes puedan verla y rendirla, y los resultados cuenten solo a quienes debían rendirla

  Background:
    Given un docente asignado a una materia con las comisiones A y B

  # --- A. La comisión es obligatoria al crear ---

  @backend @error-path
  Scenario: Crear sin comisiones
    When crea una actividad sin marcar ninguna comisión
    Then recibe 422 y no se crea la actividad

  @backend @error-path
  Scenario: Crear en una materia sin comisiones
    Given una materia sin comisiones
    When se intenta crear una actividad
    Then se rechaza y no se crea

  @backend @error-path
  Scenario: Crear con una comisión ajena o cerrada
    Given una comisión de otra materia, o cerrada
    When el docente la incluye al crear una actividad
    Then se rechaza, como hoy

  # --- B. Solo rinde quien es de una de sus comisiones ---

  @backend @error-path
  Scenario: Un estudiante de otra comisión no inicia
    Given una actividad de la comisión A
    When un estudiante de la comisión B la inicia
    Then recibe 403 y no se crea ninguna evaluación

  @backend @error-path
  Scenario: Un estudiante de otra materia no inicia
    Given una actividad de una materia
    When un estudiante de otra materia la inicia
    Then recibe 403 y no ve preguntas

  @backend @error-path
  Scenario: Un estudiante sin comisión no inicia
    Given un estudiante sin comisión
    When inicia cualquier actividad
    Then recibe 403

  @backend @happy-path
  Scenario: Un estudiante de la comisión inicia
    Given una actividad de las comisiones A y B
    When un estudiante de la comisión B la inicia
    Then se crea su evaluación

  @backend @error-path
  Scenario: Quien no corresponde no se entera del período
    Given una actividad cerrada de la comisión A
    When un estudiante de la comisión B la inicia
    Then recibe 403 y no «fuera de período»

  @backend @error-path
  Scenario: Retomar una evaluación de una actividad ajena
    Given un estudiante con una evaluación iniciada de una actividad que no es de su comisión
    When intenta retomarla
    Then recibe 403

  # --- C. Actividades ya creadas sin comisiones ---

  @backend @happy-path
  Scenario: Migración de actividades sin comisiones
    Given actividades creadas sin comisiones, de una materia con dos comisiones
    When se corre la migración
    Then cada una pasa a tener las dos comisiones y sigue siendo visible para sus estudiantes

  @backend @happy-path
  Scenario: La migración se puede repetir
    Given una migración ya corrida
    When se vuelve a correr
    Then no agrega eventos

  @backend @edge-case
  Scenario: Materia sin comisiones al migrar
    Given una actividad sin comisiones de una materia sin comisiones
    When se corre la migración
    Then se informa y la actividad queda sin comisiones

  # --- D. Una sola regla de visibilidad ---

  @backend @happy-path
  Scenario: Analytics usa la misma regla
    Given una actividad de la comisión A
    When se piden las actividades abiertas, el resultado final y la completitud de la comisión B
    Then la actividad no figura en ninguna

  # --- E. Pantalla ---

  @frontend @error-path
  Scenario: Formulario de nueva actividad
    Given el formulario con comisiones disponibles
    When no se marca ninguna
    Then no se puede guardar y se indica que hace falta una comisión
