# Notificaciones — CodeGuard

> `quality-agents` 0.4.0, análisis `full`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`codeguard-notificaciones.json`](../corridas/2026-12-08-78b9179/codeguard-notificaciones.json).

## Conclusión

**13 errores y 28 advertencias, y casi todo es ruido de la herramienta.** Queda **un hallazgo real
menor de código muerto** (`NOT-CG-01`) y **uno de formato** (`NOT-CG-02`). `mypy src/` no informa
errores en los 432 archivos y los 12 contratos de `import-linter` se cumplen.

## Hallazgos clasificados

| Id | Qué informa | Cantidad | Clase | Motivo |
|---|---|---|---|---|
| NOT-CG-01 | `get_canal_envio_port` y `get_comision_consulta_port` sin uso (`frameworks/dependencies.py:18` y `:23`) | 2 | Menor | Real: no los llama nadie, ni siquiera mirando todo `src/`. Ver `NOT-DI-05` |
| NOT-CG-02 | Línea de 103 caracteres (`frameworks/dependencies.py:24`) | 1 | Menor | Real; se va si se borra el archivo |
| NOT-CG-03 | Resto del código muerto (clases, métodos, parámetros de puertos) | 28 | Descartada | CodeGuard corre `vulture` archivo por archivo y no ve quién usa cada cosa. Sobre todo `src/` solo quedan los 2 de `NOT-CG-01` |
| NOT-CG-04 | «Could not extract pylint score» en `__init__.py` vacíos | 7 | Descartada | Pylint no puntúa un archivo sin sentencias; la herramienta lo informa como error |
| NOT-CG-05 | Pylint 6,67 en `canal_envio_port.py` | 1 | Descartada | Sale de `too-few-public-methods` (un puerto de un método es correcto) y de un `...` que sigue a un docstring |
| NOT-CG-06 | Ortografía: «implemente», «hace» | 2 | Descartada | Son palabras en español; el diccionario es inglés |

## Resumen por chequeo

| Chequeo | Errores | Advertencias |
|---|---|---|
| PEP8 | 0 | 1 |
| Pylint | 7 | 1 |
| Complexity | 0 | 0 |
| Maintainability | 0 | 0 |
| Types | 0 | 0 |
| Security | 0 | 0 |
| UnusedImports | 0 | 0 |
| DeadCode | 6 | 24 |
| Spelling | 0 | 2 |
| **Total** | **13** | **28** |

## Por módulo

16 módulos: 9 con observaciones, 0 limpios y 7 `__init__.py` vacíos (afectados solo por `NOT-CG-04`).
`✓` aprobado · `E` errores · `A` advertencias · `·` el chequeo no informó ese módulo.

| Módulo | PEP8 | Pylint | Complexity | Maintainability | Types | Security | UnusedImports | DeadCode | Spelling |
|---|---|---|---|---|---|---|---|---|---|
| `entities/ports/canal_envio_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 4E 2A | 1A |
| `entities/ports/comision_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2E 6A | ✓ |
| `frameworks/adapters/smtp_canal_envio.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/conexiones.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 1A | ✓ |
| `frameworks/dependencies.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `publico.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | ✓ |
| `use_cases/notificar_apertura.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/notificar_cierre.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/notificar_eliminacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |

Módulos limpios: ninguno.

## Detalle

### `entities/ports/canal_envio_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 6.67/10 (< 8.0). Run 'pylint canal_envio_port.py' for details. |
| 13 | DeadCode | advertencia | Dead code: class 'CanalEnvioPort' is never used (60% confidence) |
| 14 | Spelling | advertencia | Spelling: 'implemente' should be 'implement,' |
| 16 | DeadCode | advertencia | Dead code: method 'enviar' is never used (60% confidence) |
| 19 | DeadCode | error | Dead code: variable 'destinatario_email' is never used (100% confidence) |
| 20 | DeadCode | error | Dead code: variable 'asunto' is never used (100% confidence) |
| 21 | DeadCode | error | Dead code: variable 'cuerpo' is never used (100% confidence) |
| 22 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |

### `entities/ports/comision_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: class 'ComisionConsultaPort' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'listar_comisiones_por_materia' is never used (60% confidence) |
| 30 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 39 | DeadCode | advertencia | Dead code: method 'listar_destinatarios' is never used (60% confidence) |
| 41 | DeadCode | error | Dead code: variable 'comision_ids' is never used (100% confidence) |

### `frameworks/adapters/smtp_canal_envio.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'SmtpCanalEnvio' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'enviar' is never used (60% confidence) |

### `frameworks/conexiones.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 8 | DeadCode | advertencia | Dead code: variable 'COMISIONES' is never used (60% confidence) |

### `frameworks/dependencies.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: function 'get_canal_envio_port' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: function 'get_comision_consulta_port' is never used (60% confidence) |
| 24 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |

### `publico.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'AvisosDeNotificaciones' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: method 'avisar_apertura' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: method 'avisar_cierre' is never used (60% confidence) |
| 64 | DeadCode | advertencia | Dead code: method 'avisar_eliminacion' is never used (60% confidence) |
| 78 | DeadCode | advertencia | Dead code: class 'EmailsDeNotificaciones' is never used (60% confidence) |

### `use_cases/notificar_apertura.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'NotificarAperturaUseCase' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/notificar_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: class 'NotificarCierreUseCase' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/notificar_eliminacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: class 'NotificarEliminacionUseCase' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 46 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
