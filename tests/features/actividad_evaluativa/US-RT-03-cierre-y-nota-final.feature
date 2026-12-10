@US-RT-03
Feature: El cierre de una actividad no queda a medias y la nota final cuenta lo correcto (US-RT-03)
  Como docente
  Quiero que cerrar una actividad la cierre de verdad y que la nota final cuente solo actividades terminadas
  Para que nadie siga respondiendo una actividad cerrada ni tenga cero en una que todavía no pudo rendir

  Background:
    Given un docente asignado a una comisión con estudiantes

  # --- A. Una actividad cerrada no recibe respuestas ---

  @backend @error-path
  Scenario: Responder una actividad cerrada
    Given una evaluación en curso de una actividad que el docente cerró a mano
    When el estudiante responde una pregunta
    Then se rechaza como fuera de período y no se registra la respuesta

  @backend @error-path
  Scenario: Reanudar una actividad cerrada
    Given una evaluación suspendida de una actividad cerrada a mano
    When el estudiante intenta reanudarla
    Then se rechaza como fuera de período

  # --- B. El cierre no queda a medias y se puede repetir ---

  @backend @edge-case
  Scenario: Cierre con un choque de concurrencia
    Given una actividad con tres evaluaciones en curso y una de ellas choca al finalizarse
    When el docente la cierra
    Then el cierre responde bien y las otras dos quedan finalizadas

  @backend @edge-case
  Scenario: Repetir el cierre
    Given una actividad cerrada que dejó una evaluación sin finalizar
    When el docente vuelve a cerrarla
    Then responde bien, finaliza la que quedó, no agrega eventos y no vuelve a avisar por correo

  @backend @edge-case
  Scenario: El verificador termina lo que quedó
    Given una actividad cerrada a mano con una evaluación en curso
    When corre el verificador de vencimientos
    Then la evaluación queda finalizada

  @backend @edge-case
  Scenario: Un choque no corta el verificador
    Given dos evaluaciones en curso de actividades vencidas y la primera choca al finalizarse
    When corre el verificador de vencimientos
    Then la segunda queda finalizada y la primera se reintenta en la corrida siguiente

  # --- C. Qué actividades entran en la nota final ---

  @backend @happy-path
  Scenario: La nota no cuenta actividades sin terminar
    Given una actividad terminada en la que una estudiante sacó 10 y otra programada para el mes que viene
    When se calcula la vista previa
    Then la nota de la estudiante es 10, como si la programada no existiera

  @backend @edge-case
  Scenario: Una actividad abierta tampoco cuenta
    Given una actividad abierta que nadie inició
    When se calcula la vista previa
    Then no figura en el resultado

  # --- D. No se cierra una comisión con actividades sin terminar ---

  @backend @error-path
  Scenario: No se cierra con una actividad programada
    Given una comisión con una actividad programada
    When el docente intenta cerrar la comisión
    Then recibe 422 con una actividad y la comisión sigue abierta

  @backend @error-path
  Scenario: No se cierra con una actividad abierta
    Given una comisión con una actividad abierta
    When el docente intenta cerrar la comisión
    Then recibe 422 con una actividad y la comisión sigue abierta

  @backend @happy-path
  Scenario: Se cierra cuando todas terminaron
    Given una comisión cuyas actividades están cerradas, vencidas o eliminadas
    When el docente intenta cerrar la comisión
    Then la comisión se cierra y el resultado cuenta las cerradas y las vencidas

  @backend @edge-case
  Scenario: Una eliminada no bloquea ni cuenta
    Given una actividad programada que el docente eliminó
    When el docente intenta cerrar la comisión
    Then la comisión se cierra y la actividad no figura en el resultado

  # --- E. Pantallas ---

  @frontend @error-path
  Scenario: Aviso de cierre bloqueado
    Given el cierre rechazado por 2 actividades sin terminar
    When se muestra el aviso
    Then dice «2 actividades abiertas o programadas» con lo que se puede hacer

  @frontend @happy-path
  Scenario: Aviso de la vista previa
    Given la vista previa calculada
    When se muestra
    Then el aviso dice que solo cuentan las actividades terminadas
