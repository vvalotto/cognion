# Identidad — CodeGuard

> `quality-agents` 0.4.0, análisis `full`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`codeguard-identidad.json`](../corridas/2026-12-08-78b9179/codeguard-identidad.json).

## Conclusión

**92 errores y 910 advertencias, y casi todo es ruido de la herramienta.** Quedan **dos
hallazgos menores**: un método con complejidad 11 (`IDE-CG-01`) y líneas largas en docstrings
(`IDE-CG-02`). Ninguno de los defectos críticos de [`04-diseno.md`](04-diseno.md) aparece acá.

En 17 pasadas Pylint superó el tiempo límite y la herramienta no revisó esos módulos. Se corrió
Pylint a mano sobre ellos y los imports sin uso sobre todo `src/identidad`: no apareció nada nuevo.

## Hallazgos clasificados

| Id | Qué informa | Cantidad | Clase | Motivo |
|---|---|---|---|---|
| IDE-CG-01 | `SQLAlchemyCuentaQueryRepository.listar` con complejidad 11 (`frameworks/repositories/cuenta_query_repository.py:41`) | 1 | Menor | Real: arma los filtros con condicionales. Mismo método que `IDE-DR-07`; al mirarlo apareció `IDE-DI-20` |
| IDE-CG-02 | Líneas de más de 100 caracteres | 18 | Menor | Real; son docstrings. `black` no las parte y `ruff` ignora `E501`: hoy nada lo controla |
| IDE-CG-03 | Código muerto (clases, métodos, variables, parámetros de puertos) | 673 | Descartada | `vulture` corre archivo por archivo. Sobre todo `src/` quedan 11 en Identidad y son falsos: 7 rutas de FastAPI y 4 campos de respuesta |
| IDE-CG-04 | «Could not extract pylint score» en `__init__.py` vacíos | 16 | Descartada | Pylint no puntúa un archivo sin sentencias |
| IDE-CG-05 | Pylint superó el tiempo límite (puntaje, más de 10 s; imports sin uso, más de 5 s) | 17 | Descartada | Es un límite de la herramienta, no del código. Verificado a mano (ver conclusión) |
| IDE-CG-06 | Pylint por debajo de 8 en seis puertos y `listar_cuentas.py` | 7 | Descartada | `too-few-public-methods`, `...` después de un docstring y 6 parámetros (ya en `IDE-DR-08` y `12`) |
| IDE-CG-07 | Ortografía | 270 | Descartada | Son palabras en español; el diccionario es inglés |

## Resumen por chequeo

| Chequeo | Errores | Advertencias |
|---|---|---|
| PEP8 | 0 | 18 |
| Pylint | 24 | 7 |
| Complexity | 0 | 1 |
| Maintainability | 0 | 0 |
| Types | 0 | 0 |
| Security | 0 | 0 |
| UnusedImports | 9 | 0 |
| DeadCode | 59 | 614 |
| Spelling | 0 | 270 |
| **Total** | **92** | **910** |

## Por módulo

117 módulos: 101 con observaciones, 0 limpios y 16 `__init__.py` vacíos (afectados solo por `IDE-CG-04`).
`✓` aprobado · `E` errores · `A` advertencias · `·` el chequeo no informó ese módulo.

| Módulo | PEP8 | Pylint | Complexity | Maintainability | Types | Security | UnusedImports | DeadCode | Spelling |
|---|---|---|---|---|---|---|---|---|---|
| `entities/bloqueo_cuenta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A | ✓ |
| `entities/comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 16A | 4A |
| `entities/comision_con_nombres.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 4A | 4A |
| `entities/errors.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 30A | 3A |
| `entities/eventos.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 64A | 2A |
| `entities/invitacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7A | 3A |
| `entities/ports/canal_recuperacion_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 2E 2A | ✓ |
| `entities/ports/comision_query_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 10E 13A | 5A |
| `entities/ports/comision_repository_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 4E 5A | 9A |
| `entities/ports/cuenta_query_port.py` | 1A | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 6E 2A | ✓ |
| `entities/ports/evaluacion_consulta_port.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3E 4A | ✓ |
| `entities/ports/invitacion_repository_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10E 9A | ✓ |
| `entities/ports/materia_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 5A | ✓ |
| `entities/ports/nombre_usuario_query_port.py` | 1A | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 2A | ✓ |
| `entities/ports/notificador_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3E 2A | ✓ |
| `entities/ports/password_hasher_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6E 5A | ✓ |
| `entities/ports/token_recuperacion_password_repository_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6E 6A | 1A |
| `entities/ports/usuario_repository_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 7E 8A | ✓ |
| `entities/resultado_paginado_cuentas.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 3A | ✓ |
| `entities/token_recuperacion_password.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `entities/usuario.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 22A | 2A |
| `frameworks/adapters/canal_recuperacion_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/api/auth_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 4A |
| `frameworks/api/autoregistro_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | 2A | 2A |
| `frameworks/api/comision_cierre_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/api/comisiones_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | ✓ | 4A |
| `frameworks/api/cuentas_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | ✓ | 3A |
| `frameworks/api/errores_invitacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `frameworks/api/estudiante_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | ✓ | ✓ |
| `frameworks/api/invitaciones_grupales_router.py` | ✓ | 1E | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 1A |
| `frameworks/api/invitaciones_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A |
| `frameworks/api/materias_comisiones_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | ✓ | 1A |
| `frameworks/api/perfil_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A |
| `frameworks/api/recuperacion_password_router.py` | ✓ | 1E | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `frameworks/api/registro_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A |
| `frameworks/api/schemas.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | 144A | 3A |
| `frameworks/api/usuarios_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A |
| `frameworks/cli/bootstrap_administrador.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A |
| `frameworks/conexiones.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 2A | ✓ |
| `frameworks/db/models.py` | ✓ | 1E | ✓ | ✓ | · | ✓ | 1E | 47A | 5A |
| `frameworks/dependencies.py` | ✓ | 1E | ✓ | ✓ | ✓ | ✓ | ✓ | 17A | ✓ |
| `frameworks/repositories/comision_query_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8A | 4A |
| `frameworks/repositories/comision_repository.py` | 1A | 1E | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 22A |
| `frameworks/repositories/cuenta_query_repository.py` | 1A | 1E | 1A | ✓ | ✓ | ✓ | 1E | 2A | ✓ |
| `frameworks/repositories/email_unico.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `frameworks/repositories/invitacion_repository.py` | ✓ | 1E | ✓ | ✓ | ✓ | ✓ | ✓ | 9A | ✓ |
| `frameworks/repositories/nombre_usuario_query_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/repositories/token_recuperacion_password_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A | ✓ |
| `frameworks/repositories/usuario_repository.py` | ✓ | 1E | ✓ | ✓ | ✓ | ✓ | 1E | 8A | 1A |
| `frameworks/security/password_hasher.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 2A |
| `frameworks/smtp/notificador_smtp.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/controllers/auth_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/autoregistro_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/controllers/comision_cierre_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | ✓ |
| `interface_adapters/controllers/comisiones_controller.py` | 2A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 4A |
| `interface_adapters/controllers/comisiones_query_controller.py` | 2A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 1A |
| `interface_adapters/controllers/cuentas_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/estudiante_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/controllers/invitaciones_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `interface_adapters/controllers/invitaciones_grupales_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/perfil_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/recuperacion_password_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 1A |
| `interface_adapters/controllers/registro_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/usuarios_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/presenters/identidad_presenter.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 18A | 20A |
| `publico.py` | 2A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 16A | 23A |
| `use_cases/_nombres_de_cierre.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 12A |
| `use_cases/activar_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 9A |
| `use_cases/activar_cuenta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `use_cases/asignar_docente_a_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 9A |
| `use_cases/autoregistrar_docente.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/autoregistrar_estudiante.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `use_cases/autorizacion_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 7A |
| `use_cases/bootstrap_administrador.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `use_cases/cambiar_password.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `use_cases/cerrar_comision.py` | 2A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 5A |
| `use_cases/confirmar_nueva_password.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/crear_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 9A |
| `use_cases/crear_usuario.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/editar_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 8A |
| `use_cases/editar_cuenta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/eliminar_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 9A |
| `use_cases/eliminar_cuenta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/generar_invitacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 13A |
| `use_cases/generar_invitacion_grupal.py` | 2A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `use_cases/iniciar_sesion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `use_cases/listar_comisiones_de_materia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `use_cases/listar_cuentas.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/listar_estudiantes_de_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `use_cases/listar_materias_del_estudiante.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 4A |
| `use_cases/obtener_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 4A |
| `use_cases/obtener_cuenta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/obtener_invitacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 4A |
| `use_cases/obtener_ultima_invitacion_grupal.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/politica_bloqueo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `use_cases/reabrir_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 4A |
| `use_cases/registrar_estudiante.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `use_cases/registrar_estudiante_con_materia.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 5A |
| `use_cases/resetear_password.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/revocar_invitacion_grupal.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/solicitar_recuperacion_password.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |

