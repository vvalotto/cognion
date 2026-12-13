@US-RT-08
Feature: Sesión de cuentas dadas de baja y alcance de cada docente (US-RT-08)
  Como administrador
  Quiero que dar de baja una cuenta le corte la sesión al instante y que un docente solo vea lo de sus comisiones
  Para sacar a alguien del sistema sin esperar 8 horas y no exponer evaluaciones ajenas

  @backend @happy-path
  Scenario: Una cuenta dada de baja pierde la sesión en el siguiente pedido
    Given un docente con la sesión abierta
    When el administrador da de baja su cuenta
    Then su siguiente pedido con el mismo token responde 401

  @backend
  Scenario: Una cuenta dada de baja no entra al canal en vivo
    Given un docente con token vigente y la cuenta dada de baja
    When intenta conectarse al canal de una sesión de su comisión
    Then se rechaza la conexión

  @backend
  Scenario: Un bloqueo temporal no corta la sesión abierta
    Given un docente con la sesión abierta y la cuenta bloqueada por intentos fallidos
    When pide algo con el mismo token
    Then el pedido se atiende

  @backend
  Scenario: Un docente ajeno no ve la revisión de un estudiante
    Given un docente sin asignación a la comisión del estudiante
    When pide la revisión de su evaluación
    Then responde 403

  @backend
  Scenario: Un docente ajeno no lista las sesiones de otra comisión
    Given un docente sin asignación a una comisión
    When lista las sesiones en vivo de esa comisión
    Then responde 403

  @backend
  Scenario: Un docente sin identificador no esquiva la comprobación
    Given un caso de uso de actividades que recibe a un docente sin identificador
    When se lo ejecuta
    Then se rechaza y solo el administrador queda sin filtro
