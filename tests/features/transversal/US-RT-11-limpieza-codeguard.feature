@US-RT-11
Feature: Limpieza de hallazgos menores de CodeGuard (US-RT-11)
  Como responsable del sistema
  Quiero sacar el código sin uso, las líneas largas y las funciones más complejas de lo necesario
  Para que el código se lea mejor y los próximos cambios no tropiecen con ruido

  @backend @happy-path
  Scenario: Nada de lo borrado lo usaba alguien
    Given el código sin uso identificado en la revisión
    When se verifica el código de la aplicación
    Then no queda ninguna referencia a lo borrado

  @backend @happy-path
  Scenario: Ninguna línea de src supera los 100 caracteres
    Given el código de la aplicación
    When se mide la longitud de cada línea
    Then ninguna supera los 100 caracteres, salvo los imports de ruta larga y la descripción de la API

  @backend @happy-path
  Scenario: La longitud de línea queda vigilada
    Given la configuración de ruff
    When se lee qué reglas se aplican a src y a tests
    Then la longitud de línea se vigila en src y se exceptúan los tests y los scripts

  @backend @happy-path
  Scenario: Las dos funciones complejas bajan de 11
    Given la validación de la configuración y el listado de cuentas
    When se mide su complejidad ciclomática
    Then ninguna supera 10

  @backend @happy-path
  Scenario: El comportamiento no cambia
    Given la descripción de la API publicada antes de la limpieza
    When se la compara con la de la aplicación limpia
    Then es idéntica
