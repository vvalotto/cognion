# 40 Preocupaciones transversales

> Vista contrastada con el código de la versión `1.2.0` (revisión técnica, 2026-12-08, commit `78b9179`). Plantilla: `_plantilla-vista.md`.

## Propósito
Reunir lo que atraviesa a todos los Bounded Contexts: seguridad, configuración, logging, salud, errores, persistencia y accesibilidad. Cada tema dice dónde vive y qué debe respetar quien toque el código.

## Interesados
**Mantenedor** (qué reglas comunes no romper), **instalador** (configuración, salud y registros) y **materia** (decisiones transversales en un monolito modular).

## Para leer esta vista
La mayoría de lo transversal vive en `src/shared/` (el único módulo que los BC pueden compartir; no importa de ningún BC, lo verifica `import-linter`) y en `src/settings.py`. Cada BC arma su cableado en su `frameworks/dependencies.py`.

## Alcance
Preocupaciones comunes de la aplicación. No incluye el despliegue (`60-deployment-view.md`) ni el flujo de desarrollo (`50-development-view.md`).

## Fuentes
`src/shared/`, `src/settings.py`, `src/app.py`, `ADR-007`, `009`, `010`, `011`, `013`, `014`, `017`, `018`, `019`, `docs/rf/RNF_v1.md`.

## Mapa de `shared/`

| Elemento | Qué hace | Dónde |
|---|---|---|
| JWT | Emisión y verificación (`PyJWT`, `HS256`) | `shared/entities/jwt.py`, `shared/frameworks/security/jwt_pyjwt.py` |
| Roles | `TipoPerfil` y el chequeo por rol | `shared/entities/tipo_perfil.py`, `shared/interface_adapters/security/` |
| Base de datos | `Base` declarativa, engine y sesión async | `shared/frameworks/db.py` |
| SMTP | Envío de correo con cuenta global o por materia | `shared/frameworks/smtp.py` |
| Logging | Formato, nivel y enmascarado de tokens | `shared/frameworks/logging_config.py` |
| Salud | Comprobación de la base | `shared/frameworks/salud.py` |
| Versión | Lee el archivo `VERSION` | `shared/frameworks/version.py` |
| Errores | Cinco categorías de error de dominio y su traducción a HTTP | `shared/entities/errors.py`, `shared/frameworks/api/errores.py` |
| Conexiones | Puertos que un contexto declara y otro cumple (`ADR-033`) | `shared/frameworks/conexiones.py`; se registran en `src/composicion/` |
| Reloj y hora | Puerto `Reloj` y formato de hora argentina | `shared/entities/ports/reloj.py`, `shared/frameworks/reloj.py`, `shared/entities/hora_argentina.py` |
| PDF | Base de los documentos (`ADR-037`) | `shared/frameworks/pdf/` |

## 1. Seguridad

**Autenticación.** Identidad emite un JWT (`HS256`, 8 horas por defecto desde `US-12.1.3` —eran 60 minutos y la sesión se cerraba en mitad de la clase—, **sin refresh**, `ADR-013`). El cliente lo manda en `Authorization: Bearer`. `get_current_user` responde `401` si falta o no es válido. El canal WebSocket lo recibe en `?token=` porque el navegador no permite fijar cabeceras en el handshake, y además exige pertenecer a la comisión de la sesión (`US-12.1.1`). Desde `US-12.1.2` la misma regla (`AutorizarAccesoSesionEnVivoUseCase`) protege `unirse`, `GET /sesiones-en-vivo/{id}` y su `/ranking`, con 403 si no se pertenece y 404 si la sesión no existe.

**Una baja no es inmediata.** Verificar un token no consulta la cuenta: desactivarla o cambiarle la contraseña impide volver a ingresar, pero el token ya emitido sirve hasta que vence (`TRA-DI-01`, sin resolver).

**Autorización (RBAC).** `require_rol([...])` compone sobre `get_current_user` y responde `403` si el rol no está permitido. Tres roles: administrador, docente y estudiante (`ADR-007`, `ADR-019`). Hay combinaciones listas para usar: `require_administrador`, `require_docente`, `require_estudiante` y `require_docente_o_administrador`. Además de la regla de rol, los casos de uso del docente verifican que esté **asignado a la comisión o a la materia** (`ComisionNoAutorizada`, `MateriaNoAutorizada`).

**Contraseñas.** Hash `bcrypt` (`ADR-014`) en un ejecutor propio, para no bloquear el event loop. Política: mínimo 12 caracteres con mayúscula, número y símbolo (`INV-ID-11`, validada en el dominio, no en la base).

**Contra adivinar contraseñas.** Bloqueo al 3.er fallo consecutivo y aviso "te queda 1 intento" tras el 2.º. Un login con email inexistente devuelve el mismo `401` que una contraseña incorrecta. La recuperación de contraseña nunca revela si el email existe.

**Secretos.** `SECRET_KEY` de al menos 32 caracteres y distinta del valor de ejemplo en los entornos `local`, `staging` y `produccion`; la aplicación no arranca si no. Los mensajes de error de configuración no incluyen el valor.

