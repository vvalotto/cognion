@US-RT-04
Feature: Ingreso, correo de la cuenta y envío SMTP (US-RT-04)
  Como responsable del sistema
  Quiero que el bloqueo por intentos funcione en paralelo, que contraseñas y correos se validen con mensajes claros y que el envío de correo tenga tiempo límite
  Para que nadie pruebe contraseñas sin límite, nadie reciba un 500 por una frase larga y un servidor mudo no cuelgue la aplicación

  # --- A. Intentos fallidos atómicos ---

  @backend @error-path
  Scenario: Ráfaga de contraseñas erróneas
    Given un docente con cuenta
    When llegan 30 intentos de ingreso con contraseña errónea a la vez
    Then el contador cuenta todos los intentos que se procesaron (no queda en 1) y la cuenta bloqueada

  @backend @error-path
  Scenario: Ingreso correcto después de la ráfaga
    Given una cuenta bloqueada por una ráfaga de intentos
    When se ingresa con la contraseña correcta
    Then se rechaza por cuenta bloqueada

  @backend @error-path
  Scenario: Ráfaga de contraseñas actuales erróneas al cambiar la contraseña
    Given un docente con sesión iniciada
    When llegan 30 cambios de contraseña con la actual errónea a la vez
    Then el contador de cambio cuenta todos los intentos que se procesaron y la cuenta bloqueada

  # --- B. Contraseña de hasta 72 bytes ---

  @backend @error-path
  Scenario: Contraseña de más de 72 bytes al registrarse
    Given un alta con una contraseña de 84 caracteres
    When se envía
    Then responde 422 con el mensaje del máximo y no crea la cuenta

  @backend @error-path
  Scenario: Ingreso con una contraseña de más de 72 bytes
    Given una cuenta existente
    When se ingresa con una contraseña de 84 caracteres
    Then responde 401 y cuenta como intento fallido

  # --- C. Correo ---

  @backend @happy-path
  Scenario: Correo con mayúsculas
    Given una cuenta con correo ana@x.com
    When se ingresa con Ana@X.com y la contraseña correcta
    Then el ingreso es exitoso

  @backend @error-path
  Scenario: Correo repetido en mayúsculas
    Given una cuenta con correo ana@x.com
    When se da de alta otra con Ana@x.com
    Then responde que el correo ya está registrado

  @backend @error-path
  Scenario: Correo sin arroba
    Given un alta con el correo "ana.x.com"
    When se envía
    Then responde 422 y no crea la cuenta

  @backend @error-path
  Scenario: Nombre demasiado largo al editar una cuenta
    Given una cuenta existente
    When se edita con un nombre de 300 caracteres
    Then responde 422 y no 500

  @backend @happy-path
  Scenario: Migración a minúsculas
    Given cuentas con correos con mayúsculas y sin colisiones
    When corre la migración
    Then todos los correos quedan en minúsculas

  @backend @error-path
  Scenario: Migración con correos que colisionan
    Given dos cuentas Ana@x.com y ana@x.com
    When corre la migración
    Then aborta, no cambia nada y lista las dos cuentas

  # --- D. SMTP ---

  @backend @error-path
  Scenario: Envío contra un servidor que no responde
    Given un servidor que acepta la conexión y no contesta
    When se envía un correo
    Then falla dentro del tiempo límite configurado
