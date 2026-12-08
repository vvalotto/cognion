@US-MF-03
Feature: El estudiante exporta a PDF su evaluación (US-MF-03)
  Como estudiante
  Quiero descargar en PDF mi evaluación de una actividad de período abierto
  Para tener una constancia de lo que respondí y de mi resultado

  Background:
    Given un estudiante de una comisión con una actividad de período abierto de 3 preguntas

  @backend @happy-path
  Scenario: Descargar la constancia de una evaluación finalizada
    Given el estudiante finalizó su evaluación con 2 respuestas correctas y 1 incorrecta
    When pide la constancia
    Then recibe un PDF
    And el documento trae sus datos, la materia, la comisión, el título y la fecha de finalización
    And el documento dice "2 de 3 correctas"
    And el documento trae el identificador de la evaluación

  @backend @happy-path
  Scenario: La respuesta correcta solo se imprime si falló
    Given el estudiante finalizó su evaluación con una acertada, una errada y una sin responder
    When pide la constancia
    Then la pregunta acertada no muestra la respuesta correcta
    And la pregunta errada muestra la respuesta correcta
    And la pregunta sin responder dice "Sin responder" y muestra la respuesta correcta

  @backend @edge-case
  Scenario: Evaluación finalizada por vencimiento
    Given la evaluación del estudiante finalizó porque venció la actividad
    When pide la constancia
    Then recibe un PDF

  @backend @error
  Scenario Outline: Una evaluación sin finalizar no genera constancia
    Given la evaluación del estudiante está <estado>
    When pide la constancia
    Then se rechaza con 422

    Examples:
      | estado      |
      | en curso    |
      | suspendida  |

  @backend @error
  Scenario: La evaluación de otro estudiante no existe
    Given otro estudiante finalizó su evaluación
    When el estudiante pide la constancia de esa evaluación
    Then responde que no existe

  @backend @error
  Scenario: Una evaluación inexistente no existe
    When el estudiante pide la constancia de una evaluación que no existe
    Then responde que no existe

  @backend @error
  Scenario: El docente no exporta
    Given el estudiante finalizó su evaluación con 2 respuestas correctas y 1 incorrecta
    When un docente pide la constancia
    Then se rechaza con 403

  @backend @edge-case
  Scenario: Caracteres especiales en los enunciados
    Given el estudiante finalizó una evaluación cuyo enunciado lleva tildes, ñ, comillas tipográficas y "≥"
    When pide la constancia
    Then recibe un PDF
    And el documento muestra esos caracteres

  @backend @edge-case
  Scenario: Nombre del archivo
    Given el estudiante finalizó su evaluación de la actividad "Autoevaluación: Unidad 1 (Ñandú)"
    When pide la constancia
    Then el archivo se llama "evaluacion-autoevaluacion-unidad-1-nandu.pdf"

  @backend @edge-case
  Scenario: Una evaluación larga
    Given una actividad de 50 preguntas con la evaluación finalizada
    When pide la constancia
    Then recibe un PDF de más de una página

  @frontend @happy-path
  Scenario: Descargar desde la revisión
    Given la revisión de una evaluación finalizada
    When el estudiante toca "Descargar PDF"
    Then se descarga el archivo y se avisa

  @frontend @error
  Scenario: Falla la descarga
    Given la revisión de una evaluación finalizada
    When el estudiante toca "Descargar PDF" y el servidor falla
    Then se muestra "No pudimos preparar el PDF" y el botón queda habilitado para reintentar

  @frontend @edge-case
  Scenario: Mientras se prepara
    Given la revisión de una evaluación finalizada
    When el estudiante toca "Descargar PDF"
    Then el botón queda deshabilitado con "Preparando PDF…" hasta que responde el servidor

  @frontend @edge-case
  Scenario: El docente no ve el botón
    Given la revisión de un estudiante vista por el docente
    Then no hay botón "Descargar PDF"
