@US-ADJ-70
Feature: El servidor no publica páginas rotas y una opción fuera de rango se rechaza (US-ADJ-70)
  Como quien opera la aplicación
  Quiero que el servidor no publique páginas que no funcionan ni acepte respuestas imposibles
  Para que un error de uso se vea como tal y no como una falla del sistema

  @backend @error
  Scenario Outline: El servidor de despliegue no publica la documentación interactiva
    Given el servidor de despliegue
    When se pide <ruta>
    Then recibe 404

    Examples:
      | ruta                       |
      | /api/docs                  |
      | /api/redoc                 |
      | /api/docs/oauth2-redirect  |

  @backend @happy-path
  Scenario Outline: El resto de la API sigue disponible
    Given el servidor de despliegue
    When se pide <ruta>
    Then recibe 200

    Examples:
      | ruta              |
      | /api/health       |
      | /api/openapi.json |

  @backend @error
  Scenario: Sesión en vivo rechaza un índice imposible
    Given una sesión en vivo con las opciones de una pregunta de opción múltiple a la vista
    When el estudiante responde con un índice de opción de 51 cifras
    Then recibe 422
    And la respuesta no se registra
    And el histograma y su puntaje no cambian

  @backend @error
  Scenario: Período abierto rechaza un índice sobre la cota
    Given una evaluación en curso cuya pregunta actual es de opción múltiple
    When el estudiante responde con el índice de opción 1000
    Then recibe 422
    And la respuesta no se registra
    And sus intentos disponibles no cambian

  @backend @happy-path
  Scenario: Una opción que ya no existe se registra como incorrecta
    Given una evaluación en curso cuya pregunta actual es de opción múltiple
    When el estudiante responde con el índice de opción 999
    Then la respuesta se registra como incorrecta
