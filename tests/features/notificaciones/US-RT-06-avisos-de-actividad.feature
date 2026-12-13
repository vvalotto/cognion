@US-RT-06
Feature: Avisos de actividad: destinatarios, fallas y redacción (US-RT-06)
  Como docente
  Quiero que un problema al avisar nunca haga fallar crear, cerrar o eliminar una actividad
  Para no repetir una operación ya hecha y para que el estudiante entienda cuándo abre

  # --- A. Destinatarios ---

  @backend @happy-path
  Scenario: Una cuenta deshabilitada no recibe el aviso
    Given una comisión con dos estudiantes, uno con la cuenta deshabilitada
    When se avisa la apertura de una actividad de esa comisión
    Then el correo llega solo al estudiante habilitado

  @backend
  Scenario: Los tres avisos resuelven igual los destinatarios
    Given una materia con una comisión y sin comisiones indicadas
    When se avisa apertura, cierre y eliminación
    Then los tres llegan a los estudiantes de esa comisión

  @backend
  Scenario: Materia sin comisiones
    Given una materia sin comisiones y sin comisiones indicadas
    When se avisa cualquiera de los tres
    Then no se envía nada

  # --- B. Fallas ---

  @backend
  Scenario: Falla la consulta de destinatarios
    Given una consulta de destinatarios que lanza un error
    When se avisa el cierre de una actividad
    Then el aviso no lanza y deja un warning en el log

  @backend
  Scenario: Falla la consulta de comisiones de la materia
    Given una consulta de comisiones que lanza un error
    When se avisa la eliminación de una actividad
    Then el aviso no lanza y deja un warning en el log

  @backend
  Scenario: Un envío que falla no corta a los demás
    Given dos destinatarios y un envío que falla para el primero
    When se avisa la apertura
    Then el segundo recibe el correo

  # --- C. Redacción ---

  @backend
  Scenario: Fechas en hora de Argentina
    Given una actividad que abre a las 17:00 UTC y cierra a las 20:00 UTC
    When se avisa la apertura
    Then el correo dice apertura 14:00 y cierre 17:00 en el formato dd/mm/aaaa hh:mm

  @backend
  Scenario: Actividad que abre más adelante
    Given una actividad cuya apertura es futura
    When se avisa la apertura
    Then el asunto dice programada y el texto dice cuándo abre y que todavía no se puede rendir

  @backend
  Scenario: Actividad que ya abrió
    Given una actividad cuya apertura ya pasó
    When se avisa la apertura
    Then el asunto dice disponible y el texto dice Se abrió
