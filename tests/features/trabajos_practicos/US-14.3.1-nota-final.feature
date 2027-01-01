@US-14.3.1
Feature: Evaluar la entrega final y cerrar la nota final (US-14.3.1)
  Como docente de un grupo
  Quiero cargar el oral de cada estudiante y el material del grupo, y que Cognión calcule la nota final
  Para cerrar la cursada sin hacer cuentas a mano

  Background:
    Given el Grupo 1, con Ana, que evaluamos Laura y yo
    And una sola entrega que cuenta

  # --- A. Cálculo ---

  @backend @happy-path
  Scenario: La nota final suma cada parte con su peso
    Given la entrega está cerrada con 7,75
    And el material es "superado"
    And le puse 8 al oral de Ana
    When miro la entrega final
    Then el total de Ana es "8.03", la nota es 8 y el nivel "alcanzado"

  @backend @borde
  Scenario Outline: El nivel se decide antes de redondear
    Given los pesos son <entregas>, <oral> y <material>
    And la entrega está cerrada con 7,00
    And el material es "superado"
    And le puse <puse> al oral de Ana
    When miro la entrega final
    Then el total de Ana es "<total>", la nota es <nota> y el nivel "<nivel>"

    Examples:
      | entregas | oral | material | puse | total | nota | nivel     |
      | 50       | 0    | 50       | 8    | 8.50  | 9    | superado  |
      | 51       | 0    | 49       | 8    | 8.47  | 8    | alcanzado |

  @backend @borde
  Scenario: Si falta el material, todos figuran pendientes y no hay una nota parcial
    Given la entrega está cerrada con 7,00
    And le puse 8 al oral de Ana
    When miro la entrega final
    Then a Ana le falta "el material" y no tiene nota

  @backend @happy-path
  Scenario: Un ausente al oral tiene 4 aunque falten entregas
    When marco que Ana no se presentó al oral
    Then la nota de Ana es 4, "insuficiente", sin cálculo
    When quito la ausencia de Ana
    Then a Ana le falta "cerrar «Diseño», el oral, el material" y no tiene nota

  @backend @borde
  Scenario: Quien cambió de grupo conserva la primera nota que se cerró con él
    Given la entrega está cerrada con 7,00
    And Ana pasó al Grupo 2, que después cerró la entrega con 10,00
    And Laura cargó el oral de Ana y el material en el Grupo 2
    Then las entregas de Ana en el Grupo 2 aportan "4.90"

  # --- B. Quién ve qué ---

  @backend @seguridad
  Scenario: El oral de Laura se ve después de poner el mío
    Given la entrega está cerrada con 7,00
    And el material es "superado"
    And Laura le puso 6 al oral de Ana
    When miro la entrega final
    Then sé que Laura puso su nota, pero no la veo ni veo el cálculo
    When le pongo 8 al oral de Ana
    Then veo que Laura puso 6 y la nota de Ana

  # --- C. Cerrar y reabrir ---

  @backend @error
  Scenario: Con alguien pendiente no se cierra
    Given le puse 8 al oral de Ana
    When cierro la nota final con 8 para Ana
    Then recibo un 409 "notas_pendientes"
    And dice que a "Ana" le falta "cerrar «Diseño», el material"

  @backend @error
  Scenario: No se cierra si una nota cambió mientras la revisaba
    Given está todo cargado y Ana tiene 8
    When Laura le pone 1 al oral de Ana
    And cierro la nota final con 8 para Ana
    Then recibo un 409 "nota_cambiada"

  @backend @happy-path
  Scenario: Cerrar, reabrir y volver a cerrar
    Given está todo cargado y Ana tiene 8
    When cierro la nota final con 8 para Ana
    Then la nota final está "cerrada" y la cerré yo
    When cambio el material a "insuficiente"
    Then recibo un 409 "nota_final_cerrada"
    When reabro la nota final
    Then la nota final está "reabierta"
    When cambio el material a "insuficiente"
    And cierro la nota final con 7 para Ana
    Then el historial guarda que la nota de Ana pasó de 8 a 7

  @backend @error
  Scenario Outline: Con la nota final cerrada no cambia nada que la afecte
    Given la nota final del Grupo 1 está cerrada
    When intento <cambio>
    Then recibo un 409 "nota_final_cerrada"
    And el mensaje nombra al "Grupo 1"

    Examples:
      | cambio                         |
      | cambiar los pesos              |
      | agregar una entrega            |
      | anular la entrega              |
      | pasar a Bruno al Grupo 1       |
      | reabrir la entrega del Grupo 1 |

  @backend @error
  Scenario: Con la comisión cerrada no se carga nada
    Given la comisión está cerrada
    When cambio el material a "superado"
    Then recibo un 422
