@US-MF-01
Feature: El docente importa preguntas al banco desde un archivo JSON (US-MF-01)
  Como docente de una materia
  Quiero cargar muchas preguntas de una vez desde un archivo, viendo antes qué se va a agregar
  Para armar el banco sin cargarlas una por una ni llevarme errores o repetidas

  Background:
    Given un docente con una comisión en la materia del banco

  @backend @happy-path
  Scenario: La vista previa de un archivo correcto no escribe
    Given un archivo con 3 preguntas nuevas
    When el docente pide la vista previa
    Then ve 3 preguntas a importar y 0 duplicadas
    And el banco no cambia

  @backend @happy-path
  Scenario: Importar guarda las preguntas con sus metadatos
    Given un archivo con una pregunta de opción múltiple y una de verdadero o falso
    When el docente importa el archivo
    Then el banco tiene esas 2 preguntas activas con sus metadatos
    And la respuesta informa 2 agregadas y 0 omitidas

  @backend @error
  Scenario: Los errores de varias preguntas se informan todos y nada se guarda
    Given un archivo con 2 preguntas inválidas y 1 válida
    When el docente pide la vista previa
    Then ve todos los errores con su posición y campo
    When el docente importa el archivo
    Then la importación se rechaza con 422
    And el banco no cambia

  @backend @error
  Scenario Outline: Un archivo que no cumple el formato se rechaza con un motivo
    Given un archivo <problema>
    When el docente pide la vista previa
    Then el archivo se rechaza por "<motivo>"

    Examples:
      | problema                          | motivo              |
      | con 201 preguntas                 | demasiadas          |
      | sin preguntas                     | sin_preguntas       |
      | sin version                       | version             |
      | con version 2                     | version             |
      | con un campo desconocido en la raíz | campo_desconocido |

  @backend @happy-path
  Scenario: Las duplicadas contra el banco y dentro del archivo se omiten
    Given el banco tiene una pregunta de opción múltiple
    And un archivo que la repite con otras mayúsculas, espacios y orden de opciones
    And que además trae dos veces una misma pregunta nueva
    When el docente importa el archivo
    Then la respuesta informa 1 agregadas y 2 omitidas

  @backend @happy-path
  Scenario: Mismo enunciado con otras opciones no es duplicada
    Given el banco tiene una pregunta de opción múltiple
    And un archivo con el mismo enunciado y distintas opciones
    When el docente importa el archivo
    Then la respuesta informa 1 agregadas y 0 omitidas

  @backend @happy-path
  Scenario: Una pregunta dada de baja no cuenta como duplicada
    Given el banco tiene una pregunta dada de baja
    And un archivo que la repite
    When el docente importa el archivo
    Then la respuesta informa 1 agregadas y 0 omitidas

  @backend @happy-path
  Scenario: Importar un archivo con todas duplicadas no guarda nada ni es un error
    Given el banco tiene una pregunta de opción múltiple
    And un archivo que solo trae esa pregunta
    When el docente importa el archivo
    Then la respuesta informa 0 agregadas y 1 omitidas
    And el banco no cambia

  @backend @happy-path
  Scenario: La vista previa avisa las unidades y temas nuevos
    Given un archivo con un tema que el banco no usa
    When el docente pide la vista previa
    Then ve avisado ese par de unidad y tema
    And puede importar el archivo

  @backend @error
  Scenario: Un docente sin la materia no puede importar
    Given un docente sin comisiones en la materia del banco
    And un archivo con 3 preguntas nuevas
    When el docente pide la vista previa
    Then se rechaza con 403
    When el docente importa el archivo
    Then se rechaza con 403
    And el banco no cambia