**CORS.** Se lista explícitamente en `CORS_ALLOWED_ORIGINS`; `*` está rechazado porque la API usa credenciales.

**Cabeceras.** `src/servidor.py` manda `Content-Security-Policy` (solo el propio origen) y no publica `/api/docs` ni `/api/redoc`.

**En el navegador.** La sesión (`token` y `rol`) se guarda en `localStorage` bajo `cognion.session` (`frontend/src/lib/session.ts`). Queda expuesta a cualquier script que corra en la página; se acepta para esta escala y no hay refresh token.

## 2. Configuración y entornos

Toda la configuración sale de variables de entorno (`.env`) leídas por `src/settings.py` (Pydantic). Las principales:

| Variable | Valor por defecto | Para qué |
|---|---|---|
| `ENTORNO` | `desarrollo` | `desarrollo`, `local`, `staging` o `produccion`; decide cuánto valida el arranque |
| `DATABASE_URL`, `SECRET_KEY` | sin valor | Obligatorias |
| `EMAIL_MODO` | `smtp` | `consola` deja el contenido de los correos (con sus links) en el log |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | `localhost`, `25` | Cuenta de correo global |
| `SMTP_CUENTAS_POR_MATERIA` | vacío | Cuenta propia por materia (`ADR-023`) |
| `LOG_LEVEL`, `LOG_FORMAT` | `INFO`, `texto` | `json` para un registro estructurado |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `480` | Duración del token (8 horas, `US-12.1.3`) |
| `ADMINISTRADOR_BLOQUEO_TEMPORAL_MINUTOS` | `15` | Bloqueo del último administrador |
| `VERIFICADOR_VENCIMIENTOS_CADENCIA_SEGUNDOS`, `…_UMBRAL_INACTIVIDAD_MINUTOS` | `120`, `15` | Tarea de vencimientos |
| `CORS_ALLOWED_ORIGINS`, `FRONTEND_URL` | `http://localhost:5173` | Orígenes y base de los links de los correos |

**Entornos.** `desarrollo` no valida nada extra. `local` (instalación en una máquina propia) valida solo el secreto. `staging` y `produccion` rechazan además SMTP local, el remitente de ejemplo, orígenes CORS de `localhost` y `EMAIL_MODO=consola`, y listan **todas** las violaciones juntas.

## 3. Logging

- Formato `texto` (por defecto) o `json` (`LOG_FORMAT`); nivel `LOG_LEVEL`. Los registros de la aplicación (`src.*`) salen por la salida de errores, junto con los de `uvicorn`.
- **Enmascarado de credenciales** (`US-ADJ-64`, `US-ADJ-68`): el log de acceso reemplaza por `***` el `token=` de una query (JWT del canal, invitación de `/registro`), el token de `/recuperar-password/<token>` y el de `/invitaciones/<token>`. También se enmascara en los tracebacks.
- Con `EMAIL_MODO=consola` los links de recuperación de contraseña quedan en el log; por eso no se permite en `staging` ni `produccion`. Con `LOG_FORMAT=json` salen enmascarados y no se pueden usar (`TRA-DI-03`).
- Los envíos de correo fallidos se registran con nivel `warning`, sin interrumpir la operación.

## 4. Salud y operación

| Ruta | Qué dice |
|---|---|
| `GET /api/health` | El proceso está vivo; devuelve `{"status": "ok", "version": "…"}` |
| `GET /api/health/ready` | Además comprueba la base (`SELECT 1`, tope de 2 segundos); `503` sin detalles ni credenciales si falla |

La composición del servidor usa `/api/health/ready` como `healthcheck` (la de GCP, `/api/health`). Con `ADR-010` como decisión base y `US-8.3.3` como ampliación.

## 5. Errores

- `401` credenciales ausentes o inválidas; `403` rol insuficiente o no asignado a la comisión o materia; `404` no existe; `409` conflicto (por ejemplo, email repetido); `422` datos inválidos.
- Los errores con motivo de negocio llevan `detail.codigo` (por ejemplo `invitacion_revocada`, `password_invalida`, `cuenta_bloqueada_temporal`) para que el frontend muestre un mensaje preciso.
- Los errores de dominio son excepciones de `entities/errors.py` de cada BC y heredan de una de cinco categorías de `shared/entities/errors.py` (`NoEncontrado` 404, `NoAutorizado` 403, `NoAutenticado` 401, `ReglaViolada` 422, `Conflicto` 409; `ADR-029`, `US-12.2.2`). Un único manejador (`shared/frameworks/api/errores.py`, registrado en `app.py`) los traduce a HTTP; los routers no traducen. Cuando el cuerpo es estructurado, la clase lo declara en `detalle()`. Quedan 4 traducciones locales (`raise HTTPException` en routers) donde la respuesta depende del endpoint; las fija una guarda y el contrato de `import-linter` «ADR-029» impide importar errores en los routers fuera de esas excepciones.

