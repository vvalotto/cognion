# Transversal — CodeGuard

> `quality-agents` 0.4.0, análisis `full`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`codeguard-transversal.json`](../corridas/2026-12-08-78b9179/codeguard-transversal.json).

## Conclusión

**17 errores y 107 advertencias, y casi todo es ruido de la herramienta.** Quedan **dos hallazgos
menores**: líneas largas (`TRA-CG-01`) y una función con complejidad 14 (`TRA-CG-02`). No hay imports sin
uso, código repetido ni observaciones de tipos o de seguridad. El hallazgo mayor de
[`04-diseno.md`](04-diseno.md) no aparece acá.

En tres módulos Pylint superó el tiempo límite; se corrió a mano.

## Hallazgos clasificados

| Id | Qué informa | Cantidad | Clase | Motivo |
|---|---|---|---|---|
| TRA-CG-01 | Líneas de más de 100 caracteres | 8 | Menor | Real |
| TRA-CG-02 | `Settings._validar_entorno_estricto` con complejidad 14 | 1 | Menor | Real: una validación detrás de otra; se lee bien |
| TRA-CG-03 | Código muerto | 86 | Descartada | `vulture` corre archivo por archivo. Sobre todo `src/` quedan rutas, validadores y métodos que llaman las bibliotecas, y `desregistrar`, que usan los tests |
| TRA-CG-04 | «Could not extract pylint score» en `__init__.py` sin sentencias | 9 | Descartada | Pylint no puntúa un archivo sin sentencias |
| TRA-CG-05 | Pylint superó el tiempo límite | 3 | Descartada | Límite de la herramienta. Verificado a mano |
| TRA-CG-06 | Ortografía | 17 | Descartada | Son palabras en español; el diccionario es inglés |

## Resumen por chequeo

| Chequeo | Errores | Advertencias |
|---|---|---|
| PEP8 | 0 | 8 |
| Pylint | 10 | 0 |
| Complexity | 0 | 1 |
| Maintainability | 0 | 0 |
| Types | 0 | 0 |
| Security | 0 | 0 |
| UnusedImports | 2 | 0 |
| DeadCode | 5 | 81 |
| Spelling | 0 | 17 |
| **Total** | **17** | **107** |

## Por módulo

33 módulos: 23 con observaciones, 0 limpios y 10 `__init__.py` vacíos (afectados solo por `TRA-CG-04`).
`✓` aprobado · `E` errores · `A` advertencias · `·` el chequeo no informó ese módulo.

| Módulo | PEP8 | Pylint | Complexity | Maintainability | Types | Security | UnusedImports | DeadCode | Spelling |
|---|---|---|---|---|---|---|---|---|---|
| `app.py` | 3A | 1E | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `composicion/adaptadores.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A | ✓ |
| `composicion/conectar.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `servidor.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 2A |
| `settings.py` | 1A | ✓ | 1A | ✓ | ✓ | ✓ | 1E | 1E 21A | 4A |
| `shared/entities/errors.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7A | ✓ |
| `shared/entities/hora_argentina.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `shared/entities/jwt.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 7A | ✓ |
| `shared/entities/ports/jwt_issuer_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4E 3A | ✓ |
| `shared/entities/ports/reloj.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `shared/entities/tipo_perfil.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 4A | ✓ |
| `shared/frameworks/api/errores.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `shared/frameworks/conexiones.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `shared/frameworks/db.py` | 2A | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | 2A | 1A |
| `shared/frameworks/logging_config.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `shared/frameworks/pdf/documento.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7A | ✓ |
| `shared/frameworks/reloj.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `shared/frameworks/salud.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 2A |
| `shared/frameworks/security/jwt_pyjwt.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 1A |
| `shared/frameworks/smtp.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `shared/frameworks/version.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `shared/interface_adapters/security/get_current_user.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `shared/interface_adapters/security/require_rol.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |

Módulos limpios: ninguno.

## Detalle

### `app.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| 66 | PEP8 | advertencia | PEP8: E501 line too long (107 > 100 characters) |
| 74 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 76 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 98 | Spelling | advertencia | Spelling: 'mata' should be 'meta,' |
| 157 | DeadCode | advertencia | Dead code: function 'health' is never used (60% confidence) |
| 163 | DeadCode | advertencia | Dead code: function 'health_ready' is never used (60% confidence) |
| 165 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 167 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |

### `composicion/adaptadores.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 24 | DeadCode | advertencia | Dead code: class 'MateriasDesdeBanco' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: class 'EvaluacionesDesdeActividad' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'tiene_evaluaciones' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: class 'ComisionesDesdeIdentidad' is never used (60% confidence) |
| 67 | DeadCode | advertencia | Dead code: method 'listar_comisiones_por_materia' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: method 'listar_destinatarios' is never used (60% confidence) |

### `composicion/conectar.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: function 'conectar_contextos' is never used (60% confidence) |

### `servidor.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 77 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 87 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 107 | DeadCode | advertencia | Dead code: variable 'servidor' is never used (60% confidence) |