Módulos limpios: ninguno.

## Detalle

### `entities/bloqueo_cuenta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: function 'es_administrador_operativo' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: function 'bloquear_por_intentos_fallidos' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: function 'tiene_bloqueo_temporal_vigente' is never used (60% confidence) |
| 44 | DeadCode | advertencia | Dead code: function 'levantar_bloqueo_si_vencio' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: attribute 'intentos_fallidos_login' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: attribute 'intentos_fallidos_password' is never used (60% confidence) |

### `entities/comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 28 | DeadCode | advertencia | Dead code: variable 'cerrada_por' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'cerrada_en' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'reabierta_por' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'reabierta_en' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 34 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 35 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 36 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 43 | DeadCode | advertencia | Dead code: method 'asignar_docente' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'cambiar_horario' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: method 'deshabilitar' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: method 'activar' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: method 'cerrar' is never used (60% confidence) |
| 68 | DeadCode | advertencia | Dead code: attribute 'cerrada_por' is never used (60% confidence) |
| 69 | DeadCode | advertencia | Dead code: attribute 'cerrada_en' is never used (60% confidence) |
| 78 | DeadCode | advertencia | Dead code: method 'reabrir' is never used (60% confidence) |
| 89 | DeadCode | advertencia | Dead code: attribute 'reabierta_por' is never used (60% confidence) |
| 90 | DeadCode | advertencia | Dead code: attribute 'reabierta_en' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: method 'exigir_abierta' is never used (60% confidence) |

### `entities/comision_con_nombres.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 10 | DeadCode | advertencia | Dead code: class 'ComisionConNombres' is never used (60% confidence) |
| 14 | DeadCode | advertencia | Dead code: variable 'comision' is never used (60% confidence) |
| 14 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 14 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 15 | DeadCode | advertencia | Dead code: variable 'cerrada_por_nombre' is never used (60% confidence) |
| 16 | DeadCode | advertencia | Dead code: variable 'reabierta_por_nombre' is never used (60% confidence) |

### `entities/errors.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 20 | DeadCode | advertencia | Dead code: class 'EmailYaRegistrado' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: class 'UsuarioNoEsDocente' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: class 'ComisionNoExiste' is never used (60% confidence) |
| 47 | DeadCode | advertencia | Dead code: class 'ComisionYaCerrada' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: class 'ComisionNoCerrada' is never used (60% confidence) |
| 65 | DeadCode | advertencia | Dead code: class 'ComisionDeshabilitada' is never used (60% confidence) |
| 74 | DeadCode | advertencia | Dead code: class 'ComisionCerrada' is never used (60% confidence) |
| 85 | DeadCode | advertencia | Dead code: class 'ComisionConTrabajoEnCurso' is never used (60% confidence) |
| 110 | DeadCode | advertencia | Dead code: class 'DocenteNoAsignadoAComision' is never used (60% confidence) |
| 122 | DeadCode | advertencia | Dead code: class 'InvitacionInvalida' is never used (60% confidence) |
| 131 | DeadCode | advertencia | Dead code: class 'InvitacionVencida' is never used (60% confidence) |
| 140 | DeadCode | advertencia | Dead code: class 'InvitacionYaUsada' is never used (60% confidence) |
| 149 | DeadCode | advertencia | Dead code: class 'InvitacionRevocada' is never used (60% confidence) |
| 158 | DeadCode | advertencia | Dead code: class 'DuracionInvitacionInvalida' is never used (60% confidence) |
| 170 | DeadCode | advertencia | Dead code: class 'MateriaNoExiste' is never used (60% confidence) |
| 179 | DeadCode | advertencia | Dead code: class 'CredencialesInvalidas' is never used (60% confidence) |
| 206 | DeadCode | advertencia | Dead code: class 'CuentaBloqueadaError' is never used (60% confidence) |
| 218 | DeadCode | advertencia | Dead code: class 'CuentaDeshabilitadaError' is never used (60% confidence) |
| 233 | DeadCode | advertencia | Dead code: class 'CuentaBloqueadaTemporalmenteError' is never used (60% confidence) |
| 255 | DeadCode | advertencia | Dead code: class 'UltimoAdministradorOperativoError' is never used (60% confidence) |
| 269 | DeadCode | advertencia | Dead code: class 'UsuarioNoExiste' is never used (60% confidence) |
| 278 | DeadCode | advertencia | Dead code: class 'PasswordDemasiadoCorta' is never used (60% confidence) |
| 279 | Spelling | advertencia | Spelling: 'caracteres' should be 'characters' |
| 283 | Spelling | advertencia | Spelling: 'caracteres' should be 'characters' |
| 286 | DeadCode | advertencia | Dead code: class 'PasswordSinComplejidadSuficiente' is never used (60% confidence) |
| 300 | DeadCode | advertencia | Dead code: class 'PasswordActualIncorrecta' is never used (60% confidence) |
| 325 | DeadCode | advertencia | Dead code: class 'TokenRecuperacionInvalido' is never used (60% confidence) |
| 334 | DeadCode | advertencia | Dead code: class 'TokenRecuperacionVencido' is never used (60% confidence) |
| 343 | DeadCode | advertencia | Dead code: class 'TokenRecuperacionYaUsado' is never used (60% confidence) |
| 352 | DeadCode | advertencia | Dead code: class 'ComisionNoAutorizada' is never used (60% confidence) |
| 356 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 365 | DeadCode | advertencia | Dead code: class 'MateriaNoAutorizada' is never used (60% confidence) |
| 374 | DeadCode | advertencia | Dead code: class 'AdministradorYaExiste' is never used (60% confidence) |

