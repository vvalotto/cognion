# US-RT-04: Ingreso, correo de la cuenta y envío SMTP

**Estado**: `Aprobada` (Víctor, 2026-12-11)
**Iteración / Sprint**: Iteración correctiva — Revisión técnica, historia 4 de 4
**Tipo**: `fix` (backend; sin pantallas nuevas)
**Bounded Context**: `Identidad` (ingreso, contraseña, correo) y `shared` (envío SMTP)
**Agregados afectados**: `Usuario`
**Hallazgos**: `IDE-DI-01` (crítica), `IDE-DI-04`, `IDE-DI-07`, `IDE-DI-08` de Identidad y `NOT-DI-02` (crítica) de Notificaciones, de la [revisión técnica](../../revision-tecnica-2026-12/aplicacion/resumen-y-plan-consolidado.md)
**Pasos del plan**: `IDE-PR-01`, `IDE-PR-02`, `IDE-PR-06`, `NOT-PR-01`
**Issue**: [#769](https://github.com/vvalotto/cognion/issues/769)

---

## Fuente de verdad UX

No cambia ninguna pantalla: los rechazos nuevos (contraseña demasiado larga, correo inválido) llegan por el mismo canal de error que ya muestran los formularios (`PasswordDemasiadoCorta`, `EmailYaRegistrado`). No aplica el gate de UX.

---

## Descripción (lenguaje de negocio)

Como **responsable del sistema**,
quiero **que el bloqueo por intentos fallidos funcione aunque lleguen muchos pedidos a la vez, que las contraseñas y los correos se validen con mensajes claros, y que un servidor de correo que no responde no cuelgue la aplicación**,
para **que nadie pueda probar contraseñas sin límite, que nadie reciba un error 500 por escribir una frase larga, que Ana@x.com y ana@x.com sean la misma cuenta y que enviar un aviso nunca deje esperando al docente**.

---

## Especificación del comportamiento

### A. Los intentos fallidos se cuentan de forma atómica (`IDE-PR-01`)

- Registrar un intento fallido de ingreso (y de cambio de contraseña) incrementa el contador **en la base, en una sola sentencia** (`UPDATE … SET contador = contador + 1 … RETURNING`), y quien decide el bloqueo es el valor devuelto, no una lectura anterior.
- 30 contraseñas erróneas simultáneas dejan el contador en la cantidad de intentos que se procesaron (los que llegan cuando la cuenta ya está bloqueada se rechazan sin contar; antes quedaba en 1) y la cuenta bloqueada. Un ingreso posterior con la contraseña correcta se rechaza por cuenta bloqueada.
- Si una cuenta sigue bloqueada, no se consumen más intentos (sin cambios). El resto del comportamiento de bloqueo (temporal, último administrador, avisos) no cambia.

### B. Contraseña de hasta 72 bytes (`IDE-PR-02`)

- Una contraseña nueva de más de 72 bytes (UTF-8) se rechaza con **422** `PasswordDemasiadoLarga` («La contraseña no puede superar los 72 bytes (unos 72 caracteres, menos si lleva tildes o símbolos).»), en el alta, el autoregistro, el cambio, el reseteo y la recuperación (todos pasan por `Usuario.validar_password_nueva`).
- Ingresar con una contraseña de más de 72 bytes responde **401** (credenciales inválidas, cuenta como intento fallido) en lugar de 500. Las contraseñas ya guardadas no se tocan.

### C. El correo se valida y se guarda en minúsculas (`IDE-PR-06`)

- Un objeto de valor `Email` recorta espacios, pasa a minúsculas y valida el formato (`algo@dominio.tld`, sin espacios, hasta 255 caracteres). Se aplica al crear (`Usuario.crear`, `crear_estudiante`) y editar (`editar_datos`) una cuenta y al buscar por correo (ingreso, alta, recuperación, existencia). Un correo inválido se rechaza con **422** `EmailInvalido`.
- Ana@x.com y ana@x.com son la misma cuenta: el ingreso con mayúsculas funciona y el alta de la segunda se rechaza como `EmailYaRegistrado`.
- Los esquemas de la API ponen largos máximos: nombre hasta 200 y correo hasta 255 también al editar una cuenta (hoy un nombre de 300 caracteres da 500).
- **Migración de datos:** pasa a minúsculas los correos existentes. **Antes** busca correos que colisionen al pasar a minúsculas; si hay, **aborta sin cambiar nada** y lista las cuentas en conflicto para resolverlas a mano. Al terminar agrega la restricción `usuario_email_minusculas` (`email = lower(email)`); la bajada la quita (los correos quedan en minúsculas).

### D. El envío SMTP tiene tiempo límite (`NOT-PR-01`)

- `smtplib.SMTP(...)` se abre con `timeout`, configurable con `SMTP_TIMEOUT_SEGUNDOS` (por defecto 10). Contra un servidor que acepta la conexión y no responde, el envío falla con `TimeoutError` dentro del tiempo límite y los llamadores (que ya capturan fallas de envío) siguen.

---

## Criterios de aceptación

```gherkin
Escenario: Ráfaga de contraseñas erróneas
  Dado un docente con cuenta
  Cuando llegan 30 intentos de ingreso con contraseña errónea a la vez
  Entonces el contador cuenta todos los intentos que se procesaron (no queda en 1) y la cuenta bloqueada

Escenario: Ingreso correcto después de la ráfaga
  Dado una cuenta bloqueada por una ráfaga de intentos
  Cuando se ingresa con la contraseña correcta
  Entonces se rechaza por cuenta bloqueada

Escenario: Ráfaga de contraseñas actuales erróneas al cambiar la contraseña
  Dado un docente con sesión iniciada
  Cuando llegan 30 cambios de contraseña con la actual errónea a la vez
  Entonces el contador de cambio cuenta todos los intentos que se procesaron y la cuenta bloqueada

Escenario: Contraseña de más de 72 bytes al registrarse
  Dado un alta con una contraseña de 84 caracteres
  Cuando se envía
  Entonces responde 422 con el mensaje del máximo y no crea la cuenta

Escenario: Ingreso con una contraseña de más de 72 bytes
  Dado una cuenta existente
  Cuando se ingresa con una contraseña de 84 caracteres
  Entonces responde 401 y cuenta como intento fallido

Escenario: Correo con mayúsculas
  Dado una cuenta con correo ana@x.com
  Cuando se ingresa con Ana@X.com y la contraseña correcta
  Entonces el ingreso es exitoso

Escenario: Correo repetido en mayúsculas
  Dado una cuenta con correo ana@x.com
  Cuando se da de alta otra con Ana@x.com
  Entonces responde que el correo ya está registrado

Escenario: Correo sin arroba
  Dado un alta con el correo "ana.x.com"
  Cuando se envía
  Entonces responde 422 y no crea la cuenta

Escenario: Nombre demasiado largo al editar una cuenta
  Dado una cuenta existente
  Cuando se edita con un nombre de 300 caracteres
  Entonces responde 422 y no 500

Escenario: Migración a minúsculas
  Dado cuentas con correos con mayúsculas y sin colisiones
  Cuando corre la migración
  Entonces todos los correos quedan en minúsculas

Escenario: Migración con correos que colisionan
  Dado dos cuentas Ana@x.com y ana@x.com
  Cuando corre la migración
  Entonces aborta, no cambia nada y lista las dos cuentas

Escenario: Envío contra un servidor que no responde
  Dado un servidor que acepta la conexión y no contesta
  Cuando se envía un correo
  Entonces falla dentro del tiempo límite configurado
```

---

## Fuera de alcance

- Las demás menores de Identidad (`IDE-DI-02`, `03`, `05`, `06`, `09`, `10` y siguientes) y de Notificaciones (`NOT-PR-02` a `05`): otras historias o sin planificar.
- Cambiar el esquema de hash o preprocesar las contraseñas (decidido: rechazar con mensaje, 2026-12-11).
- Fusionar o resolver automáticamente cuentas con correos que colisionan: se resuelven a mano.
- Normalizar el correo del destinatario de una invitación (`email_destinatario`).

---

## Documentación a actualizar

- `docs/design/domain/BC-identidad-modelo.md`: `INV-ID-04` (correo en minúsculas), `INV-ID-10` (contador atómico), `INV-ID-11` (máximo de 72 bytes).
- `docs/traceability/matrix.md` y `CHANGELOG.md` (con aviso de la migración y del tiempo límite configurable).
- `docs/INSTALACION.md` (si lista las variables `SMTP_*`: agregar `SMTP_TIMEOUT_SEGUNDOS`).
