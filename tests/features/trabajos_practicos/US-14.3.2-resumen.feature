@US-14.3.2
Feature: Resumen de la comisión, PDF y aviso al cerrar (US-14.3.2)
  Como docente de una comisión
  Quiero ver todas las notas juntas, descargarlas y saber qué falta antes de cerrar la comisión
  Para entregar las notas finales sin olvidarme de ningún grupo

  Background:
    Given una comisión con dos grupos, y el Grupo 1 con una entrega cerrada con 7,00

  @backend @happy-path
  Scenario: El resumen muestra solo las notas cerradas
    When miro el resumen
    Then el Grupo 1 tiene 7,00, "alcanzado"
    And el Grupo 2 figura "sin_cerrar", sin nota
    And hay 1 entrega cerrada de 4, con promedio 7,00

  @backend @borde
  Scenario: Una entrega anulada no suma
    Given la entrega cerrada se anula
    When miro el resumen
    Then hay 0 entregas cerradas de 2, sin promedio

  @backend @happy-path
  Scenario: El PDF trae los mismos valores que la pantalla
    When miro el resumen
    And descargo el PDF
    Then el PDF dice lo mismo de cada grupo

  @backend @happy-path
  Scenario: Antes de cerrar la comisión se sabe qué falta, y se puede cerrar igual
    When pregunto qué falta
    Then faltan 2 grupos en "Propuesta", 1 en "Diseño" y 2 en "Nota final"
    And la comisión se puede cerrar

  @backend @borde
  Scenario: Con la comisión cerrada se sigue consultando
    Given la comisión está cerrada
    When miro el resumen
    And descargo el PDF
    Then el PDF dice lo mismo de cada grupo

  @backend @permisos
  Scenario Outline: Nadie más lo ve
    When <quien> pide el resumen
    Then recibe un 403

    Examples:
      | quien                        |
      | un estudiante del Grupo 1    |
      | un docente de otra comisión  |
