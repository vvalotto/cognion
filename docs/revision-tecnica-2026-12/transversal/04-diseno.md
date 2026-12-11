# Transversal — Revisión de diseño

> Commit `78b9179`, 2026-12-08. Alcance: `src/shared/`, `src/composicion/`, `src/app.py`, `src/servidor.py`, `src/settings.py`.

## Conclusión

La parte transversal está bien armada: los contextos dependen de `shared` y no al revés, hay un solo
lugar que conecta los contextos, un solo manejador de errores, una transacción por request y los tokens
salen enmascarados en los registros de la aplicación. **Ningún hallazgo crítico.** El que pesa es que
**desactivar una cuenta no la saca del sistema**: su token sigue sirviendo hasta que vence.

## Hallazgos

| Id | Clase | Hallazgo | Cómo se verificó |
|---|---|---|---|
| `TRA-DI-01` | **Mayor** | Desactivar una cuenta no corta la sesión abierta | Reproducido |
| `TRA-DI-02` | Menor | «Error controlado» se decide por el nombre del módulo, no por la clase | Lectura |
| `TRA-DI-03` | Menor | Con `LOG_FORMAT=json` y `EMAIL_MODO=consola` el link de recuperación sale enmascarado y no se puede usar | Reproducido |
| `TRA-DI-04` | Menor | Faltan las cabeceras `Strict-Transport-Security` y `X-Content-Type-Options` | Lectura; no verificado en un servidor |
| `TRA-DI-05` | Descartada | La instalación en servidor arranca por defecto con `ENTORNO=local` y `EMAIL_MODO=consola` | Documentado a propósito (`INSTALACION.md` §3.3) |

### TRA-DI-01 — Desactivar una cuenta no corta la sesión abierta

Verificar un token comprueba firma y vencimiento, no la cuenta (`jwt_pyjwt.py`, `get_current_user`).

```
baja de la cuenta de un docente por el administrador: 200
volver a ingresar:                                    403
con el token anterior: listar actividades 200 · crear una actividad 201
```

Dura hasta 8 horas (`ACCESS_TOKEN_EXPIRE_MINUTES`). Importa porque cualquiera puede registrarse como
docente (`ADR-020`) y la baja es la herramienta del administrador para sacarlo. Por la misma razón, un
cambio o reseteo de contraseña no invalida los tokens ya emitidos (por lectura; no se reprodujo).

`ADR-013` decidió no tener lista de tokens revocados y aceptó que un token robado vale 8 horas, pero no
dice que la baja de una cuenta no es inmediata.

**Mientras tanto:** si hace falta cortar el acceso ya, cambiar `SECRET_KEY` y reiniciar (cierra la sesión
de todos).

### TRA-DI-02 — «Error controlado» por nombre de módulo

`es_error_controlado` confirma la transacción si la clase está en un módulo `*.entities.errors`. La
enmienda de `ADR-028` dice que desde `US-12.2.2` es toda subclase de `ErrorDeDominio`. La diferencia es
hoy teórica: la única subclase definida fuera (`RespuestaNoCorregible`, en `banco_preguntas/publico.py`)
la captura su consumidor antes de llegar a la unidad de trabajo. Una futura que no se capture revertiría
lo escrito.

### TRA-DI-03 — El link de recuperación enmascarado en formato JSON

El formateador JSON enmascara el mensaje entero, incluido el cuerpo del correo de modo consola:
`.../recuperar-password/***`. En formato texto se lee, que es lo que la guía indica hacer.

### TRA-DI-04 — Cabeceras de seguridad

La aplicación manda `Content-Security-Policy` y el `Caddyfile` no agrega ninguna otra.

## Verificado y sin hallazgo

- Registros: el token del canal en vivo (`?token=***`), el de invitación y el de registro salen
  enmascarados. El `Caddyfile` no activa registro de accesos.
- Repositorio: solo están versionados los `.env` de ejemplo.
- El verificador de vencimientos toma un bloqueo de PostgreSQL y no corre dos veces a la vez.
- `/api/health/ready` no muestra credenciales.
- `/api/openapi.json` queda publicado a propósito (`servidor.py`).
- Configuración: ninguna capa interna lee `settings`.

El envío de correo sin tiempo máximo ya está en `NOT-DI-02`.

Reproducción: [`transversal.py.txt`](../corridas/2026-12-08-78b9179/reproducciones/transversal.py.txt).