### `settings.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 20 | DeadCode | advertencia | Dead code: variable 'port' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: variable 'user' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'password' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'model_config' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: variable 'log_level' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: variable 'log_format' is never used (60% confidence) |
| 42 | PEP8 | advertencia | PEP8: E501 line too long (113 > 100 characters) |
| 44 | DeadCode | advertencia | Dead code: variable 'db_pool' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: variable 'db_pool_size' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: variable 'db_max_overflow' is never used (60% confidence) |
| 47 | DeadCode | advertencia | Dead code: variable 'db_pool_timeout' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: variable 'algorithm' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: variable 'access_token_expire_minutes' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: variable 'smtp_port' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: variable 'smtp_user' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: variable 'smtp_password' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: variable 'verificador_vencimientos_cadencia_segundos' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: variable 'verificador_vencimientos_umbral_inactividad_minutos' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'administrador_bloqueo_temporal_minutos' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: method '_rechazar_origen_comodin' is never used (60% confidence) |
| 65 | DeadCode | error | Dead code: variable 'cls' is never used (100% confidence) |
| 74 | DeadCode | advertencia | Dead code: method '_validar_entorno_estricto' is never used (60% confidence) |
| 75 | Complexity | advertencia | Complexity: Settings._validar_entorno_estricto has cyclomatic complexity 14 (grade C). Consider refactoring into smaller functions. |
| 90 | Spelling | advertencia | Spelling: 'caracteres' should be 'characters' |
| 91 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 99 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 118 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 137 | DeadCode | advertencia | Dead code: variable 'settings' is never used (60% confidence) |

### `shared/entities/errors.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: method 'detalle' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: class 'NoEncontrado' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: class 'NoAutorizado' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: class 'ReglaViolada' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: class 'Conflicto' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: class 'JWTInvalido' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: class 'JWTExpirado' is never used (60% confidence) |

### `shared/entities/hora_argentina.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: function 'hora_argentina' is never used (60% confidence) |

### `shared/entities/jwt.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'JWT' is never used (60% confidence) |
| 16 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 17 | DeadCode | advertencia | Dead code: variable 'rol' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: variable 'expira_en' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: class 'JWTPayload' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'rol' is never used (60% confidence) |

### `shared/entities/ports/jwt_issuer_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'JWTIssuerPort' is never used (60% confidence) |
| 15 | DeadCode | advertencia | Dead code: method 'emitir' is never used (60% confidence) |
| 16 | DeadCode | error | Dead code: variable 'nombre' is never used (100% confidence) |
| 16 | DeadCode | error | Dead code: variable 'rol' is never used (100% confidence) |
| 16 | DeadCode | error | Dead code: variable 'usuario_id' is never used (100% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'verificar' is never used (60% confidence) |
| 20 | DeadCode | error | Dead code: variable 'token' is never used (100% confidence) |

### `shared/entities/ports/reloj.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 9 | DeadCode | advertencia | Dead code: class 'Reloj' is never used (60% confidence) |
| 12 | DeadCode | advertencia | Dead code: method 'ahora' is never used (60% confidence) |

### `shared/entities/tipo_perfil.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 8 | DeadCode | advertencia | Dead code: class 'TipoPerfil' is never used (60% confidence) |
| 11 | DeadCode | advertencia | Dead code: variable 'ADMINISTRADOR' is never used (60% confidence) |
| 12 | DeadCode | advertencia | Dead code: variable 'DOCENTE' is never used (60% confidence) |
| 13 | DeadCode | advertencia | Dead code: variable 'ESTUDIANTE' is never used (60% confidence) |

### `shared/frameworks/api/errores.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 4 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 50 | DeadCode | advertencia | Dead code: function 'registrar_manejador' is never used (60% confidence) |

### `shared/frameworks/conexiones.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: class 'Conexion' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'registrar' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'desregistrar' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |

### `shared/frameworks/db.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 23 | DeadCode | advertencia | Dead code: class 'Base' is never used (60% confidence) |
| 32 | PEP8 | advertencia | PEP8: E501 line too long (106 > 100 characters) |
| 33 | PEP8 | advertencia | PEP8: E501 line too long (113 > 100 characters) |
| 96 | DeadCode | advertencia | Dead code: variable 'SessionDep' is never used (60% confidence) |
| 100 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |

### `shared/frameworks/logging_config.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 60 | DeadCode | advertencia | Dead code: method 'format' is never used (60% confidence) |
| 74 | Spelling | advertencia | Spelling: 'argumentos' should be 'arguments' |
| 111 | DeadCode | advertencia | Dead code: function 'configurar_logging' is never used (60% confidence) |

### `shared/frameworks/pdf/documento.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: variable 'AZUL' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'VERDE' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: variable 'ROJO' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: variable 'TEXTO' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: class 'DocumentoPdf' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'footer' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: function 'alto_de' is never used (60% confidence) |

### `shared/frameworks/reloj.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 10 | DeadCode | advertencia | Dead code: class 'RelojDelSistema' is never used (60% confidence) |
| 13 | DeadCode | advertencia | Dead code: method 'ahora' is never used (60% confidence) |

### `shared/frameworks/salud.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 4 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 44 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 65 | DeadCode | advertencia | Dead code: function 'comprobar_base' is never used (60% confidence) |

### `shared/frameworks/security/jwt_pyjwt.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: class 'PyJWTIssuer' is never used (60% confidence) |
| 18 | PEP8 | advertencia | PEP8: E501 line too long (102 > 100 characters) |
| 20 | DeadCode | advertencia | Dead code: method 'emitir' is never used (60% confidence) |
| 23 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |
| 37 | DeadCode | advertencia | Dead code: method 'verificar' is never used (60% confidence) |

### `shared/frameworks/smtp.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 101 | DeadCode | advertencia | Dead code: function 'enviar_email' is never used (60% confidence) |

### `shared/frameworks/version.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | PEP8 | advertencia | PEP8: E501 line too long (105 > 100 characters) |
| 15 | DeadCode | advertencia | Dead code: function 'obtener_version' is never used (60% confidence) |

### `shared/interface_adapters/security/get_current_user.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: function 'build_get_current_user' is never used (60% confidence) |
| 30 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |

### `shared/interface_adapters/security/require_rol.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: function 'require_rol' is never used (60% confidence) |
| 26 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