### `entities/eventos.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: class 'UsuarioCreado' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: variable 'tipo_perfil' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: class 'ComisionCreada' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: class 'DocenteAsignado' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: variable 'docente_id' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: class 'InvitacionGenerada' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: variable 'invitacion_id' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: variable 'docente_id' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: class 'InvitacionGrupalGenerada' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: variable 'invitacion_id' is never used (60% confidence) |
| 61 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: variable 'docente_id' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: variable 'expira_en' is never used (60% confidence) |
| 64 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 67 | DeadCode | advertencia | Dead code: class 'InvitacionGrupalRevocada' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: variable 'invitacion_id' is never used (60% confidence) |
| 72 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 73 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 76 | DeadCode | advertencia | Dead code: class 'InvitacionAceptada' is never used (60% confidence) |
| 80 | DeadCode | advertencia | Dead code: variable 'invitacion_id' is never used (60% confidence) |
| 81 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 83 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 86 | DeadCode | advertencia | Dead code: class 'UsuarioRegistrado' is never used (60% confidence) |
| 90 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 91 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 93 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 96 | DeadCode | advertencia | Dead code: class 'UsuarioAutoregistrado' is never used (60% confidence) |
| 104 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 105 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 106 | DeadCode | advertencia | Dead code: variable 'tipo_perfil' is never used (60% confidence) |
| 107 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 110 | DeadCode | advertencia | Dead code: class 'SesionIniciada' is never used (60% confidence) |
| 114 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 115 | DeadCode | advertencia | Dead code: variable 'rol' is never used (60% confidence) |
| 116 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 119 | DeadCode | advertencia | Dead code: class 'CuentaBloqueada' is never used (60% confidence) |
| 123 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 126 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 127 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 130 | DeadCode | advertencia | Dead code: class 'PasswordReseteada' is never used (60% confidence) |
| 134 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 135 | DeadCode | advertencia | Dead code: variable 'administrador_id' is never used (60% confidence) |
| 136 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 139 | DeadCode | advertencia | Dead code: class 'CuentaDesbloqueada' is never used (60% confidence) |
| 144 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 148 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 149 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 152 | DeadCode | advertencia | Dead code: class 'PasswordCambiada' is never used (60% confidence) |
| 156 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 157 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 160 | DeadCode | advertencia | Dead code: class 'PasswordRecuperada' is never used (60% confidence) |
| 168 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 169 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |

### `entities/invitacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'clases' should be 'classes,' |
| 29 | Spelling | advertencia | Spelling: 'momento' should be 'memento' |
| 42 | Spelling | advertencia | Spelling: 'momento' should be 'memento' |
| 45 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: variable 'usos' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 69 | DeadCode | advertencia | Dead code: method 'crear_grupal' is never used (60% confidence) |
| 121 | DeadCode | advertencia | Dead code: method 'aceptar' is never used (60% confidence) |
| 131 | DeadCode | advertencia | Dead code: attribute 'usos' is never used (60% confidence) |
| 133 | DeadCode | advertencia | Dead code: method 'revocar' is never used (60% confidence) |

### `entities/ports/canal_recuperacion_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 7.50/10 (< 8.0). Run 'pylint canal_recuperacion_port.py' for details. |
| 15 | DeadCode | advertencia | Dead code: class 'CanalRecuperacionPort' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'enviar_recuperacion' is never used (60% confidence) |
| 19 | DeadCode | error | Dead code: variable 'email_destinatario' is never used (100% confidence) |
| 19 | DeadCode | error | Dead code: variable 'token' is never used (100% confidence) |

### `entities/ports/comision_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 7.41/10 (< 8.0). Run 'pylint comision_query_port.py' for details. |
| 14 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 14 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 21 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: class 'ComisionQueryPort' is never used (60% confidence) |
| 40 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 42 | DeadCode | advertencia | Dead code: method 'listar_comisiones_por_materia' is never used (60% confidence) |
| 44 | DeadCode | error | Dead code: variable 'incluir_inactivas' is never used (100% confidence) |
| 44 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 45 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 52 | DeadCode | advertencia | Dead code: method 'listar_estudiantes' is never used (60% confidence) |
| 53 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 57 | DeadCode | advertencia | Dead code: method 'listar_estudiantes_con_email' is never used (60% confidence) |
| 58 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 66 | DeadCode | advertencia | Dead code: method 'tiene_comisiones_asignadas' is never used (60% confidence) |
| 67 | DeadCode | error | Dead code: variable 'docente_id' is never used (100% confidence) |
| 71 | DeadCode | advertencia | Dead code: method 'docente_pertenece_a_comision' is never used (60% confidence) |
| 72 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 72 | DeadCode | error | Dead code: variable 'docente_id' is never used (100% confidence) |
| 81 | DeadCode | advertencia | Dead code: method 'docente_tiene_comision_en_materia' is never used (60% confidence) |
| 82 | DeadCode | error | Dead code: variable 'docente_id' is never used (100% confidence) |
| 82 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 91 | DeadCode | advertencia | Dead code: method 'existe_comision_en_materia' is never used (60% confidence) |
| 92 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 96 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `entities/ports/comision_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 6.92/10 (< 8.0). Run 'pylint comision_repository_port.py' for details. |
| 1 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 8 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 8 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 11 | DeadCode | advertencia | Dead code: class 'ComisionRepositoryPort' is never used (60% confidence) |
| 12 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 14 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 15 | DeadCode | error | Dead code: variable 'comision' is never used (100% confidence) |
| 15 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 15 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 19 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 20 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 20 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 24 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 25 | DeadCode | error | Dead code: variable 'comision' is never used (100% confidence) |
| 25 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 25 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 29 | DeadCode | advertencia | Dead code: method 'eliminar' is never used (60% confidence) |
| 30 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |

### `entities/ports/cuenta_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 2.86/10 (< 8.0). Run 'pylint cuenta_query_port.py' for details. |
| 14 | DeadCode | advertencia | Dead code: class 'CuentaQueryPort' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |
| 24 | DeadCode | error | Dead code: variable 'rol' is never used (100% confidence) |
| 25 | DeadCode | error | Dead code: variable 'estado' is never used (100% confidence) |
| 26 | DeadCode | error | Dead code: variable 'busqueda' is never used (100% confidence) |
| 27 | DeadCode | error | Dead code: variable 'pagina' is never used (100% confidence) |
| 28 | DeadCode | error | Dead code: variable 'tamanio_pagina' is never used (100% confidence) |
| 29 | DeadCode | error | Dead code: variable 'incluir_inactivas' is never used (100% confidence) |
| 31 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |

### `entities/ports/evaluacion_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: property 'hay' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: class 'EvaluacionConsultaPort' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'tiene_evaluaciones' is never used (60% confidence) |
| 31 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'trabajo_en_curso' is never used (60% confidence) |
| 36 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 36 | DeadCode | error | Dead code: variable 'estudiantes_ids' is never used (100% confidence) |
| 38 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |

