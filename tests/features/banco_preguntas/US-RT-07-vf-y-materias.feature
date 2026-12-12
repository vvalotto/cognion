@US-RT-07
Feature: Edición de verdadero/falso y tests de materias (US-RT-07)
  Como docente
  Quiero que editar un verdadero/falso nunca cambie solo su respuesta correcta
  Para que corregir la redacción no invierta lo que cuenta como acierto

  # --- A. Editar un verdadero/falso exige la respuesta correcta ---

  @backend @happy-path
  Scenario: Editar el texto de un verdadero/falso sin mandar la respuesta
    Given una pregunta de verdadero/falso con respuesta correcta Verdadero
    When el docente la edita cambiando solo el texto y sin respuesta correcta
    Then responde 422 con el mensaje de la respuesta faltante y la pregunta no cambia

  @backend
  Scenario: Editar un verdadero/falso mandando la respuesta
    Given una pregunta de verdadero/falso con respuesta correcta Verdadero
    When el docente la edita cambiando el texto y mandando Verdadero
    Then se crea la versión nueva con Verdadero

  @backend
  Scenario: Cambiar la respuesta a Falso a propósito
    Given una pregunta de verdadero/falso con respuesta correcta Verdadero
    When el docente la edita mandando Falso
    Then se crea la versión nueva con Falso

  # --- B. Operaciones de materias ---

  @backend @happy-path
  Scenario: Renombrar una materia
    Given una materia existente
    When el administrador la renombra con un nombre libre
    Then el nombre queda guardado

  @backend
  Scenario: Renombrar con el nombre de otra materia
    Given dos materias
    When el administrador renombra una con el nombre de la otra
    Then responde 409 y el nombre no cambia

  @backend
  Scenario: Reactivar una materia deshabilitada
    Given una materia deshabilitada
    When el administrador la reactiva
    Then vuelve a aparecer en los listados

  @backend
  Scenario: Eliminar una materia sin datos
    Given una materia sin preguntas ni comisiones
    When el administrador la elimina
    Then responde 204 y la materia y su banco ya no existen

  @backend
  Scenario: Eliminar una materia con datos
    Given una materia con preguntas o con comisiones
    When el administrador la elimina
    Then queda deshabilitada y sus datos siguen ahí

  @backend
  Scenario: Un docente no administra materias
    Given un docente
    When intenta renombrar, reactivar o eliminar una materia
    Then responde 403
