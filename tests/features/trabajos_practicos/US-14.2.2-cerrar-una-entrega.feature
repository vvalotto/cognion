@US-14.2.2
Feature: Calcular, cerrar y reabrir la nota de una entrega (US-14.2.2)
  Como docente de un grupo
  Quiero ver la nota que resulta de todas las evaluaciones, cerrarla y reabrirla si hace falta
  Para publicarla recién cuando está revisada

  Background:
    Given el Grupo 1, que evaluamos Laura y yo, y el Grupo 2, que evalúa solo Laura
    And una entrega con los criterios "Cohesión" y "Acoplamiento"

  # --- A. Cálculo ---

  @backend @happy-path
  Scenario: La nota promedia a los docentes que confirmaron
    Given confirmé con "alcanzado, alcanzado"
    And Laura confirmó con "alcanzado, superado"
    When reviso al Grupo 1
    Then la nota es "7.75" y el nivel es "alcanzado"

  @backend @borde
  Scenario Outline: En el corte exacto, el nivel es el de arriba
    Given confirmé con "<valores>"
    When reviso al Grupo 1
    Then la nota es "<nota>" y el nivel es "<nivel>"

    Examples:
      | valores                 | nota | nivel     |
      | insuficiente, alcanzado | 5.50 | alcanzado |
      | alcanzado, superado     | 8.50 | superado  |

  # --- B. Cerrar ---

  @backend @happy-path
  Scenario: Cerrar aunque falte un docente
    Given confirmé con "alcanzado, superado"
    When reviso al Grupo 1
    Then falta confirmar "Laura"
    When cierro con la nota "8.50"
    Then la entrega está "cerrada", la cerré yo y la nota es "8.50"

  @backend @error
  Scenario: Sin confirmar la mía no veo la nota ni puedo cerrar
    Given Laura confirmó con "alcanzado, superado"
    When reviso al Grupo 1
    Then no veo ninguna nota, pero sí que Laura confirmó
    When cierro con la nota "8.50"
    Then recibo un 403 "falta_tu_evaluacion"

  @backend @error
  Scenario: No se cierra si la nota cambió mientras la revisaba
    Given confirmé con "alcanzado, alcanzado"
    And Laura confirmó con "alcanzado, alcanzado"
    When Laura corrige "Cohesión" a "superado"
    And cierro con la nota "7.00"
    Then recibo un 409 "nota_cambiada"
    And la entrega está en curso y la nota es "7.75"

  @backend @concurrencia
  Scenario: Dos cierres simultáneos dejan uno solo
    Given confirmé con "alcanzado, alcanzado"
    And Laura confirmó con "alcanzado, alcanzado"
    When Laura y yo cerramos a la vez con la nota "7.00"
    Then uno cierra y el otro recibe un 409
    And el historial tiene un solo cierre

  @backend @happy-path
  Scenario: Con la entrega cerrada ven las notas todos los docentes de la comisión
    Given Laura confirmó y cerró al Grupo 2
    When reviso al Grupo 2
    Then veo la nota "7.00" aunque no lo evalúo

  # --- C. Después del cierre ---

  @backend @error
  Scenario: Una entrega cerrada no se corrige ni cambia de docentes
    Given confirmé con "alcanzado, alcanzado"
    And cerré con la nota "7.00"
    When intento marcar, anotar, confirmar y cambiar los docentes de la entrega
    Then todo se rechaza con 409 "entrega_cerrada"

  @backend @happy-path
  Scenario: Reabrir para corregir y volver a cerrar
    Given confirmé con "alcanzado, alcanzado"
    And cerré con la nota "7.00"
    When Laura reabre la entrega
    And marco "Cohesión" como "superado"
    And cierro con la nota "8.50"
    Then el historial dice, en orden, qué hizo cada uno y con qué nota quedó

  @backend @error
  Scenario: No se reabre una entrega que no está cerrada
    Given confirmé con "alcanzado, alcanzado"
    When reabro la entrega
    Then recibo un 409 "entrega_no_cerrada"

  @backend @happy-path
  Scenario: Quien cambia de grupo conserva la nota que tuvo
    Given Carla también integra el Grupo 1
    And confirmé con "alcanzado, alcanzado"
    And cerré con la nota "7.00"
    When Carla pasa al Grupo 2, que Laura cierra con "superado"
    Then la nota que le cuenta a Carla es la del Grupo 1
    And la entrega del Grupo 1 sigue siendo de "Ana, Carla"

  # --- D. Permisos ---

  @backend @error
  Scenario: No se cierra un grupo que evalúan otros, ni con la entrega anulada o la comisión cerrada
    Given confirmé con "alcanzado, alcanzado"
    Then cerrar el Grupo 2 se rechaza con 403
    And cerrar con la entrega anulada se rechaza con 409
    And cerrar con la comisión cerrada se rechaza con 422

  @backend @seguridad
  Scenario: Un estudiante no revisa, no cierra y no reabre
    When un estudiante intenta revisar, cerrar y reabrir
    Then todas se rechazan con 403