### `entities/ports/invitacion_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'InvitacionRepositoryPort' is never used (60% confidence) |
| 15 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 16 | DeadCode | error | Dead code: variable 'invitacion' is never used (100% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'obtener_por_token' is never used (60% confidence) |
| 20 | DeadCode | error | Dead code: variable 'token' is never used (100% confidence) |
| 23 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 24 | DeadCode | error | Dead code: variable 'invitacion' is never used (100% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 28 | DeadCode | error | Dead code: variable 'invitacion_id' is never used (100% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'obtener_grupal_vigente' is never used (60% confidence) |
| 32 | DeadCode | error | Dead code: variable 'ahora' is never used (100% confidence) |
| 32 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 35 | DeadCode | advertencia | Dead code: method 'obtener_ultima_grupal' is never used (60% confidence) |
| 36 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 39 | DeadCode | advertencia | Dead code: method 'reemplazar' is never used (60% confidence) |
| 40 | DeadCode | error | Dead code: variable 'anterior' is never used (100% confidence) |
| 40 | DeadCode | error | Dead code: variable 'nueva' is never used (100% confidence) |
| 43 | DeadCode | advertencia | Dead code: method 'incrementar_usos' is never used (60% confidence) |
| 44 | DeadCode | error | Dead code: variable 'invitacion_id' is never used (100% confidence) |

### `entities/ports/materia_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: class 'MateriaPort' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |
| 26 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |

### `entities/ports/nombre_usuario_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 5.00/10 (< 8.0). Run 'pylint nombre_usuario_query_port.py' for details. |
| 3 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 14 | DeadCode | advertencia | Dead code: class 'NombreUsuarioQueryPort' is never used (60% confidence) |
| 17 | DeadCode | advertencia | Dead code: method 'obtener_nombres' is never used (60% confidence) |
| 18 | DeadCode | error | Dead code: variable 'ids' is never used (100% confidence) |

### `entities/ports/notificador_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 9 | DeadCode | advertencia | Dead code: class 'NotificadorPort' is never used (60% confidence) |
| 12 | DeadCode | advertencia | Dead code: method 'enviar_invitacion' is never used (60% confidence) |
| 14 | DeadCode | error | Dead code: variable 'email_destinatario' is never used (100% confidence) |
| 14 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 14 | DeadCode | error | Dead code: variable 'token' is never used (100% confidence) |

### `entities/ports/password_hasher_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 6 | DeadCode | advertencia | Dead code: class 'PasswordHasherPort' is never used (60% confidence) |
| 9 | DeadCode | advertencia | Dead code: method 'hash' is never used (60% confidence) |
| 10 | DeadCode | error | Dead code: variable 'password' is never used (100% confidence) |
| 13 | DeadCode | advertencia | Dead code: method 'verificar' is never used (60% confidence) |
| 14 | DeadCode | error | Dead code: variable 'password' is never used (100% confidence) |
| 14 | DeadCode | error | Dead code: variable 'password_hash' is never used (100% confidence) |
| 17 | DeadCode | advertencia | Dead code: method 'hash_async' is never used (60% confidence) |
| 18 | DeadCode | error | Dead code: variable 'password' is never used (100% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'verificar_async' is never used (60% confidence) |
| 26 | DeadCode | error | Dead code: variable 'password' is never used (100% confidence) |
| 26 | DeadCode | error | Dead code: variable 'password_hash' is never used (100% confidence) |

### `entities/ports/token_recuperacion_password_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'TokenRecuperacionPasswordRepositoryPort' is never used (60% confidence) |
| 15 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 16 | DeadCode | error | Dead code: variable 'token' is never used (100% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'obtener_por_token' is never used (60% confidence) |
| 20 | DeadCode | error | Dead code: variable 'token' is never used (100% confidence) |
| 23 | DeadCode | advertencia | Dead code: method 'invalidar_activos_de' is never used (60% confidence) |
| 24 | DeadCode | error | Dead code: variable 'ahora' is never used (100% confidence) |
| 24 | DeadCode | error | Dead code: variable 'usuario_id' is never used (100% confidence) |
| 27 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 31 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 32 | DeadCode | error | Dead code: variable 'token' is never used (100% confidence) |
| 35 | DeadCode | advertencia | Dead code: method 'eliminar_de' is never used (60% confidence) |
| 36 | DeadCode | error | Dead code: variable 'usuario_id' is never used (100% confidence) |

### `entities/ports/usuario_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 6.32/10 (< 8.0). Run 'pylint usuario_repository_port.py' for details. |
| 11 | DeadCode | advertencia | Dead code: class 'UsuarioRepositoryPort' is never used (60% confidence) |
| 14 | DeadCode | advertencia | Dead code: method 'existe_email' is never used (60% confidence) |
| 15 | DeadCode | error | Dead code: variable 'email' is never used (100% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 20 | DeadCode | error | Dead code: variable 'usuario' is never used (100% confidence) |
| 24 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 25 | DeadCode | error | Dead code: variable 'usuario' is never used (100% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'eliminar' is never used (60% confidence) |
| 30 | DeadCode | error | Dead code: variable 'usuario_id' is never used (100% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'contar_administradores_operativos' is never used (60% confidence) |
| 35 | DeadCode | error | Dead code: variable 'excluyendo' is never used (100% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 43 | DeadCode | error | Dead code: variable 'usuario_id' is never used (100% confidence) |
| 47 | DeadCode | advertencia | Dead code: method 'obtener_por_email' is never used (60% confidence) |
| 48 | DeadCode | error | Dead code: variable 'email' is never used (100% confidence) |

### `entities/resultado_paginado_cuentas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 10 | DeadCode | advertencia | Dead code: class 'ResultadoPaginadoCuentas' is never used (60% confidence) |
| 14 | DeadCode | advertencia | Dead code: variable 'cuentas' is never used (60% confidence) |
| 15 | DeadCode | advertencia | Dead code: variable 'total' is never used (60% confidence) |

### `entities/token_recuperacion_password.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: method 'invalidar' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: method 'verificar_vigente' is never used (60% confidence) |

### `entities/usuario.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 25 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'intentos_fallidos_login' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: variable 'creado_en' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'deshabilitada' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: variable 'bloqueada_hasta' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 75 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 96 | DeadCode | advertencia | Dead code: method 'validar_password_nueva' is never used (60% confidence) |
| 100 | Spelling | advertencia | Spelling: 'caracteres' should be 'characters' |
| 112 | DeadCode | advertencia | Dead code: method 'editar_datos' is never used (60% confidence) |
| 121 | DeadCode | advertencia | Dead code: method 'deshabilitar' is never used (60% confidence) |
| 128 | DeadCode | advertencia | Dead code: attribute 'deshabilitada' is never used (60% confidence) |
| 130 | DeadCode | advertencia | Dead code: method 'activar' is never used (60% confidence) |
| 136 | DeadCode | advertencia | Dead code: attribute 'deshabilitada' is never used (60% confidence) |
| 148 | DeadCode | advertencia | Dead code: attribute 'bloqueada_hasta' is never used (60% confidence) |
| 149 | DeadCode | advertencia | Dead code: attribute 'intentos_fallidos_login' is never used (60% confidence) |
| 153 | DeadCode | advertencia | Dead code: method 'recuperar_password' is never used (60% confidence) |
| 163 | DeadCode | advertencia | Dead code: method 'cambiar_password' is never used (60% confidence) |
| 172 | DeadCode | advertencia | Dead code: method 'registrar_fallo_cambio_password' is never used (60% confidence) |
| 182 | DeadCode | advertencia | Dead code: method 'intentos_restantes_cambio_password' is never used (60% confidence) |
| 186 | DeadCode | advertencia | Dead code: method 'crear_estudiante' is never used (60% confidence) |

### `frameworks/adapters/canal_recuperacion_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: method 'enviar_recuperacion' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: function 'crear_canal_de_recuperacion' is never used (60% confidence) |

### `frameworks/api/auth_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: function 'login' is never used (60% confidence) |
| 22 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 27 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 29 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 31 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/autoregistro_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 39 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 45 | DeadCode | advertencia | Dead code: function 'listar_materias_autoregistro' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: function 'listar_comisiones_autoregistro' is never used (60% confidence) |
| 81 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/comision_cierre_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 43 | DeadCode | advertencia | Dead code: function 'cerrar_comision' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: function 'reabrir_comision' is never used (60% confidence) |

### `frameworks/api/comisiones_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 127 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 129 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 132 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 159 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |

### `frameworks/api/cuentas_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 62 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 78 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 97 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/errores_invitacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 31 | DeadCode | advertencia | Dead code: function 'error_http_de_invitacion' is never used (60% confidence) |

### `frameworks/api/estudiante_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |

### `frameworks/api/invitaciones_grupales_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| 33 | DeadCode | advertencia | Dead code: function 'generar_invitacion_grupal' is never used (60% confidence) |
| 46 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 52 | DeadCode | advertencia | Dead code: function 'obtener_ultima_invitacion_grupal' is never used (60% confidence) |
| 65 | DeadCode | advertencia | Dead code: function 'revocar_invitacion_grupal' is never used (60% confidence) |

### `frameworks/api/invitaciones_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 38 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |

### `frameworks/api/materias_comisiones_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 6 | Spelling | advertencia | Spelling: 'ser' should be 'set' |

### `frameworks/api/perfil_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 30 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 32 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/recuperacion_password_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| 21 | DeadCode | advertencia | Dead code: function 'solicitar_recuperacion_password' is never used (60% confidence) |
| 32 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 39 | DeadCode | advertencia | Dead code: function 'confirmar_recuperacion_password' is never used (60% confidence) |
| 50 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/registro_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 44 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 62 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/schemas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 13 | DeadCode | advertencia | Dead code: class 'CrearUsuarioRequest' is never used (60% confidence) |
| 16 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 17 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: variable 'password' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: variable 'perfil' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: class 'UsuarioResponse' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'perfil' is never used (60% confidence) |
| 32 | Spelling | advertencia | Spelling: 'administrativo' should be 'administrative' |
| 34 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'perfil' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'bloqueada' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: variable 'deshabilitada' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: class 'CuentasPaginadasResponse' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: variable 'cuentas' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: variable 'total' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: class 'CuentaDetalleResponse' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: variable 'perfil' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'bloqueada' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: variable 'creado_en' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'deshabilitada' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: class 'ResetearPasswordRequest' is never used (60% confidence) |
| 65 | DeadCode | advertencia | Dead code: variable 'password_nueva' is never used (60% confidence) |
| 68 | DeadCode | advertencia | Dead code: class 'EditarCuentaRequest' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 72 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 75 | DeadCode | advertencia | Dead code: class 'CambiarPasswordRequest' is never used (60% confidence) |
| 78 | DeadCode | advertencia | Dead code: variable 'password_actual' is never used (60% confidence) |
| 79 | DeadCode | advertencia | Dead code: variable 'password_nueva' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: class 'CrearComisionRequest' is never used (60% confidence) |
| 85 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 86 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 87 | DeadCode | advertencia | Dead code: variable 'administrador_id' is never used (60% confidence) |
| 90 | DeadCode | advertencia | Dead code: class 'ComisionResponse' is never used (60% confidence) |
| 93 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 94 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 95 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 96 | DeadCode | advertencia | Dead code: variable 'administrador_id' is never used (60% confidence) |
| 97 | DeadCode | advertencia | Dead code: variable 'docentes_asignados' is never used (60% confidence) |
| 98 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 99 | DeadCode | advertencia | Dead code: variable 'cerrada' is never used (60% confidence) |
| 100 | DeadCode | advertencia | Dead code: variable 'cerrada_por' is never used (60% confidence) |
| 101 | DeadCode | advertencia | Dead code: variable 'cerrada_en' is never used (60% confidence) |
| 102 | DeadCode | advertencia | Dead code: variable 'reabierta_por' is never used (60% confidence) |
| 103 | DeadCode | advertencia | Dead code: variable 'reabierta_en' is never used (60% confidence) |
| 104 | DeadCode | advertencia | Dead code: variable 'cerrada_por_nombre' is never used (60% confidence) |
| 105 | DeadCode | advertencia | Dead code: variable 'reabierta_por_nombre' is never used (60% confidence) |
| 108 | DeadCode | advertencia | Dead code: class 'ComisionResumenResponse' is never used (60% confidence) |
| 115 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 116 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 117 | DeadCode | advertencia | Dead code: variable 'docentes_asignados' is never used (60% confidence) |
| 118 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 119 | DeadCode | advertencia | Dead code: variable 'cerrada' is never used (60% confidence) |
| 122 | DeadCode | advertencia | Dead code: class 'EstudianteResumenResponse' is never used (60% confidence) |
| 125 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 126 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 129 | DeadCode | advertencia | Dead code: class 'AsignarDocenteRequest' is never used (60% confidence) |
| 132 | DeadCode | advertencia | Dead code: variable 'docente_id' is never used (60% confidence) |
| 135 | DeadCode | advertencia | Dead code: class 'EditarComisionRequest' is never used (60% confidence) |
| 138 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 141 | DeadCode | advertencia | Dead code: class 'GenerarInvitacionRequest' is never used (60% confidence) |
| 148 | DeadCode | advertencia | Dead code: variable 'docente_id' is never used (60% confidence) |
| 149 | DeadCode | advertencia | Dead code: variable 'email_destinatario' is never used (60% confidence) |
| 152 | DeadCode | advertencia | Dead code: class 'InvitacionResponse' is never used (60% confidence) |
| 155 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 156 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 157 | DeadCode | advertencia | Dead code: variable 'docente_id' is never used (60% confidence) |
| 158 | DeadCode | advertencia | Dead code: variable 'expira_en' is never used (60% confidence) |
| 159 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 162 | DeadCode | advertencia | Dead code: class 'GenerarInvitacionGrupalRequest' is never used (60% confidence) |
| 165 | DeadCode | advertencia | Dead code: variable 'duracion_minutos' is never used (60% confidence) |
| 168 | DeadCode | advertencia | Dead code: class 'InvitacionGrupalResponse' is never used (60% confidence) |
| 171 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 172 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 173 | DeadCode | advertencia | Dead code: variable 'expira_en' is never used (60% confidence) |
| 174 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 177 | DeadCode | advertencia | Dead code: class 'InvitacionGrupalEstadoResponse' is never used (60% confidence) |
| 180 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 181 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 182 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 183 | DeadCode | advertencia | Dead code: variable 'generada_en' is never used (60% confidence) |
| 184 | DeadCode | advertencia | Dead code: variable 'expira_en' is never used (60% confidence) |
| 185 | DeadCode | advertencia | Dead code: variable 'usos' is never used (60% confidence) |
| 188 | DeadCode | advertencia | Dead code: class 'InvitacionPreviewResponse' is never used (60% confidence) |
| 191 | DeadCode | advertencia | Dead code: variable 'materia' is never used (60% confidence) |
| 192 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 195 | DeadCode | advertencia | Dead code: class 'RegistrarEstudianteRequest' is never used (60% confidence) |
| 198 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 199 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 200 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 201 | DeadCode | advertencia | Dead code: variable 'password' is never used (60% confidence) |
| 204 | DeadCode | advertencia | Dead code: class 'RegistroResponse' is never used (60% confidence) |
| 207 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 208 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 209 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 210 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 211 | DeadCode | advertencia | Dead code: variable 'materia' is never used (60% confidence) |
| 214 | DeadCode | advertencia | Dead code: class 'AutoregistrarDocenteRequest' is never used (60% confidence) |
| 217 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 218 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 219 | DeadCode | advertencia | Dead code: variable 'password' is never used (60% confidence) |
| 222 | DeadCode | advertencia | Dead code: class 'AutoregistroResponse' is never used (60% confidence) |
| 225 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 226 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 227 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 228 | DeadCode | advertencia | Dead code: variable 'tipo_perfil' is never used (60% confidence) |
| 231 | DeadCode | advertencia | Dead code: class 'AutoregistrarEstudianteRequest' is never used (60% confidence) |
| 234 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 235 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 236 | DeadCode | advertencia | Dead code: variable 'password' is never used (60% confidence) |
| 237 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 240 | DeadCode | advertencia | Dead code: class 'MateriaAutoregistroResponse' is never used (60% confidence) |
| 247 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 248 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 251 | DeadCode | advertencia | Dead code: class 'ComisionAutoregistroResponse' is never used (60% confidence) |
| 255 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 258 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 259 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 262 | DeadCode | advertencia | Dead code: class 'LoginRequest' is never used (60% confidence) |
| 265 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 266 | DeadCode | advertencia | Dead code: variable 'password' is never used (60% confidence) |
| 269 | DeadCode | advertencia | Dead code: class 'LoginResponse' is never used (60% confidence) |
| 272 | DeadCode | advertencia | Dead code: variable 'access_token' is never used (60% confidence) |
| 273 | DeadCode | advertencia | Dead code: variable 'token_type' is never used (60% confidence) |
| 274 | DeadCode | advertencia | Dead code: variable 'rol' is never used (60% confidence) |
| 275 | DeadCode | advertencia | Dead code: variable 'expira_en' is never used (60% confidence) |
| 278 | DeadCode | advertencia | Dead code: class 'MateriaEstudianteResponse' is never used (60% confidence) |
| 281 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 282 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 285 | DeadCode | advertencia | Dead code: class 'SolicitarRecuperacionPasswordRequest' is never used (60% confidence) |
| 288 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 291 | DeadCode | advertencia | Dead code: class 'SolicitarRecuperacionPasswordResponse' is never used (60% confidence) |
| 294 | DeadCode | advertencia | Dead code: variable 'mensaje' is never used (60% confidence) |
| 295 | Spelling | advertencia | Spelling: 'te' should be 'the,' |
| 299 | DeadCode | advertencia | Dead code: class 'ConfirmarRecuperacionPasswordRequest' is never used (60% confidence) |
| 302 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 303 | DeadCode | advertencia | Dead code: variable 'password_nueva' is never used (60% confidence) |
| 306 | DeadCode | advertencia | Dead code: class 'ConfirmarRecuperacionPasswordResponse' is never used (60% confidence) |
| 309 | DeadCode | advertencia | Dead code: variable 'mensaje' is never used (60% confidence) |

### `frameworks/api/usuarios_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 29 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/cli/bootstrap_administrador.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'Comando' should be 'Commando' |
| 3 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 9 | Spelling | advertencia | Spelling: 'inaccesible' should be 'inaccessible' |
| 62 | Spelling | advertencia | Spelling: 'Te' should be 'The,' |
| 100 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 139 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |

### `frameworks/conexiones.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 9 | DeadCode | advertencia | Dead code: variable 'MATERIAS' is never used (60% confidence) |
| 12 | DeadCode | advertencia | Dead code: variable 'EVALUACIONES' is never used (60% confidence) |

### `frameworks/db/models.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 17 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 22 | DeadCode | advertencia | Dead code: class 'UsuarioModel' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'password_hash' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'bloqueada' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'intentos_fallidos_login' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'intentos_fallidos_password' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'creado_en' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'deshabilitada' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'bloqueada_hasta' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: class 'AdministradorModel' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 61 | DeadCode | advertencia | Dead code: class 'EstudianteModel' is never used (60% confidence) |
| 66 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 69 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 70 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 74 | DeadCode | advertencia | Dead code: class 'ComisionModel' is never used (60% confidence) |
| 75 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 77 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 79 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 83 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 84 | DeadCode | advertencia | Dead code: variable 'administrador_id' is never used (60% confidence) |
| 87 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 88 | DeadCode | advertencia | Dead code: variable 'cerrada' is never used (60% confidence) |
| 91 | DeadCode | advertencia | Dead code: variable 'cerrada_por' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: variable 'cerrada_en' is never used (60% confidence) |
| 93 | DeadCode | advertencia | Dead code: variable 'reabierta_por' is never used (60% confidence) |
| 94 | DeadCode | advertencia | Dead code: variable 'reabierta_en' is never used (60% confidence) |
| 95 | DeadCode | advertencia | Dead code: variable 'docentes' is never used (60% confidence) |
| 98 | DeadCode | advertencia | Dead code: class 'InvitacionModel' is never used (60% confidence) |
| 103 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 106 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 107 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 109 | DeadCode | advertencia | Dead code: variable 'docente_id' is never used (60% confidence) |
| 112 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 113 | DeadCode | advertencia | Dead code: variable 'generada_en' is never used (60% confidence) |
| 114 | DeadCode | advertencia | Dead code: variable 'expira_en' is never used (60% confidence) |
| 115 | DeadCode | advertencia | Dead code: variable 'usada_en' is never used (60% confidence) |
| 116 | DeadCode | advertencia | Dead code: variable 'grupal' is never used (60% confidence) |
| 119 | DeadCode | advertencia | Dead code: variable 'usos' is never used (60% confidence) |
| 120 | DeadCode | advertencia | Dead code: variable 'revocada_en' is never used (60% confidence) |
| 123 | DeadCode | advertencia | Dead code: class 'TokenRecuperacionPasswordModel' is never used (60% confidence) |
| 128 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 131 | DeadCode | advertencia | Dead code: variable 'usuario_id' is never used (60% confidence) |
| 134 | DeadCode | advertencia | Dead code: variable 'token' is never used (60% confidence) |
| 135 | DeadCode | advertencia | Dead code: variable 'generado_en' is never used (60% confidence) |
| 136 | DeadCode | advertencia | Dead code: variable 'expira_en' is never used (60% confidence) |
| 137 | DeadCode | advertencia | Dead code: variable 'usado_en' is never used (60% confidence) |

### `frameworks/dependencies.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| 118 | DeadCode | advertencia | Dead code: function 'get_usuarios_controller' is never used (60% confidence) |
| 125 | DeadCode | advertencia | Dead code: function 'get_comisiones_controller' is never used (60% confidence) |
| 140 | DeadCode | advertencia | Dead code: function 'get_comision_cierre_controller' is never used (60% confidence) |
| 156 | DeadCode | advertencia | Dead code: function 'get_comisiones_query_controller' is never used (60% confidence) |
| 173 | DeadCode | advertencia | Dead code: function 'get_invitaciones_controller' is never used (60% confidence) |
| 185 | DeadCode | advertencia | Dead code: function 'get_invitaciones_grupales_controller' is never used (60% confidence) |
| 196 | DeadCode | advertencia | Dead code: function 'get_registro_controller' is never used (60% confidence) |
| 212 | DeadCode | advertencia | Dead code: function 'get_autoregistro_controller' is never used (60% confidence) |
| 230 | DeadCode | advertencia | Dead code: function 'get_cuentas_controller' is never used (60% confidence) |
| 250 | DeadCode | advertencia | Dead code: function 'get_estudiante_controller' is never used (60% confidence) |
| 260 | DeadCode | advertencia | Dead code: function 'get_perfil_controller' is never used (60% confidence) |
| 274 | DeadCode | advertencia | Dead code: function 'get_auth_controller' is never used (60% confidence) |
| 289 | DeadCode | advertencia | Dead code: function 'get_recuperacion_password_controller' is never used (60% confidence) |
| 304 | DeadCode | advertencia | Dead code: variable 'require_administrador' is never used (60% confidence) |
| 307 | DeadCode | advertencia | Dead code: variable 'require_docente' is never used (60% confidence) |
| 310 | DeadCode | advertencia | Dead code: variable 'require_docente_o_administrador' is never used (60% confidence) |
| 317 | DeadCode | advertencia | Dead code: variable 'require_estudiante' is never used (60% confidence) |

### `frameworks/repositories/comision_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 11 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 11 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 25 | DeadCode | advertencia | Dead code: class 'SQLAlchemyComisionQueryRepository' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: method 'listar_comisiones_por_materia' is never used (60% confidence) |
| 34 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 51 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 67 | DeadCode | advertencia | Dead code: method 'listar_estudiantes' is never used (60% confidence) |
| 80 | DeadCode | advertencia | Dead code: method 'listar_estudiantes_con_email' is never used (60% confidence) |
| 98 | DeadCode | advertencia | Dead code: method 'tiene_comisiones_asignadas' is never used (60% confidence) |
| 108 | DeadCode | advertencia | Dead code: method 'docente_pertenece_a_comision' is never used (60% confidence) |
| 121 | DeadCode | advertencia | Dead code: method 'docente_tiene_comision_en_materia' is never used (60% confidence) |
| 135 | DeadCode | advertencia | Dead code: method 'existe_comision_en_materia' is never used (60% confidence) |

### `frameworks/repositories/comision_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| 10 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 10 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 15 | DeadCode | advertencia | Dead code: class 'SQLAlchemyComisionRepository' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 22 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 22 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 26 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 27 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 28 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 29 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 34 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 34 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 41 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 55 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 55 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 55 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 56 | PEP8 | advertencia | PEP8: E501 line too long (119 > 100 characters) |
| 58 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 61 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 63 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 64 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 65 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 66 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 67 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 68 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 69 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 72 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 80 | DeadCode | advertencia | Dead code: method 'eliminar' is never used (60% confidence) |

### `frameworks/repositories/cuenta_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 29 | DeadCode | advertencia | Dead code: class 'SQLAlchemyCuentaQueryRepository' is never used (60% confidence) |
| 41 | Complexity | advertencia | Complexity: SQLAlchemyCuentaQueryRepository.listar has cyclomatic complexity 11 (grade C). Consider refactoring into smaller functions. |
| 41 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |
| 50 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |

### `frameworks/repositories/email_unico.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 16 | DeadCode | advertencia | Dead code: function 'email_unico' is never used (60% confidence) |

### `frameworks/repositories/invitacion_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| 16 | DeadCode | advertencia | Dead code: class 'SQLAlchemyInvitacionRepository' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: method 'obtener_por_token' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: method 'obtener_grupal_vigente' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: method 'obtener_ultima_grupal' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: method 'reemplazar' is never used (60% confidence) |
| 91 | DeadCode | advertencia | Dead code: method 'incrementar_usos' is never used (60% confidence) |

### `frameworks/repositories/nombre_usuario_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: class 'SQLAlchemyNombreUsuarioQueryRepository' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: method 'obtener_nombres' is never used (60% confidence) |

### `frameworks/repositories/token_recuperacion_password_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'SQLAlchemyTokenRecuperacionPasswordRepository' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'obtener_por_token' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: method 'invalidar_activos_de' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 64 | DeadCode | advertencia | Dead code: method 'eliminar_de' is never used (60% confidence) |

### `frameworks/repositories/usuario_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 41 | DeadCode | advertencia | Dead code: class 'SQLAlchemyUsuarioRepository' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'existe_email' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 56 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 75 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 90 | DeadCode | advertencia | Dead code: method 'contar_administradores_operativos' is never used (60% confidence) |
| 103 | DeadCode | advertencia | Dead code: method 'eliminar' is never used (60% confidence) |
| 122 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 129 | DeadCode | advertencia | Dead code: method 'obtener_por_email' is never used (60% confidence) |

### `frameworks/security/password_hasher.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | Spelling | advertencia | Spelling: 'varios' should be 'various' |
| 19 | Spelling | advertencia | Spelling: 'varios' should be 'various' |
| 26 | DeadCode | advertencia | Dead code: class 'BcryptPasswordHasher' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'hash_async' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'verificar_async' is never used (60% confidence) |

### `frameworks/smtp/notificador_smtp.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 11 | DeadCode | advertencia | Dead code: class 'SmtpNotificador' is never used (60% confidence) |
| 14 | DeadCode | advertencia | Dead code: method 'enviar_invitacion' is never used (60% confidence) |

### `interface_adapters/controllers/auth_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'AuthController' is never used (60% confidence) |

### `interface_adapters/controllers/autoregistro_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'AutoregistroController' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: method 'listar_materias' is never used (60% confidence) |

### `interface_adapters/controllers/comision_cierre_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'ComisionCierreController' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'cerrar' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'reabrir' is never used (60% confidence) |

### `interface_adapters/controllers/comisiones_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'ComisionesController' is never used (60% confidence) |
| 29 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 40 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 43 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 47 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 48 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 60 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |

### `interface_adapters/controllers/comisiones_query_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'comandos' should be 'commandos' |
| 28 | DeadCode | advertencia | Dead code: class 'ComisionesQueryController' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'listar_comisiones_por_materia' is never used (60% confidence) |
| 48 | PEP8 | advertencia | PEP8: E501 line too long (102 > 100 characters) |
| 54 | DeadCode | advertencia | Dead code: method 'listar_estudiantes' is never used (60% confidence) |
| 57 | PEP8 | advertencia | PEP8: E501 line too long (102 > 100 characters) |

### `interface_adapters/controllers/cuentas_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'CuentasController' is never used (60% confidence) |

### `interface_adapters/controllers/estudiante_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 16 | DeadCode | advertencia | Dead code: class 'EstudianteController' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: method 'listar_mis_materias' is never used (60% confidence) |

### `interface_adapters/controllers/invitaciones_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: class 'InvitacionesController' is never used (60% confidence) |
| 18 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |

### `interface_adapters/controllers/invitaciones_grupales_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 20 | DeadCode | advertencia | Dead code: class 'InvitacionesGrupalesController' is never used (60% confidence) |

### `interface_adapters/controllers/perfil_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 10 | DeadCode | advertencia | Dead code: class 'PerfilController' is never used (60% confidence) |

### `interface_adapters/controllers/recuperacion_password_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 11 | DeadCode | advertencia | Dead code: class 'RecuperacionPasswordController' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: method 'solicitar' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'confirmar' is never used (60% confidence) |
| 28 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |

### `interface_adapters/controllers/registro_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: class 'RegistroController' is never used (60% confidence) |

### `interface_adapters/controllers/usuarios_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: class 'UsuariosController' is never used (60% confidence) |

### `interface_adapters/presenters/identidad_presenter.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 13 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 192 | DeadCode | advertencia | Dead code: variable 'access_token' is never used (60% confidence) |
| 193 | DeadCode | advertencia | Dead code: variable 'token_type' is never used (60% confidence) |
| 206 | DeadCode | advertencia | Dead code: function 'presentar_usuario' is never used (60% confidence) |
| 213 | DeadCode | advertencia | Dead code: function 'presentar_cuentas_paginadas' is never used (60% confidence) |
| 231 | DeadCode | advertencia | Dead code: function 'presentar_cuenta_detalle' is never used (60% confidence) |
| 246 | DeadCode | advertencia | Dead code: function 'presentar_comision' is never used (60% confidence) |
| 246 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 246 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 248 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 252 | PEP8 | advertencia | PEP8: E501 line too long (102 > 100 characters) |
| 253 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 253 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 255 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 256 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 257 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 258 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 259 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 260 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 261 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 262 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 263 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 264 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 265 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 271 | DeadCode | advertencia | Dead code: function 'presentar_comisiones_resumen' is never used (60% confidence) |
| 271 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 285 | DeadCode | advertencia | Dead code: function 'presentar_estudiantes' is never used (60% confidence) |
| 290 | DeadCode | advertencia | Dead code: function 'presentar_invitacion' is never used (60% confidence) |
| 301 | DeadCode | advertencia | Dead code: function 'presentar_invitacion_grupal' is never used (60% confidence) |
| 311 | DeadCode | advertencia | Dead code: function 'presentar_invitacion_grupal_estado' is never used (60% confidence) |
| 325 | DeadCode | advertencia | Dead code: function 'presentar_invitacion_preview' is never used (60% confidence) |
| 330 | DeadCode | advertencia | Dead code: function 'presentar_registro' is never used (60% confidence) |
| 342 | DeadCode | advertencia | Dead code: function 'presentar_autoregistro' is never used (60% confidence) |
| 352 | DeadCode | advertencia | Dead code: function 'presentar_materias_autoregistro' is never used (60% confidence) |
| 357 | DeadCode | advertencia | Dead code: function 'presentar_comisiones_autoregistro' is never used (60% confidence) |
| 358 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 364 | DeadCode | advertencia | Dead code: function 'presentar_login' is never used (60% confidence) |
| 369 | DeadCode | advertencia | Dead code: function 'presentar_materias_estudiante' is never used (60% confidence) |

### `publico.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 45 | PEP8 | advertencia | PEP8: E501 line too long (112 > 100 characters) |
| 51 | DeadCode | advertencia | Dead code: variable 'cerrada_por_nombre' is never used (60% confidence) |
| 81 | DeadCode | advertencia | Dead code: class 'ComisionesDeIdentidad' is never used (60% confidence) |
| 90 | DeadCode | advertencia | Dead code: method 'materia_de' is never used (60% confidence) |
| 92 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 93 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 93 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 95 | DeadCode | advertencia | Dead code: method 'horario_de' is never used (60% confidence) |
| 97 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 98 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 98 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 100 | DeadCode | advertencia | Dead code: method 'esta_cerrada' is never used (60% confidence) |
| 102 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 103 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 103 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 105 | DeadCode | advertencia | Dead code: method 'cierre_de' is never used (60% confidence) |
| 107 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 108 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 111 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 111 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 112 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 113 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 114 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 114 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 115 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 115 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 115 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 117 | DeadCode | advertencia | Dead code: method 'de_la_materia' is never used (60% confidence) |
| 122 | DeadCode | advertencia | Dead code: method 'estudiantes_de' is never used (60% confidence) |
| 127 | DeadCode | advertencia | Dead code: method 'destinatarios_de' is never used (60% confidence) |
| 132 | DeadCode | advertencia | Dead code: method 'materia_tiene_comisiones' is never used (60% confidence) |
| 136 | DeadCode | advertencia | Dead code: method 'docente_esta_en_materia' is never used (60% confidence) |
| 140 | DeadCode | advertencia | Dead code: method 'docente_esta_en_comision' is never used (60% confidence) |
| 145 | DeadCode | advertencia | Dead code: class 'CuentasDeIdentidad' is never used (60% confidence) |
| 154 | DeadCode | advertencia | Dead code: method 'es_estudiante' is never used (60% confidence) |
| 166 | DeadCode | advertencia | Dead code: method 'comision_esta_cerrada' is never used (60% confidence) |
| 171 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 172 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 172 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 174 | DeadCode | advertencia | Dead code: method 'datos_de' is never used (60% confidence) |
| 175 | PEP8 | advertencia | PEP8: E501 line too long (110 > 100 characters) |

### `use_cases/_nombres_de_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 5 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 5 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 10 | DeadCode | advertencia | Dead code: function 'con_nombres' is never used (60% confidence) |
| 11 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 11 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 14 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 14 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 17 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 17 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 18 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 18 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 20 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 20 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/activar_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 12 | DeadCode | advertencia | Dead code: class 'ActivarComisionUseCase' is never used (60% confidence) |
| 13 | Spelling | advertencia | Spelling: 'normales' should be 'normals' |
| 19 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 19 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 21 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 22 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 25 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 26 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 27 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/activar_cuenta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'ActivarCuentaUseCase' is never used (60% confidence) |
| 13 | Spelling | advertencia | Spelling: 'normales' should be 'normals' |
| 19 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/asignar_docente_a_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 15 | DeadCode | advertencia | Dead code: class 'AsignarDocenteAComisionUseCase' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 29 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 39 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 40 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 43 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 44 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 46 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 47 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/autoregistrar_docente.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: class 'AutoregistrarDocenteUseCase' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/autoregistrar_estudiante.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'AutoregistrarEstudianteUseCase' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 44 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 46 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/autorizacion_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 12 | DeadCode | advertencia | Dead code: function 'exigir_docente_asignado' is never used (60% confidence) |
| 14 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 20 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 21 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 23 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 25 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/bootstrap_administrador.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: class 'BootstrapAdministradorUseCase' is never used (60% confidence) |
| 14 | Spelling | advertencia | Spelling: 'hace' should be 'have' |

### `use_cases/cambiar_password.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | DeadCode | advertencia | Dead code: class 'CambiarPasswordUseCase' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: attribute 'intentos_restantes' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: attribute 'evento_cuenta_bloqueada' is never used (60% confidence) |

### `use_cases/cerrar_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 18 | DeadCode | advertencia | Dead code: class 'CerrarComisionUseCase' is never used (60% confidence) |
| 29 | PEP8 | advertencia | PEP8: E501 line too long (110 > 100 characters) |
| 36 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 46 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 55 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 56 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 57 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/confirmar_nueva_password.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'ConfirmarNuevaPasswordUseCase' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/crear_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 14 | DeadCode | advertencia | Dead code: class 'CrearComisionUseCase' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 24 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 32 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 32 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 33 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 35 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 35 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 36 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/crear_usuario.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: class 'CrearUsuarioUseCase' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/editar_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 12 | DeadCode | advertencia | Dead code: class 'EditarComisionUseCase' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 19 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 24 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 25 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 28 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 29 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 30 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/editar_cuenta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'EditarCuentaUseCase' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/eliminar_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 13 | DeadCode | advertencia | Dead code: class 'EliminarComisionUseCase' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 25 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 28 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 31 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 32 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 37 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 38 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 39 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/eliminar_cuenta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'EliminarCuentaUseCase' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/generar_invitacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 20 | DeadCode | advertencia | Dead code: class 'GenerarInvitacionUseCase' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 46 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 51 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 52 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 55 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 57 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 58 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 64 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 76 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 76 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 78 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 79 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/generar_invitacion_grupal.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'GenerarInvitacionGrupalUseCase' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 36 | PEP8 | advertencia | PEP8: E501 line too long (105 > 100 characters) |
| 37 | PEP8 | advertencia | PEP8: E501 line too long (136 > 100 characters) |
| 39 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 42 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/iniciar_sesion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 26 | DeadCode | advertencia | Dead code: class 'IniciarSesionUseCase' is never used (60% confidence) |
| 47 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 80 | DeadCode | advertencia | Dead code: attribute 'evento_cuenta_bloqueada' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: attribute 'intentos_restantes' is never used (60% confidence) |

### `use_cases/listar_comisiones_de_materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 7 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 7 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 13 | DeadCode | advertencia | Dead code: class 'ListarComisionesDeMateriaUseCase' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 26 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |

### `use_cases/listar_cuentas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 6.67/10 (< 8.0). Run 'pylint listar_cuentas.py' for details. |
| 10 | DeadCode | advertencia | Dead code: class 'ListarCuentasUseCase' is never used (60% confidence) |
| 17 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/listar_estudiantes_de_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'ListarEstudiantesDeComisionUseCase' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 30 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 31 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 33 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/listar_materias_del_estudiante.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | DeadCode | advertencia | Dead code: class 'ListarMateriasDelEstudianteUseCase' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 49 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 50 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 53 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 55 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: class 'ObtenerComisionUseCase' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 32 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 33 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 35 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 37 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_cuenta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'ObtenerCuentaUseCase' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/obtener_invitacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'ObtenerInvitacionUseCase' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 48 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 49 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 50 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 52 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_ultima_invitacion_grupal.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 27 | DeadCode | advertencia | Dead code: class 'ObtenerUltimaInvitacionGrupalUseCase' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/politica_bloqueo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: function 'es_ultimo_administrador_operativo' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: function 'rechazar_si_bloqueada' is never used (60% confidence) |
| 32 | Spelling | advertencia | Spelling: 'rige' should be 'ridge,' |

### `use_cases/reabrir_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'ReabrirComisionUseCase' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 35 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 38 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 39 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 40 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/registrar_estudiante.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 16 | DeadCode | advertencia | Dead code: class 'RegistrarEstudianteUseCase' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 37 | Spelling | advertencia | Spelling: 'varios' should be 'various' |
| 54 | Spelling | advertencia | Spelling: 'Varios' should be 'Various' |

### `use_cases/registrar_estudiante_con_materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 20 | DeadCode | advertencia | Dead code: variable 'materia_nombre' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: class 'RegistrarEstudianteConMateriaUseCase' is never used (60% confidence) |
| 24 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 47 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 48 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 52 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 54 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 55 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/resetear_password.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: class 'ResetearPasswordUseCase' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/revocar_invitacion_grupal.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'RevocarInvitacionGrupalUseCase' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/solicitar_recuperacion_password.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'SolicitarRecuperacionPasswordUseCase' is never used (60% confidence) |
| 22 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 37 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 40 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
