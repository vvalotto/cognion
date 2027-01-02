@US-14.3.3
Feature: El estudiante ve las notas de su grupo (US-14.3.3)
  Como estudiante
  Quiero ver la nota de mi grupo en cada entrega y mi nota final
  Para saber cómo vengo y qué mejorar

  Background:
    Given soy Ana, del Grupo 1, y los docentes confirmaron un 7,00 en "Diseño"

  @backend @happy-path
  Scenario: Con la entrega cerrada veo la nota y la de cada criterio
    Given la entrega está cerrada
    When miro mi trabajo
    Then "Diseño" está "cerrada" con 7.00
    And veo la nota de sus 2 criterios

  @backend @borde
  Scenario: Confirmada y sin cerrar, no veo ninguna nota
    When miro mi trabajo
    Then "Diseño" está "sin_nota" y sin nota

  @backend @borde
  Scenario: Reabierta, deja de contar
    Given la entrega está cerrada
    And la reabren
    When miro mi trabajo
    Then "Diseño" está "en_revision" y sin nota
    And no tengo promedio

  @backend @permisos
  Scenario: Cambiar la dirección no muestra un trabajo ajeno
    When pido el trabajo de otra comisión
    Then recibo un 404

  @backend @happy-path
  Scenario: Con dos materias puedo elegir cuál ver
    Given curso otra materia con trabajo práctico
    When pido mis trabajos
    Then recibo 2
