# Reporte — US-RT-04: Ingreso, correo de la cuenta y envío SMTP

**Hallazgos:** revisión técnica 2026-12 (`IDE-DI-01`, `IDE-DI-04`, `IDE-DI-07`, `IDE-DI-08`, `NOT-DI-02`) · **Issue:** #769 · **Spec:** `docs/specs/correctiva-rt/US-RT-04.md` · **Fecha:** 2026-12-11

## Qué cambió

- **Intentos fallidos atómicos:** `incrementar_intentos_login` y `incrementar_intentos_password` suman con `UPDATE … RETURNING`; el bloqueo lo decide el total devuelto. La regla del umbral de ingreso pasó a `bloqueo_cuenta`.
- **Contraseña de hasta 72 bytes:** `PasswordDemasiadoLarga` (422) en todos los caminos de alta, cambio y recuperación; `verificar` devuelve `False` con más de 72 bytes (401, no 500).
- **Correo:** `normalizar_email` (minúsculas, formato, ≤ 255) en `Usuario.crear`, `crear_estudiante` y `editar_datos`; búsquedas en minúsculas; nombre ≤ 200 y correo ≤ 255 al editar (OpenAPI regenerado, sin cambio en los tipos TS).
- **Migración `c4d6f8b0a2e5`:** pasa los correos a minúsculas y agrega `usuario_email_minusculas`; si dos cuentas chocan, aborta sin cambiar nada y las lista. Repetible; la bajada quita la restricción.
- **SMTP:** `SMTP_TIMEOUT_SEGUNDOS` (10 s por defecto) en `smtplib.SMTP(..., timeout=…)`.

## Desvíos respecto de la spec y el plan

1. Bajo ráfaga el contador no queda en exactamente 30: los pedidos que llegan con la cuenta ya bloqueada se rechazan sin contar. Se ajustaron la spec y los escenarios («cuenta todos los intentos que se procesaron»).
2. `Email` quedó como función `normalizar_email` y no como clase.
3. La regla de login salió de `Usuario` (WMC pasaba el umbral) a `bloqueo_cuenta`; el fallo de `CambiarPassword` se extrajo a `_registrar_fallo_y_rechazar` (LongMethod) y la guarda de «escribe y levanta» lo declara con ese nombre, sin crecer.
4. Se actualizaron tests previos al cambio de firma de `registrar_fallo_cambio_password` y al `timeout` de las llamadas SMTP.

## Tests

Unitarios 2109, integración y BDD de identidad 163 (más los 12 escenarios nuevos), corrida combinada 3604 pasaron. Cobertura 96,88 %. La ráfaga se reprodujo contra el código viejo (cuenta sin bloquear, clave correcta entra) y falla; con el cambio pasa.

## Pendiente

- **La migración no se probó con datos reales** de un servidor: al actualizar, correr `cognion.sh migrar`; si hay correos que chocan, aborta y los lista.
- No cambia ninguna pantalla: sin verificación en navegador.
- Se valida al cerrar `BL-021`.
