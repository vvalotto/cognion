@US-14.2.1
Feature: Evaluar una entrega desde el celular (US-14.2.1)
  Como docente
  Quiero marcar cada criterio con un toque mientras el grupo expone
  Para terminar la evaluación en el momento, sin planillas

  Background:
    Given el Grupo 1, que evaluamos Laura y yo, y el Grupo 2, que evalúa solo Laura
    And una entrega con los criterios "Cohesión" y "Acoplamiento"

  # --- A. Marcar ---

  @backend @happy-path
  Scenario: Lo marcado queda guardado
    When marco "Cohesión" como "alcanzado"
    And anoto "Muy buena defensa"
    Then al volver, "Cohesión" sigue en "alcanzado" y la observación es "Muy buena defensa"
    And "Acoplamiento" sigue sin marcar

  @backend @happy-path
  Scenario: Repetir un pedido no cambia nada
    When marco "Cohesión" como "superado"
    And marco "Cohesión" como "superado"
    Then al volver, "Cohesión" sigue en "superado" y la observación es ""

  @backend @concurrencia
  Scenario: Dos docentes marcan a la vez al mismo grupo
    When Laura y yo marcamos todos los criterios a la vez
    Then quedan guardados los valores de los dos

  # --- B. Confirmar ---

  @backend @error
  Scenario: No se confirma con criterios sin marcar
    When marco "Cohesión" como "alcanzado"
    And confirmo mi evaluación
    Then recibo un 422 "criterios_sin_marcar" que dice que falta "Acoplamiento"

  @backend @happy-path
  Scenario: Antes de confirmar solo sé quiénes confirmaron
    Given Laura confirmó su evaluación con la observación "Secreto de Laura"
    When consulto la evaluación, el tablero y los grupos
    Then figura que Laura confirmó
    And ninguna respuesta trae sus valores, su observación ni su nota

  @backend @happy-path
  Scenario: Con una evaluación confirmada no se suman estudiantes
    Given confirmé mi evaluación
    When intento armar un grupo nuevo
    Then recibo un 409 "evaluacion_empezada"

  # --- C. La rúbrica ---

  @backend @error
  Scenario: La primera confirmación deja fija la rúbrica
    Given confirmé mi evaluación
    When edito la rúbrica de la entrega
    Then recibo un 409 "rubrica_fija"

  @backend @happy-path
  Scenario: Editar una rúbrica sin confirmar borra lo marcado
    Given marqué "Cohesión" como "alcanzado"
    When edito la rúbrica de la entrega
    Then mi evaluación no tiene criterios marcados

  @backend @error
  Scenario: Marcar un criterio que ya no existe
    Given alguien cambió la rúbrica mientras yo evaluaba
    When marco "Cohesión" como "alcanzado"
    Then recibo un 409 "rubrica_cambiada"

  @backend @concurrencia
  Scenario: Confirmar y editar la rúbrica a la vez
    Given marqué todos los criterios
    When confirmo y Laura edita la rúbrica a la vez
    Then uno gana y el otro recibe el error que corresponde

  # --- D. Corregir ---

  @backend @happy-path
  Scenario: Lo que corrijo después de confirmar queda en el historial
    Given confirmé mi evaluación con todo en "alcanzado"
    When marco "Cohesión" como "superado"
    Then el historial dice que pasó de "alcanzado" a "superado", quién y cuándo

  @backend @happy-path
  Scenario: Lo marcado antes de confirmar no genera historial
    When marco "Cohesión" como "alcanzado"
    And marco "Cohesión" como "superado"
    Then el historial de la entrega está vacío

  # --- E. Permisos ---

  @backend @error
  Scenario: Solo evalúa quien tiene asignado el grupo
    When intento marcar al Grupo 2
    Then la operación se rechaza con 403

  @backend @error
  Scenario: Un estudiante no entra a ninguna operación de evaluar
    When un estudiante intenta cada operación
    Then todas se rechazan con 403

  @backend @error
  Scenario Outline: Cuando no se puede evaluar
    Given <situacion>
    When marco "Cohesión" como "alcanzado"
    Then la operación se rechaza con <codigo>

    Examples:
      | situacion                                | codigo |
      | la entrega está anulada en mi comisión   | 409    |
      | mi comisión está cerrada                 | 422    |

  # --- F. El tablero ---

  @backend @happy-path
  Scenario: El tablero dice cómo va cada grupo para mí
    Then en el tablero el "Grupo 1" me toca y está "sin_empezar"
    And el "Grupo 2" no me toca y está "sin_evaluar"
    When marco "Cohesión" como "alcanzado"
    Then en el tablero el "Grupo 1" me toca y está "a_medias"
    When marco "Acoplamiento" como "alcanzado"
    And confirmo mi evaluación
    Then en el tablero el "Grupo 1" me toca y está "falta_otro_docente"
