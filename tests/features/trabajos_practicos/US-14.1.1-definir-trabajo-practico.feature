@US-14.1.1
Feature: Definir el trabajo práctico, sus entregas y sus rúbricas (US-14.1.1)
  Como docente
  Quiero definir el trabajo práctico de mi materia, con sus entregas y rúbricas, o copiar uno anterior
  Para evaluar a todos los grupos con los mismos criterios

  # --- A. Definir ---

  @backend @happy-path
  Scenario: Definir un trabajo práctico con tres entregas
    Given una comisión mía sin trabajo práctico
    When lo defino con tres entregas
    Then veo las tres entregas en orden, con sus criterios
    And los pesos son 70, 20 y 10

  @backend @error
  Scenario: Los pesos tienen que sumar 100
    Given un trabajo práctico en mi comisión
    When cambio los pesos a 60, 20 y 10
    Then recibo un error 422
    And los pesos son 70, 20 y 10

  @backend @error
  Scenario: Una entrega sin criterios se rechaza
    Given un trabajo práctico en mi comisión
    When agrego una entrega sin criterios
    Then recibo un error 422

  @backend @error
  Scenario: La rúbrica fija no se cambia
    Given un trabajo práctico en mi comisión
    And la rúbrica de su primera entrega quedó fija
    When cambio un criterio de la primera entrega
    Then recibo un error 409 con el código "rubrica_fija"

  # --- B. Varias comisiones ---

  @backend
  Scenario: La rúbrica es la misma para todas las comisiones
    Given un trabajo práctico aplicado a dos comisiones
    When cambio un criterio de la primera entrega
    Then en las dos comisiones se ve el criterio nuevo

  @backend
  Scenario: Anular una entrega en una sola comisión
    Given un trabajo práctico aplicado a dos comisiones
    When anulo la primera entrega en una comisión
    Then en esa comisión figura anulada y en la otra sigue vigente

  @backend @error
  Scenario: Una entrega no se anula dos veces
    Given un trabajo práctico aplicado a dos comisiones
    When anulo la primera entrega en una comisión
    And la vuelvo a anular en la misma comisión
    Then recibo un error 409

  @backend
  Scenario: Copiar un trabajo de otra cursada
    Given un trabajo práctico de otra cursada con las rúbricas fijas y una entrega anulada
    When lo copio a una comisión nueva
    Then la copia se puede editar y no tiene entregas anuladas
    And el original no cambia

  @backend @error
  Scenario Outline: No se aplica a una comisión que no corresponde
    Given un trabajo práctico en mi comisión
    When lo aplico a una comisión <estado>
    Then recibo un error <codigo>

    Examples:
      | estado             | codigo |
      | de otra materia    | 422    |
      | cerrada            | 422    |
      | deshabilitada      | 422    |
      | que ya tiene uno   | 409    |
      | de otro docente    | 403    |
      | inexistente        | 404    |

  @backend
  Scenario: Dos definiciones simultáneas para la misma comisión
    Given una comisión mía sin trabajo práctico
    When llegan a la vez dos pedidos para definirlo
    Then se acepta uno solo y el otro recibe un error 409

  # --- C. Quién puede ---

  @backend @error
  Scenario Outline: Quien no es docente de la materia no entra
    Given un trabajo práctico en mi comisión
    When <quien> pide el trabajo práctico
    Then recibo un error 403

    Examples:
      | quien                               |
      | un docente sin comisiones en ella   |
      | un estudiante                       |
      | un administrador                    |

  # --- D. Eliminaciones ---

  @backend
  Scenario: Eliminar una comisión con trabajo práctico la deshabilita
    Given un trabajo práctico en mi comisión
    When el administrador elimina la comisión
    Then la comisión queda deshabilitada y el trabajo se conserva

  @backend
  Scenario: Eliminar una materia con trabajo práctico la deshabilita
    Given un trabajo práctico en mi comisión
    When el administrador elimina la materia
    Then la materia queda deshabilitada y el trabajo se conserva