- **Presentación (`ADR-031`, `US-12.2.4`).** Los controllers reciben el resultado del caso de uso y devuelven un `dataclass` de salida, armado por funciones `presentar_*` de `interface_adapters/presenters/` (sin Pydantic ni FastAPI). El router declara el mismo `response_model` de siempre y devuelve lo que entrega el controller: FastAPI valida el `dataclass` contra el esquema. Un contrato de `import-linter` impide que `frameworks/api` importe entidades o puertos (permite los errores, la plomería de autenticación y tres enums de entrada), y una prueba compara los campos de cada salida con los de su esquema.

## 6. Persistencia

- Una sola base PostgreSQL, un solo `Base` y un solo engine (`ADR-017`) con pool de conexiones en ejecución y `NullPool` en los tests, que lo piden con `DB_POOL=nula` (`ADR-018`, enmendado en `US-12.2.5`); `max_connections=100` queda como margen. Un solo proceso (`IM-05`).
- Las migraciones son de Alembic (`migrations/versions/`, 23 en esta versión) y se aplican antes de arrancar; `alembic downgrade base` funciona.
- **Transacciones (`ADR-028`, `US-12.2.1`).** La transacción de un request la maneja una unidad de trabajo, la dependencia `SessionDep` de `shared/frameworks/db.py` (con `scope="function"`, obligatorio: con el alcance por defecto un `commit()` que falla llega después de que el cliente recibió el 200). Los repositorios de Identidad y Banco hacen `flush()` y no confirman: lo hace la unidad de trabajo al terminar bien o ante un **error controlado** (el resultado de una regla de negocio o de un control de seguridad, como el intento fallido de login que cuenta para el bloqueo de cuenta) y la revierte ante un **error no controlado** (una falla técnica: acceso a la base, pérdida de la conexión, un error del código). `es_error_controlado(exc)` decide: lo son un `HTTPException` menor a 500 y toda clase definida en un `entities/errors.py`. Fuera de un request (CLI, tests) se usa `unidad_de_trabajo()`. Con esto, una operación que escribe dos veces se confirma o se revierte entera.
- **Excepción: Actividad Evaluativa.** El event store conserva su `commit()` en `append`, porque el canal en vivo publica justo después de persistir; el evento y los read models se confirman juntos ahí. Un caso de uso que necesite escribir en dos streams a la vez no podría hacerlo de forma atómica (`DM-04`, limitación conocida; hoy ninguno lo necesita).
- **Un error controlado levantado entre dos escrituras dejaría media operación.** Hoy solo hay tres casos de uso que escriben y después levantan un error, y es intencional (`iniciar_sesion`, `cambiar_password` y `rechazar_si_bloqueada`); una guarda los fija.
- Fechas y horas se guardan con zona horaria (`DateTime(timezone=True)`, UTC) y el frontend las convierte a la hora local.
- En Actividad Evaluativa la hora de un hecho llega por el puerto `Reloj` (`shared/entities/ports/reloj.py`, `RelojDelSistema` en `shared/frameworks/`): las entidades no leen el reloj del sistema y los tests pueden fijarla (`US-12.3.2`).

## 7. Interfaz y accesibilidad

shadcn/ui sobre Tailwind (copiado al proyecto, no como dependencia opaca), nivel WCAG A como mínimo (`ADR-011`). La proyección en el aula exige un criterio de legibilidad propio (tamaño y contraste) que se resolvió en el diseño de UX (`docs/design/ux/`).

## 8. Versión

`VERSION` es la única fuente. Debe coincidir con `pyproject.toml`, `frontend/package.json` y `uv.lock`; `/api/health` la informa y el CD no publica un tag que no coincida.

## Decisiones reflejadas
`ADR-007`, `009`, `010`, `011`, `013`, `014`, `017`, `018`, `019`, `023`, `028`, `029`, `031`, `033`, `037`.

## Restricciones y calidad
- **Seguridad:** `RNF_v1.md`, escenario de control de acceso por rol.
- **Disponibilidad:** salud y readiness permiten al operador y al proxy detectar una aplicación caída o sin base.
- **Diagnóstico:** el escenario de diagnóstico post-incidente se apoya en logs estructurados con credenciales enmascaradas.

## Cómo verificar esta vista contra el código
- Configuración: `src/settings.py` (campos y validaciones por entorno).
- Seguridad: `src/shared/interface_adapters/security/` y las constantes `require_*` del `frameworks/dependencies.py` de cada contexto.
- Logging: `src/shared/frameworks/logging_config.py`.
- Salud: `src/app.py` (`/health`, `/health/ready`) y `src/shared/frameworks/salud.py`.

## Cuándo hay que actualizarla
Una variable de configuración, rol o regla de seguridad nueva; un cambio de formato de log o de las rutas de salud; o una decisión nueva que toque a varios BC.

## Sin verificar
- ⚠ El token en `localStorage` no se evaluó contra un modelo de amenazas; es una decisión de simplicidad, no una verificación.
- ⚠ No hay informe de accesibilidad: WCAG A es el objetivo declarado en `ADR-011`, no un resultado medido.
- ⚠ Los códigos `detail.codigo` listados son ejemplos verificados, no el catálogo completo.
