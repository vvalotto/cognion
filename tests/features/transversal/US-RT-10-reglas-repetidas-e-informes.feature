@US-RT-10
Feature: Consistencia de reglas repetidas y criterio de los informes (US-RT-10)
  Como docente
  Quiero que una materia dada de baja no admita contenido nuevo y que los informes cuenten lo no respondido como la nota final
  Para no cargar cosas en una materia cerrada ni ver sin dificultades a quien dejó casi todo en blanco

  @backend @happy-path
  Scenario: No se carga una pregunta en una materia dada de baja
    Given una materia dada de baja con su banco
    When un docente asignado carga una pregunta
    Then responde 422 y no se crea nada

  @backend
  Scenario: No se importan preguntas a una materia dada de baja
    Given una materia dada de baja con su banco
    When un docente asignado importa un archivo de preguntas
    Then responde 422 y no se crea nada

  @backend
  Scenario: No se crea una comisión ni una actividad en una materia dada de baja
    Given una materia dada de baja
    When se intenta crear una comisión, una actividad o una sesión en vivo
    Then cada una responde 422

  @backend
  Scenario: Una materia dada de baja se sigue consultando
    Given una materia dada de baja con preguntas y comisiones
    When un docente asignado consulta su banco y sus comisiones
    Then recibe los datos

  @backend
  Scenario: Un docente sin identificador no esquiva la autorización de materia
    Given un caso de uso de preguntas que recibe a un docente sin identificador
    When se lo ejecuta
    Then se rechaza

  @backend
  Scenario: Un docente ajeno a la comisión no la ve ni lista sus estudiantes
    Given un docente sin asignación a una comisión
    When pide la comisión o sus estudiantes
    Then responde 403 y el administrador sí los ve

  @backend
  Scenario: El informe cuenta lo no respondido como incorrecto
    Given un estudiante que respondió bien 1 de 3 preguntas de una actividad finalizada
    When el docente pide el desempeño de la comisión
    Then el porcentaje es 33,33 y no 100

  @backend
  Scenario: Los informes y la nota final dicen lo mismo
    Given una evaluación finalizada con preguntas sin responder
    When se piden el desempeño, la tasa de error por tema y el ranking de falladas
    Then las preguntas sin responder figuran como incorrectas
