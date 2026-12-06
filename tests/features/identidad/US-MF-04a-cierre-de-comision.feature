@US-MF-04a
Feature: El docente cierra y reabre una comisión (US-MF-04a)
  Como docente asignado a una comisión
  Quiero cerrarla cuando sus estudiantes terminaron de cursar, y poder reabrirla si hace falta
  Para que no se creen ni inicien más actividades en ella y quede lista para el reporte final

  Background:
    Given una comisión con un docente asignado y un estudiante inscripto

  @backend @happy-path
  Scenario: Cerrar una comisión
    Given la comisión no tiene trabajo en curso
    When el docente asignado la cierra
    Then la comisión queda cerrada con el nombre del docente y la fecha
    And el estudiante no puede iniciar una evaluación ni unirse a una sesión en vivo

  @backend @edge-case
  Scenario: No se cierra con trabajo en curso
    Given el estudiante tiene una evaluación suspendida
    When el docente asignado intenta cerrar la comisión
    Then se rechaza con 422
    And se informa cuántas evaluaciones y cuántas sesiones en vivo están en curso

  @backend @edge-case
  Scenario: No se cierra con una sesión en vivo en espera
    Given la comisión tiene una sesión en vivo en espera
    When el docente asignado intenta cerrar la comisión
    Then se rechaza con 422
    And se informa que hay una sesión en vivo en curso

  @backend @edge-case
  Scenario: Docente no asignado
    Given un docente que no está asignado a la comisión
    When intenta cerrarla o reabrirla
    Then se rechaza con 403

  @backend @edge-case
  Scenario: El administrador no cierra
    Given un administrador
    When intenta cerrar la comisión
    Then se rechaza con 403

  @backend @happy-path
  Scenario: Reabrir una comisión
    Given la comisión está cerrada
    When el docente asignado la reabre
    Then el estudiante puede volver a iniciar evaluaciones
    And queda registrado quién y cuándo la reabrió

  @backend @edge-case
  Scenario: Cerrar o reabrir dos veces
    Given la comisión está cerrada
    When se vuelve a cerrar
    Then se rechaza con 409
    And al reabrirla dos veces, la segunda se rechaza con 409

  @backend @edge-case
  Scenario: Crear una actividad para una comisión cerrada
    Given la comisión está cerrada
    When el docente crea una actividad que la indica entre sus comisiones
    Then se rechaza con 422

  @backend @edge-case
  Scenario: Actividad de toda la materia
    Given la comisión está cerrada y hay otra comisión abierta de la misma materia
    When el docente crea una actividad sin comisiones indicadas
    Then la actividad se crea
    And el estudiante de la comisión cerrada no puede iniciarla
    And el estudiante de la comisión abierta sí puede

  @backend @edge-case
  Scenario: Sesión en vivo en una comisión cerrada
    Given la comisión está cerrada
    When el docente crea o inicia una sesión en vivo para ella, o un estudiante intenta unirse
    Then se rechaza con 422

  @backend @edge-case
  Scenario: El estudiante conserva sus resultados
    Given el estudiante finalizó una evaluación y la comisión está cerrada
    When abre la revisión o descarga la constancia
    Then los ve y los descarga

  @backend @edge-case
  Scenario: Avisos
    Given la comisión está cerrada
    When se crea una actividad de toda la materia
    Then los estudiantes de la comisión cerrada no figuran entre los destinatarios del aviso

  @backend @edge-case
  Scenario: Link de invitación grupal
    Given la comisión está cerrada
    When el docente intenta generar un link de invitación grupal
    Then se rechaza con 422

  @backend @edge-case
  Scenario: Comisión deshabilitada
    Given la comisión está cerrada y deshabilitada
    When un docente intenta reabrirla
    Then se rechaza con 422 hasta que se active

  @frontend @happy-path
  Scenario: El docente cierra y reabre desde la pantalla
    Given el docente en el detalle de una comisión abierta
    When pulsa «Cerrar comisión» y confirma
    Then ve la etiqueta «Cerrada» con quién y cuándo
    And puede reabrirla con su confirmación

  @frontend @edge-case
  Scenario: Aviso de trabajo en curso
    Given el servidor rechaza el cierre porque hay trabajo en curso
    When el docente confirma el cierre
    Then ve cuántas evaluaciones y sesiones están en curso

  @frontend @edge-case
  Scenario: El estudiante de una comisión cerrada
    Given un estudiante de una comisión cerrada
    When abre sus actividades
    Then ve el aviso «Tu comisión está cerrada»
    And «Iniciar» y «Unirme» están deshabilitados
    And conserva «Ver revisión» y la descarga del PDF

  @backend @edge-case
  Scenario: Invitación individual y autorregistro
    Given la comisión está cerrada
    When el docente genera una invitación individual, o un estudiante se autorregistra en ella
    Then se rechaza con 422
