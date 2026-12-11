# Plan de Implementación — US-RT-04

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/correctiva-rt/US-RT-04.md` · **Issue:** #769

## Diseño

**A. Intentos fallidos atómicos** (`IDE-PR-01`)
- `UsuarioRepositoryPort` gana `incrementar_intentos_login(usuario_id) -> int` e
  `incrementar_intentos_password(usuario_id) -> int`. El adaptador SQL ejecuta
  `UPDATE usuario SET contador = contador + 1 WHERE id = … RETURNING contador`: la fila queda bloqueada hasta el
  fin del request, así que los pedidos en paralelo se serializan y cada uno ve el valor ya confirmado del anterior.
- `IniciarSesionUseCase` y `CambiarPasswordUseCase` toman el valor devuelto, lo ponen en la entidad y deciden el
  bloqueo con él (en lugar de `+= 1` sobre una lectura previa). `Usuario.registrar_fallo_cambio_password(conteo)`
  recibe el conteo; la regla del umbral queda en la entidad.
- Test de ráfaga: 30 pedidos simultáneos contra la API y la base reales.

**B. Contraseña de hasta 72 bytes** (`IDE-PR-02`)
- `PasswordDemasiadoLarga(ReglaViolada)` (422) y chequeo en `Usuario.validar_password_nueva`
  (`len(password.encode()) > 72`), que ya usan alta, autoregistros, cambio, reseteo y recuperación.
- `BcryptPasswordHasher.verificar` devuelve `False` si la clave supera 72 bytes (en vez de dejar que `bcrypt`
  lance): el ingreso responde 401 y cuenta como intento fallido. No cambia el esquema de hash.

**C. Correo** (`IDE-PR-06`)
- Objeto de valor `Email` en `entities/email.py` (recorta, minúsculas, formato, ≤ 255) y `EmailInvalido(ReglaViolada)`.
- `Usuario.crear`, `crear_estudiante` y `editar_datos` normalizan con él; `obtener_por_email`/`existe_email` del
  adaptador comparan en minúsculas (defensa para llamadores que no pasen por la entidad).
- Esquemas: nombre ≤ 200 y correo ≤ 255 también al editar la cuenta.
- Migración Alembic: busca colisiones `lower(email)`; si hay, lanza error listando las cuentas y no cambia nada;
  si no, `UPDATE … SET email = lower(email)` y `CHECK (email = lower(email))` (`usuario_email_minusculas`). Bajada:
  quita la restricción.

**D. SMTP con tiempo límite** (`NOT-PR-01`)
- `settings.smtp_timeout_segundos: int = 10` (`SMTP_TIMEOUT_SEGUNDOS`); `CuentaSmtp` lo lleva y
  `smtplib.SMTP(host, port, timeout=…)`.
- Test contra un socket que acepta y no contesta, con un tiempo límite corto.

## Tareas

| # | Tarea | Capa | Estimado |
|---|---|---|---|
| t1 | `Email` + `EmailInvalido`; `Usuario` y repositorio normalizan | entities / frameworks | 40 min |
| t2 | `PasswordDemasiadoLarga` y `verificar` con más de 72 bytes | entities / frameworks | 25 min |
| t3 | Contadores atómicos: puerto, adaptador, `iniciar_sesion`, `cambiar_password`, entidad, fakes | entities / use_cases / frameworks | 60 min |
| t4 | Largos máximos en los esquemas | frameworks | 10 min |
| t5 | Migración a minúsculas con detección de colisiones | frameworks | 40 min |
| t6 | Tiempo límite SMTP y variable de entorno | shared / settings | 25 min |
| t7 | Tests unitarios, de integración (ráfagas, migración, SMTP) y pasos BDD | tests | 120 min |
| t8 | Gates, documentación, reporte | — | 60 min |

## Cuidados

- `iniciar_sesion` y `cambiar_password` están cerca del umbral de CBO (`max_cbo = 12`): no sumar dependencias; la
  regla va a la entidad.
- La migración no se puede probar con datos reales: se prueba con datos sembrados con colisión y sin ella.
- Ajustar los fakes de `tests/unit/inc1/_fakes.py` al tocar el puerto.
- Si cambia la API (esquemas con `max_length`), regenerar `tests/unit/inc12/golden/openapi.json` y correr `npm run tipos`.
