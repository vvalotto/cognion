# Actividad Evaluativa — CodeGuard

> `quality-agents` 0.4.0, análisis `full`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`codeguard-actividad.json`](../corridas/2026-12-08-78b9179/codeguard-actividad.json).

## Conclusión

**87 errores y 1006 advertencias, y casi todo es ruido de la herramienta.** Quedan **dos
hallazgos menores**: dos funciones que no usa nadie (`ACT-CG-01`) y líneas largas (`ACT-CG-02`).
Ningún módulo supera el límite de complejidad. Los defectos críticos de [`04-diseno.md`](04-diseno.md)
no aparecen acá.

En 4 pasadas Pylint superó el tiempo límite. Se corrió a mano sobre esos módulos, y los imports sin
uso sobre todo el contexto: no apareció nada nuevo.

## Hallazgos clasificados

| Id | Qué informa | Cantidad | Clase | Motivo |
|---|---|---|---|---|
| ACT-CG-01 | `get_event_store` y `get_comision_consulta_port` sin uso (`frameworks/dependencies.py:192` y `:388`) | 2 | Menor | Real: no los llama nadie en `src/`, `tests/` ni `scripts/` |
| ACT-CG-02 | Líneas de más de 100 caracteres | 28 | Menor | Real: 18 docstrings y 10 imports de rutas largas |
| ACT-CG-03 | Resto del código muerto | 743 | Descartada | `vulture` corre archivo por archivo. Sobre todo `src/`, lo demás son 16 rutas de FastAPI |
| ACT-CG-04 | «Could not extract pylint score» en `__init__.py` sin sentencias | 14 | Descartada | Pylint no puntúa un archivo sin sentencias |
| ACT-CG-05 | Pylint superó el tiempo límite | 4 | Descartada | Límite de la herramienta. Verificado a mano |
| ACT-CG-06 | Pylint por debajo de 8 en dos puertos | 2 | Descartada | Un puerto de un método es correcto; el otro avisa por los 7 parámetros del aviso de apertura |
| ACT-CG-07 | Ortografía | 300 | Descartada | Son palabras en español; el diccionario es inglés |

## Resumen por chequeo

| Chequeo | Errores | Advertencias |
|---|---|---|
| PEP8 | 0 | 28 |
| Pylint | 15 | 2 |
| Complexity | 0 | 0 |
| Maintainability | 0 | 0 |
| Types | 0 | 0 |
| Security | 0 | 0 |
| UnusedImports | 3 | 0 |
| DeadCode | 69 | 676 |
| Spelling | 0 | 300 |
| **Total** | **87** | **1006** |

## Por módulo

129 módulos: 114 con observaciones, 1 limpios y 14 `__init__.py` vacíos (afectados solo por `ACT-CG-04`).
`✓` aprobado · `E` errores · `A` advertencias · `·` el chequeo no informó ese módulo.

| Módulo | PEP8 | Pylint | Complexity | Maintainability | Types | Security | UnusedImports | DeadCode | Spelling |
|---|---|---|---|---|---|---|---|---|---|
| `entities/actividad_evaluativa_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A | 43A |
| `entities/actividad_evaluativa_periodo_abierto.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 2A |
| `entities/conduccion_de_pregunta.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 32A |
| `entities/constancia.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9A | 4A |
| `entities/eliminacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 5A |
| `entities/errors.py` | 2A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 43A | 14A |
| `entities/evaluacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11A | 2A |
| `entities/eventos.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 24A | 11A |
| `entities/eventos_base.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9A | 2A |
| `entities/eventos_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 24A | 9A |
| `entities/eventos_registro.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `entities/nombre_de_archivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `entities/participacion_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 3A |
| `entities/ports/actividad_query_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2E 16A | ✓ |
| `entities/ports/canal_tiempo_real_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2E 2A | 1A |
| `entities/ports/comision_consulta_port.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7E 6A | 2A |
| `entities/ports/constancia_pdf_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 2A | ✓ |
| `entities/ports/estudiante_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5E 9A | ✓ |
| `entities/ports/estudiante_evaluaciones_query_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 2A | ✓ |
| `entities/ports/evaluacion_activa_query_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7A | ✓ |
| `entities/ports/evaluacion_estudiante_query_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 2A | ✓ |
| `entities/ports/event_store_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6E 12A | ✓ |
| `entities/ports/materia_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 4A | ✓ |
| `entities/ports/notificacion_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 17E 4A | ✓ |
| `entities/ports/participantes_sesion_query_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 5A | ✓ |
| `entities/ports/pregunta_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11E 16A | 5A |
| `entities/ports/proyecciones_en_vivo_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 12E 14A | 4A |
| `entities/ports/sesiones_en_vivo_query_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2E 12A | ✓ |
| `entities/pregunta_asignada.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 3A | ✓ |
| `entities/puntaje_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `entities/revision_evaluacion.py` | 2A | ✓ | ✓ | ✓ | · | ✓ | ✓ | 19A | 2A |
| `entities/vigencia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/adapters/comision_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | ✓ |
| `frameworks/adapters/constancia_pdf_port_fpdf.py` | 2A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `frameworks/adapters/estudiante_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | ✓ |
| `frameworks/adapters/materia_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `frameworks/adapters/notificacion_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `frameworks/adapters/pregunta_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A | 1A |
| `frameworks/api/actividades_router.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `frameworks/api/eliminacion_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `frameworks/api/evaluaciones_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A |
| `frameworks/api/revision_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A |
| `frameworks/api/schemas.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 164A | 1A |
| `frameworks/api/sesiones_en_vivo_router.py` | 5A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 15A | 4A |
| `frameworks/db/models.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | 1E | 19A | ✓ |
| `frameworks/dependencies.py` | 6A | 1E | ✓ | ✓ | ✓ | ✓ | ✓ | 22A | 2A |
| `frameworks/event_store/sqlalchemy_event_store.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | ✓ |
| `frameworks/repositories/actividad_query_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | ✓ |
| `frameworks/repositories/estudiante_evaluaciones_query_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/repositories/evaluacion_activa_query_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | 2A | ✓ |
| `frameworks/repositories/evaluacion_estudiante_query_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/repositories/participantes_sesion_query_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `frameworks/repositories/proyecciones_en_vivo_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A | 1A |
| `frameworks/repositories/sesiones_en_vivo_query_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | 2A | ✓ |
| `frameworks/websockets/connection_manager.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 2A |
| `frameworks/websockets/websocket_canal_tiempo_real.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/controllers/_contenido_de_evaluacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/actividades_controller.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/controllers/actividades_estudiante_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 4A |
| `interface_adapters/controllers/actividades_query_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `interface_adapters/controllers/canal_en_vivo_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/controllers/conduccion_en_vivo_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `interface_adapters/controllers/constancia_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/eliminacion_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/evaluaciones_controller.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/evaluaciones_estado_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/participaciones_en_vivo_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/revision_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `interface_adapters/controllers/sesiones_en_vivo_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `interface_adapters/controllers/sesiones_en_vivo_listado_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `interface_adapters/controllers/sesiones_en_vivo_query_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `interface_adapters/presenters/actividad_presenter.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 3A |
| `interface_adapters/presenters/constancia_presenter.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/presenters/evaluacion_presenter.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `interface_adapters/presenters/sesion_en_vivo_presenter.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8A | 20A |
| `publico.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | ✓ |
| `use_cases/_comision_abierta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `use_cases/_resolucion_nombres.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `use_cases/autorizar_acceso_sesion_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/autorizar_conexion_canal.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `use_cases/avanzar_siguiente_pregunta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 7A |
| `use_cases/cancelar_sesion_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 9A |
| `use_cases/cerrar_actividad.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `use_cases/cerrar_pregunta_actual.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 4A |
| `use_cases/crear_actividad_periodo_abierto.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `use_cases/crear_sesion_en_vivo.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 4A |
| `use_cases/eliminar_actividad.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/eliminar_sesion_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 5A |
| `use_cases/finalizar_evaluacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `use_cases/finalizar_sesion_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 4A |
| `use_cases/iniciar_evaluacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/iniciar_sesion_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 7A |
| `use_cases/listar_actividades.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/listar_actividades_visibles.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 1A |
| `use_cases/listar_participantes.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `use_cases/listar_sesiones_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `use_cases/modificar_periodo_disponibilidad.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/modificar_titulo_actividad.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/mostrar_opciones_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 7A |
| `use_cases/obtener_actividad.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/obtener_constancia_evaluacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `use_cases/obtener_encabezado_de_constancia.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `use_cases/obtener_estado_sesion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 33A |
| `use_cases/obtener_ranking.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `use_cases/obtener_revision_evaluacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `use_cases/pregunta_presentada.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `use_cases/reanudar_evaluacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/registrar_respuesta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/responder_pregunta_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 8A |
| `use_cases/sesiones_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 1A |
| `use_cases/suspender_evaluacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `use_cases/unirse_a_sesion_en_vivo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/verificar_autorizacion_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | 1A |
| `use_cases/verificar_vencimientos.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 2A |

Módulos limpios: `frameworks/api/constancia_router.py`.

## Detalle

### `entities/actividad_evaluativa_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 71 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 84 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 103 | DeadCode | advertencia | Dead code: method 'reconstruir' is never used (60% confidence) |
| 116 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 118 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 119 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 121 | DeadCode | advertencia | Dead code: method 'validar_para_unirse' is never used (60% confidence) |
| 131 | DeadCode | advertencia | Dead code: method 'cancelar' is never used (60% confidence) |
| 142 | DeadCode | advertencia | Dead code: method 'finalizar' is never used (60% confidence) |
| 155 | DeadCode | advertencia | Dead code: method 'validar_para_responder' is never used (60% confidence) |
| 171 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 173 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 174 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 175 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 176 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 179 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 181 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 182 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 185 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 187 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 188 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 189 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 193 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 200 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 201 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 202 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 203 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 204 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 205 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 206 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 206 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 207 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 208 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 209 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 210 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 215 | Spelling | advertencia | Spelling: 'inicial' should be 'initial,' |
| 227 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 228 | Spelling | advertencia | Spelling: 'inicial' should be 'initial,' |
| 229 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 230 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 231 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 232 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 242 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 244 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 244 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 246 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 248 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 249 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 251 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `entities/actividad_evaluativa_periodo_abierto.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 56 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 73 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 97 | DeadCode | advertencia | Dead code: method 'reconstruir' is never used (60% confidence) |
| 115 | DeadCode | advertencia | Dead code: method 'modificar_periodo' is never used (60% confidence) |
| 126 | DeadCode | advertencia | Dead code: method 'modificar_titulo' is never used (60% confidence) |
| 134 | DeadCode | advertencia | Dead code: method 'cerrar' is never used (60% confidence) |
| 164 | Spelling | advertencia | Spelling: 'inicial' should be 'initial,' |

### `entities/conduccion_de_pregunta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 4 | PEP8 | advertencia | PEP8: E501 line too long (102 > 100 characters) |
| 36 | DeadCode | advertencia | Dead code: class 'ConduccionDePregunta' is never used (60% confidence) |
| 44 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 46 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 60 | DeadCode | advertencia | Dead code: method 'iniciar' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: method 'avanzar' is never used (60% confidence) |
| 100 | DeadCode | advertencia | Dead code: method 'mostrar_opciones' is never used (60% confidence) |
| 115 | DeadCode | advertencia | Dead code: method 'cerrar_pregunta' is never used (60% confidence) |
| 120 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 121 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 123 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 124 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 125 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 128 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 132 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 138 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 139 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 140 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 143 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 145 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 146 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 147 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 148 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 149 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 149 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 150 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 153 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 155 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 156 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 157 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 158 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 161 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 163 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 164 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 165 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 166 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 167 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 168 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `entities/constancia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 29 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 45 | DeadCode | advertencia | Dead code: variable 'finalizada' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: variable 'generada' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: variable 'preguntas' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: class 'ConstanciaGenerada' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'contenido' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: variable 'nombre_archivo' is never used (60% confidence) |
| 75 | PEP8 | advertencia | PEP8: E501 line too long (111 > 100 characters) |
| 80 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 84 | DeadCode | advertencia | Dead code: function 'armar_constancia' is never used (60% confidence) |
| 94 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 94 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `entities/eliminacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 4 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 23 | DeadCode | advertencia | Dead code: function 'eliminar_actividad' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: function 'admite_aviso_de_eliminacion' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: function 'eliminar_sesion' is never used (60% confidence) |
| 42 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 47 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 48 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 49 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `entities/errors.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'ConcurrenciaOptimistaError' is never used (60% confidence) |
| 18 | Spelling | advertencia | Spelling: 'doble' should be 'double' |
| 19 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 42 | DeadCode | advertencia | Dead code: class 'MateriaNoExiste' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: class 'MateriaNoAutorizada' is never used (60% confidence) |
| 65 | DeadCode | advertencia | Dead code: class 'RespuestaConFormaInvalida' is never used (60% confidence) |
| 69 | DeadCode | advertencia | Dead code: class 'PreguntasInsuficientes' is never used (60% confidence) |
| 70 | Spelling | advertencia | Spelling: 'excede' should be 'exceed' |
| 82 | DeadCode | advertencia | Dead code: class 'PeriodoInvalido' is never used (60% confidence) |
| 90 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 95 | DeadCode | advertencia | Dead code: class 'CantidadIntentosInvalida' is never used (60% confidence) |
| 102 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 107 | DeadCode | advertencia | Dead code: class 'ActividadNoExiste' is never used (60% confidence) |
| 116 | DeadCode | advertencia | Dead code: class 'NoSePuedeAcortarConEvaluacionesActivas' is never used (60% confidence) |
| 124 | Spelling | advertencia | Spelling: 'momento' should be 'memento' |
| 128 | DeadCode | advertencia | Dead code: class 'ActividadYaCerrada' is never used (60% confidence) |
| 137 | DeadCode | advertencia | Dead code: class 'EstudianteNoExiste' is never used (60% confidence) |
| 146 | DeadCode | advertencia | Dead code: class 'FueraDePeriodo' is never used (60% confidence) |
| 154 | Spelling | advertencia | Spelling: 'momento' should be 'memento' |
| 159 | DeadCode | advertencia | Dead code: class 'EvaluacionNoExiste' is never used (60% confidence) |
| 168 | DeadCode | advertencia | Dead code: class 'PreguntaNoAsignada' is never used (60% confidence) |
| 181 | DeadCode | advertencia | Dead code: class 'IntentosAgotados' is never used (60% confidence) |
| 194 | DeadCode | advertencia | Dead code: class 'EvaluacionSuspendida' is never used (60% confidence) |
| 195 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 205 | DeadCode | advertencia | Dead code: class 'EvaluacionYaFinalizada' is never used (60% confidence) |
| 206 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 214 | DeadCode | advertencia | Dead code: class 'EvaluacionYaSuspendida' is never used (60% confidence) |
| 215 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 223 | DeadCode | advertencia | Dead code: class 'EvaluacionNoSuspendida' is never used (60% confidence) |
| 224 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 234 | DeadCode | advertencia | Dead code: class 'EvaluacionNoFinalizada' is never used (60% confidence) |
| 235 | Spelling | advertencia | Spelling: 'requiere' should be 'require' |
| 246 | DeadCode | advertencia | Dead code: class 'ComisionNoExiste' is never used (60% confidence) |
| 247 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 255 | DeadCode | advertencia | Dead code: class 'ComisionCerrada' is never used (60% confidence) |
| 256 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 258 | DeadCode | advertencia | Dead code: variable 'codigo' is never used (60% confidence) |
| 266 | DeadCode | advertencia | Dead code: class 'TiempoLimiteInvalido' is never used (60% confidence) |
| 273 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 278 | DeadCode | advertencia | Dead code: class 'SesionNoExiste' is never used (60% confidence) |
| 287 | DeadCode | advertencia | Dead code: class 'SesionYaFinalizada' is never used (60% confidence) |
| 296 | DeadCode | advertencia | Dead code: class 'SesionYaIniciada' is never used (60% confidence) |
| 305 | DeadCode | advertencia | Dead code: class 'SesionNoEnCurso' is never used (60% confidence) |
| 314 | DeadCode | advertencia | Dead code: class 'OpcionesYaMostradas' is never used (60% confidence) |
| 325 | DeadCode | advertencia | Dead code: class 'ParticipacionNoExiste' is never used (60% confidence) |
| 326 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 337 | DeadCode | advertencia | Dead code: class 'PreguntaNoActual' is never used (60% confidence) |
| 349 | DeadCode | advertencia | Dead code: class 'OpcionesNoMostradasTodavia' is never used (60% confidence) |
| 361 | DeadCode | advertencia | Dead code: class 'PreguntaYaCerrada' is never used (60% confidence) |
| 370 | DeadCode | advertencia | Dead code: class 'TiempoAgotado' is never used (60% confidence) |
| 383 | DeadCode | advertencia | Dead code: class 'RespuestaYaRegistrada' is never used (60% confidence) |
| 395 | DeadCode | advertencia | Dead code: class 'PreguntaActualNoCerrada' is never used (60% confidence) |
| 404 | DeadCode | advertencia | Dead code: class 'NoQuedanPreguntas' is never used (60% confidence) |
| 413 | DeadCode | advertencia | Dead code: class 'RankingNoDisponible' is never used (60% confidence) |
| 424 | DeadCode | advertencia | Dead code: class 'ComisionRequerida' is never used (60% confidence) |
| 432 | DeadCode | advertencia | Dead code: class 'ComisionNoAutorizada' is never used (60% confidence) |
| 441 | DeadCode | advertencia | Dead code: class 'SesionYaCancelada' is never used (60% confidence) |
| 450 | DeadCode | advertencia | Dead code: class 'SinParticipantes' is never used (60% confidence) |
| 461 | DeadCode | advertencia | Dead code: class 'ActividadConEvaluaciones' is never used (60% confidence) |

### `entities/evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 52 | Spelling | advertencia | Spelling: 'Inmutable' should be 'Immutable,' |
| 78 | DeadCode | advertencia | Dead code: variable 'iniciada_en' is never used (60% confidence) |
| 81 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 93 | DeadCode | advertencia | Dead code: method 'armar_preguntas_asignadas' is never used (60% confidence) |
| 105 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 126 | DeadCode | advertencia | Dead code: method 'reconstruir' is never used (60% confidence) |
| 141 | DeadCode | advertencia | Dead code: method 'registrar_respuesta' is never used (60% confidence) |
| 165 | DeadCode | advertencia | Dead code: method 'suspender' is never used (60% confidence) |
| 172 | DeadCode | advertencia | Dead code: method 'reanudar' is never used (60% confidence) |
| 179 | DeadCode | advertencia | Dead code: method 'finalizar' is never used (60% confidence) |
| 216 | DeadCode | advertencia | Dead code: method 'respuesta_vigente_de' is never used (60% confidence) |
| 257 | Spelling | advertencia | Spelling: 'inicial' should be 'initial,' |
| 286 | DeadCode | advertencia | Dead code: attribute 'finalizada_en' is never used (60% confidence) |

### `entities/eventos.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 40 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 42 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 45 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 61 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 83 | Spelling | advertencia | Spelling: 'posible' should be 'possible' |
| 91 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 93 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 96 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 104 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 118 | Spelling | advertencia | Spelling: 'posible' should be 'possible' |
| 127 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 129 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 132 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 140 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 150 | DeadCode | advertencia | Dead code: class 'ActividadEvaluativaCerrada' is never used (60% confidence) |
| 154 | Spelling | advertencia | Spelling: 'posible' should be 'possible' |
| 156 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 177 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 179 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 182 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 192 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 219 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 221 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 224 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 236 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 263 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 265 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 268 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 276 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 286 | DeadCode | advertencia | Dead code: class 'EvaluacionReanudada' is never used (60% confidence) |
| 306 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 308 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 311 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 319 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 329 | DeadCode | advertencia | Dead code: class 'ActividadEvaluativaEliminada' is never used (60% confidence) |

### `entities/eventos_base.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: function 'preguntas_a_payload' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: function 'preguntas_desde_payload' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: class 'EventoDeDominio' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 28 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 30 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: class 'HechoSinDatos' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 45 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 48 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |

### `entities/eventos_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 31 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 33 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 36 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 72 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 74 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 77 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 85 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 110 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 112 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 115 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 128 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 155 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 157 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 160 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 173 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 190 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 199 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 201 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 204 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 214 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 230 | Spelling | advertencia | Spelling: 'persisten' should be 'persistent' |
| 238 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 240 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 243 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 252 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 263 | DeadCode | advertencia | Dead code: class 'SesionEnVivoFinalizada' is never used (60% confidence) |
| 273 | DeadCode | advertencia | Dead code: class 'SesionEnVivoCancelada' is never used (60% confidence) |
| 293 | DeadCode | advertencia | Dead code: property 'instante' is never used (60% confidence) |
| 295 | Spelling | advertencia | Spelling: 'Momento' should be 'Memento' |
| 298 | DeadCode | advertencia | Dead code: method 'a_payload' is never used (60% confidence) |
| 311 | DeadCode | advertencia | Dead code: method 'desde_payload' is never used (60% confidence) |
| 326 | DeadCode | advertencia | Dead code: class 'SesionEnVivoEliminada' is never used (60% confidence) |

### `entities/eventos_registro.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 56 | DeadCode | advertencia | Dead code: function 'para_almacenar' is never used (60% confidence) |
| 77 | DeadCode | advertencia | Dead code: function 'historia' is never used (60% confidence) |

### `entities/nombre_de_archivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 9 | DeadCode | advertencia | Dead code: function 'nombre_de_archivo' is never used (60% confidence) |

### `entities/participacion_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | Spelling | advertencia | Spelling: 'inmutable' should be 'immutable,' |
| 25 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |
| 44 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: method 'unirse' is never used (60% confidence) |
| 67 | DeadCode | advertencia | Dead code: property 'puntaje_acumulado' is never used (60% confidence) |
| 77 | DeadCode | advertencia | Dead code: method 'responder' is never used (60% confidence) |
| 101 | DeadCode | advertencia | Dead code: method 'reconstruir' is never used (60% confidence) |
| 117 | Spelling | advertencia | Spelling: 'inicial' should be 'initial,' |

### `entities/ports/actividad_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: variable 'titulo' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: variable 'fecha_apertura' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'fecha_cierre' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'cantidad_intentos_permitidos' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'cerrada_manualmente' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'cantidad_evaluaciones_activas' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'cantidad_evaluaciones_finalizadas' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'comisiones_ids' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: class 'ActividadQueryPort' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: method 'listar_por_materia' is never used (60% confidence) |
| 46 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 53 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |
| 54 | DeadCode | error | Dead code: variable 'actividad_id' is never used (100% confidence) |

### `entities/ports/canal_tiempo_real_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'CanalTiempoRealPort' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'publicar' is never used (60% confidence) |
| 19 | DeadCode | error | Dead code: variable 'mensaje' is never used (100% confidence) |
| 19 | DeadCode | error | Dead code: variable 'sesion_id' is never used (100% confidence) |
| 23 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |

### `entities/ports/comision_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 17 | DeadCode | advertencia | Dead code: class 'ComisionConsultaPort' is never used (60% confidence) |
| 18 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 20 | DeadCode | advertencia | Dead code: method 'obtener_materia_id' is never used (60% confidence) |
| 21 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 24 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_materia' is never used (60% confidence) |
| 25 | DeadCode | error | Dead code: variable 'docente_id' is never used (100% confidence) |
| 25 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_comision' is never used (60% confidence) |
| 34 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 34 | DeadCode | error | Dead code: variable 'docente_id' is never used (100% confidence) |
| 41 | DeadCode | advertencia | Dead code: method 'obtener_horario' is never used (60% confidence) |
| 42 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 43 | PEP8 | advertencia | PEP8: E501 line too long (105 > 100 characters) |
| 45 | DeadCode | advertencia | Dead code: method 'esta_cerrada' is never used (60% confidence) |
| 46 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |

### `entities/ports/constancia_pdf_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 10 | DeadCode | advertencia | Dead code: class 'ConstanciaPdfPort' is never used (60% confidence) |
| 13 | DeadCode | advertencia | Dead code: method 'generar' is never used (60% confidence) |
| 14 | DeadCode | error | Dead code: variable 'constancia' is never used (100% confidence) |

### `entities/ports/estudiante_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: variable 'email' is never used (60% confidence) |
| 20 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: class 'EstudianteConsultaPort' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: method 'existe' is never used (60% confidence) |
| 27 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'obtener_comision_id' is never used (60% confidence) |
| 31 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |
| 39 | DeadCode | advertencia | Dead code: method 'obtener_nombres' is never used (60% confidence) |
| 40 | DeadCode | error | Dead code: variable 'ids' is never used (100% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'obtener_datos' is never used (60% confidence) |
| 49 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |
| 52 | DeadCode | advertencia | Dead code: method 'comision_esta_cerrada' is never used (60% confidence) |
| 53 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |

### `entities/ports/estudiante_evaluaciones_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 6.67/10 (< 8.0). Run 'pylint estudiante_evaluaciones_query_port.py' for details. |
| 15 | DeadCode | advertencia | Dead code: class 'EstudianteEvaluacionesQueryPort' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'tiene_evaluaciones_iniciadas' is never used (60% confidence) |
| 19 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |

### `entities/ports/evaluacion_activa_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 24 | DeadCode | advertencia | Dead code: variable 'evaluacion_id' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'actividad_id' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'ultima_actividad_en' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: class 'EvaluacionActivaQueryPort' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'listar_no_finalizadas' is never used (60% confidence) |

### `entities/ports/evaluacion_estudiante_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'EvaluacionEstudianteQueryPort' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'existentes_finalizadas' is never used (60% confidence) |
| 19 | DeadCode | error | Dead code: variable 'evaluacion_ids' is never used (100% confidence) |

### `entities/ports/event_store_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | DeadCode | advertencia | Dead code: variable 'event_type' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: variable 'payload' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'schema_version' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'sequence_number' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'event_type' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'payload' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'occurred_at' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: variable 'schema_version' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: class 'EventStorePort' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: method 'append' is never used (60% confidence) |
| 49 | DeadCode | error | Dead code: variable 'aggregate_type' is never used (100% confidence) |
| 50 | DeadCode | error | Dead code: variable 'aggregate_id' is never used (100% confidence) |
| 51 | DeadCode | error | Dead code: variable 'expected_sequence_number' is never used (100% confidence) |
| 52 | DeadCode | error | Dead code: variable 'events' is never used (100% confidence) |
| 63 | DeadCode | advertencia | Dead code: method 'load' is never used (60% confidence) |
| 64 | DeadCode | error | Dead code: variable 'aggregate_id' is never used (100% confidence) |
| 64 | DeadCode | error | Dead code: variable 'aggregate_type' is never used (100% confidence) |

### `entities/ports/materia_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 20 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: class 'MateriaConsultaPort' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |
| 27 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |

### `entities/ports/notificacion_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 7.50/10 (< 8.0). Run 'pylint notificacion_port.py' for details. |
| 21 | DeadCode | advertencia | Dead code: class 'NotificacionPort' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: method 'notificar_apertura' is never used (60% confidence) |
| 27 | DeadCode | error | Dead code: variable 'actividad_id' is never used (100% confidence) |
| 28 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 29 | DeadCode | error | Dead code: variable 'materia_nombre' is never used (100% confidence) |
| 30 | DeadCode | error | Dead code: variable 'titulo' is never used (100% confidence) |
| 31 | DeadCode | error | Dead code: variable 'fecha_apertura' is never used (100% confidence) |
| 32 | DeadCode | error | Dead code: variable 'fecha_cierre' is never used (100% confidence) |
| 33 | DeadCode | error | Dead code: variable 'comisiones_ids' is never used (100% confidence) |
| 47 | DeadCode | advertencia | Dead code: method 'notificar_cierre' is never used (60% confidence) |
| 50 | DeadCode | error | Dead code: variable 'actividad_id' is never used (100% confidence) |
| 51 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 52 | DeadCode | error | Dead code: variable 'materia_nombre' is never used (100% confidence) |
| 53 | DeadCode | error | Dead code: variable 'titulo' is never used (100% confidence) |
| 54 | DeadCode | error | Dead code: variable 'comisiones_ids' is never used (100% confidence) |
| 68 | DeadCode | advertencia | Dead code: method 'notificar_eliminacion' is never used (60% confidence) |
| 71 | DeadCode | error | Dead code: variable 'actividad_id' is never used (100% confidence) |
| 72 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 73 | DeadCode | error | Dead code: variable 'materia_nombre' is never used (100% confidence) |
| 74 | DeadCode | error | Dead code: variable 'titulo' is never used (100% confidence) |
| 75 | DeadCode | error | Dead code: variable 'comisiones_ids' is never used (100% confidence) |

### `entities/ports/participantes_sesion_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 25 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'unido_en' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: class 'ParticipantesSesionQueryPort' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |
| 34 | DeadCode | error | Dead code: variable 'sesion_id' is never used (100% confidence) |

### `entities/ports/pregunta_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 28 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'tipo' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'es_correcta' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'clave_de_histograma' is never used (60% confidence) |
| 48 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 54 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: variable 'contenido_correcto' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: variable 'como_texto' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: class 'PreguntaConsultaPort' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: method 'contar_activas_por_materia' is never used (60% confidence) |
| 65 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 65 | DeadCode | error | Dead code: variable 'tema' is never used (100% confidence) |
| 65 | DeadCode | error | Dead code: variable 'unidad' is never used (100% confidence) |
| 74 | DeadCode | advertencia | Dead code: method 'listar_ids_activas_por_materia' is never used (60% confidence) |
| 76 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 76 | DeadCode | error | Dead code: variable 'tema' is never used (100% confidence) |
| 76 | DeadCode | error | Dead code: variable 'unidad' is never used (100% confidence) |
| 80 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 85 | DeadCode | advertencia | Dead code: method 'corregir' is never used (60% confidence) |
| 86 | DeadCode | error | Dead code: variable 'contenido' is never used (100% confidence) |
| 86 | DeadCode | error | Dead code: variable 'pregunta_id' is never used (100% confidence) |
| 91 | Spelling | advertencia | Spelling: 'momento' should be 'memento' |
| 92 | Spelling | advertencia | Spelling: 'inmutable' should be 'immutable,' |
| 96 | DeadCode | advertencia | Dead code: method 'obtener_detalle_correccion' is never used (60% confidence) |
| 97 | DeadCode | error | Dead code: variable 'pregunta_id' is never used (100% confidence) |
| 106 | DeadCode | advertencia | Dead code: method 'obtener_contenido' is never used (60% confidence) |
| 107 | DeadCode | error | Dead code: variable 'pregunta_id' is never used (100% confidence) |
| 115 | DeadCode | advertencia | Dead code: method 'obtener_niveles' is never used (60% confidence) |
| 116 | DeadCode | error | Dead code: variable 'pregunta_id' is never used (100% confidence) |

### `entities/ports/proyecciones_en_vivo_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 5 | Spelling | advertencia | Spelling: 'momento' should be 'memento' |
| 28 | DeadCode | advertencia | Dead code: variable 'posicion' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'puntaje_acumulado' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'opcion' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: variable 'cantidad' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: class 'ProyeccionesEnVivoPort' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: method 'inicializar_participante' is never used (60% confidence) |
| 46 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |
| 46 | DeadCode | error | Dead code: variable 'sesion_id' is never used (100% confidence) |
| 47 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 49 | DeadCode | advertencia | Dead code: method 'registrar_respuesta' is never used (60% confidence) |
| 52 | DeadCode | error | Dead code: variable 'sesion_id' is never used (100% confidence) |
| 53 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |
| 54 | DeadCode | error | Dead code: variable 'pregunta_id' is never used (100% confidence) |
| 55 | DeadCode | error | Dead code: variable 'opcion' is never used (100% confidence) |
| 56 | DeadCode | error | Dead code: variable 'puntaje' is never used (100% confidence) |
| 61 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 61 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 65 | DeadCode | advertencia | Dead code: method 'descartar_pendientes' is never used (60% confidence) |
| 70 | DeadCode | advertencia | Dead code: class 'ProyeccionesEnVivoQueryPort' is never used (60% confidence) |
| 73 | DeadCode | advertencia | Dead code: method 'ranking' is never used (60% confidence) |
| 74 | DeadCode | error | Dead code: variable 'sesion_id' is never used (100% confidence) |
| 81 | DeadCode | advertencia | Dead code: method 'distribucion' is never used (60% confidence) |
| 82 | DeadCode | error | Dead code: variable 'pregunta_id' is never used (100% confidence) |
| 82 | DeadCode | error | Dead code: variable 'sesion_id' is never used (100% confidence) |
| 85 | DeadCode | advertencia | Dead code: method 'cantidad_respuestas' is never used (60% confidence) |
| 86 | DeadCode | error | Dead code: variable 'pregunta_id' is never used (100% confidence) |
| 86 | DeadCode | error | Dead code: variable 'sesion_id' is never used (100% confidence) |

### `entities/ports/sesiones_en_vivo_query_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 27 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'tiempo_limite_por_pregunta_segundos' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'creada_en' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'materia_nombre' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: class 'SesionesEnVivoQueryPort' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |
| 44 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 44 | DeadCode | error | Dead code: variable 'estados' is never used (100% confidence) |

### `entities/pregunta_asignada.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 9 | DeadCode | advertencia | Dead code: class 'PreguntaAsignada' is never used (60% confidence) |
| 13 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 14 | DeadCode | advertencia | Dead code: variable 'orden' is never used (60% confidence) |

### `entities/puntaje_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 4 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |
| 25 | DeadCode | advertencia | Dead code: class 'NivelesDePregunta' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: function 'calcular_puntaje' is never used (60% confidence) |
| 55 | Spelling | advertencia | Spelling: 'ser' should be 'set' |

### `entities/revision_evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 22 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 24 | PEP8 | advertencia | PEP8: E501 line too long (104 > 100 characters) |
| 25 | PEP8 | advertencia | PEP8: E501 line too long (108 > 100 characters) |
| 28 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'orden' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'respondida' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'contenido_propio' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'es_correcta' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'contenido_correcto' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'texto_propio' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'texto_correcto' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: class 'RevisionEvaluacion' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: variable 'evaluacion_id' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: variable 'cantidad_correctas' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: variable 'cantidad_incorrectas' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: variable 'detalle' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: variable 'actividad_id' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |

### `entities/vigencia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 25 | DeadCode | advertencia | Dead code: function 'rechazar_actividad_eliminada' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: function 'rechazar_sesion_eliminada' is never used (60% confidence) |

### `frameworks/adapters/comision_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 25 | DeadCode | advertencia | Dead code: method 'obtener_materia_id' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_materia' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_comision' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: method 'obtener_horario' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_comisiones' is never used (60% confidence) |

### `frameworks/adapters/constancia_pdf_port_fpdf.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 4 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 5 | PEP8 | advertencia | PEP8: E501 line too long (113 > 100 characters) |
| 59 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 132 | DeadCode | advertencia | Dead code: class 'ConstanciaPdfPortFpdf' is never used (60% confidence) |
| 135 | DeadCode | advertencia | Dead code: method 'generar' is never used (60% confidence) |

### `frameworks/adapters/estudiante_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 27 | DeadCode | advertencia | Dead code: method 'existe' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'obtener_comision_id' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: method 'obtener_nombres' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: method 'obtener_datos' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_estudiantes' is never used (60% confidence) |

### `frameworks/adapters/materia_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 34 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_materias' is never used (60% confidence) |

### `frameworks/adapters/notificacion_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 24 | DeadCode | advertencia | Dead code: method 'notificar_apertura' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: method 'notificar_cierre' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: method 'notificar_eliminacion' is never used (60% confidence) |
| 72 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_notificaciones' is never used (60% confidence) |

### `frameworks/adapters/pregunta_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 39 | DeadCode | advertencia | Dead code: method 'contar_activas_por_materia' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: method 'listar_ids_activas_por_materia' is never used (60% confidence) |
| 52 | Spelling | advertencia | Spelling: 'valide' should be 'valid' |
| 66 | DeadCode | advertencia | Dead code: method 'obtener_detalle_correccion' is never used (60% confidence) |
| 78 | DeadCode | advertencia | Dead code: method 'obtener_contenido' is never used (60% confidence) |
| 87 | DeadCode | advertencia | Dead code: method 'obtener_niveles' is never used (60% confidence) |
| 98 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_preguntas' is never used (60% confidence) |

### `frameworks/api/actividades_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 62 | DeadCode | advertencia | Dead code: function 'listar_mis_actividades' is never used (60% confidence) |
| 109 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |

### `frameworks/api/eliminacion_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 41 | DeadCode | advertencia | Dead code: function 'eliminar_sesion_en_vivo' is never used (60% confidence) |

### `frameworks/api/evaluaciones_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 49 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 68 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 88 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 106 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 124 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/revision_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 48 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/schemas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | DeadCode | advertencia | Dead code: class 'CrearActividadRequest' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'fecha_apertura' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'fecha_cierre' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'cantidad_intentos_permitidos' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'titulo' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'comisiones_ids' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: class 'ActividadResponse' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 47 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: variable 'fecha_apertura' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: variable 'fecha_cierre' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: variable 'cantidad_intentos_permitidos' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: variable 'cerrada_manualmente' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: variable 'titulo' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: variable 'comisiones_ids' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: class 'ActividadResumenResponse' is never used (60% confidence) |
| 66 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 67 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 68 | DeadCode | advertencia | Dead code: variable 'titulo' is never used (60% confidence) |
| 69 | DeadCode | advertencia | Dead code: variable 'fecha_apertura' is never used (60% confidence) |
| 70 | DeadCode | advertencia | Dead code: variable 'fecha_cierre' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 72 | DeadCode | advertencia | Dead code: variable 'cantidad_intentos_permitidos' is never used (60% confidence) |
| 73 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 74 | DeadCode | advertencia | Dead code: variable 'cerrada_manualmente' is never used (60% confidence) |
| 75 | DeadCode | advertencia | Dead code: variable 'cantidad_evaluaciones_activas' is never used (60% confidence) |
| 76 | DeadCode | advertencia | Dead code: variable 'cantidad_evaluaciones_finalizadas' is never used (60% confidence) |
| 77 | DeadCode | advertencia | Dead code: variable 'comisiones_ids' is never used (60% confidence) |
| 78 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 79 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: class 'ActividadVisibleResponse' is never used (60% confidence) |
| 85 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 86 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 87 | DeadCode | advertencia | Dead code: variable 'titulo' is never used (60% confidence) |
| 88 | DeadCode | advertencia | Dead code: variable 'fecha_apertura' is never used (60% confidence) |
| 89 | DeadCode | advertencia | Dead code: variable 'fecha_cierre' is never used (60% confidence) |
| 90 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 91 | DeadCode | advertencia | Dead code: variable 'evaluacion_id' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: variable 'comision_cerrada' is never used (60% confidence) |
| 95 | DeadCode | advertencia | Dead code: class 'ModificarPeriodoDisponibilidadRequest' is never used (60% confidence) |
| 98 | DeadCode | advertencia | Dead code: variable 'nueva_fecha_cierre' is never used (60% confidence) |
| 103 | DeadCode | advertencia | Dead code: class 'ModificarTituloRequest' is never used (60% confidence) |
| 106 | DeadCode | advertencia | Dead code: variable 'nuevo_titulo' is never used (60% confidence) |
| 109 | DeadCode | advertencia | Dead code: class 'IniciarEvaluacionRequest' is never used (60% confidence) |
| 112 | DeadCode | advertencia | Dead code: variable 'actividad_id' is never used (60% confidence) |
| 120 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 123 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 124 | DeadCode | advertencia | Dead code: variable 'orden' is never used (60% confidence) |
| 125 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 126 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 137 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 138 | DeadCode | advertencia | Dead code: variable 'contenido' is never used (60% confidence) |
| 141 | DeadCode | advertencia | Dead code: class 'EvaluacionResponse' is never used (60% confidence) |
| 150 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 151 | DeadCode | advertencia | Dead code: variable 'actividad_id' is never used (60% confidence) |
| 152 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 153 | DeadCode | advertencia | Dead code: variable 'preguntas_asignadas' is never used (60% confidence) |
| 154 | DeadCode | advertencia | Dead code: variable 'preguntas_respondidas' is never used (60% confidence) |
| 155 | DeadCode | advertencia | Dead code: variable 'respuestas_confirmadas' is never used (60% confidence) |
| 156 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 157 | DeadCode | advertencia | Dead code: variable 'iniciada_en' is never used (60% confidence) |
| 160 | DeadCode | advertencia | Dead code: class 'RegistrarRespuestaRequest' is never used (60% confidence) |
| 163 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 164 | DeadCode | advertencia | Dead code: variable 'contenido' is never used (60% confidence) |
| 167 | DeadCode | advertencia | Dead code: class 'RespuestaResponse' is never used (60% confidence) |
| 174 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 175 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 176 | DeadCode | advertencia | Dead code: variable 'numero_intento' is never used (60% confidence) |
| 177 | DeadCode | advertencia | Dead code: variable 'confirmada_en' is never used (60% confidence) |
| 187 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 188 | DeadCode | advertencia | Dead code: variable 'orden' is never used (60% confidence) |
| 189 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 190 | DeadCode | advertencia | Dead code: variable 'respondida' is never used (60% confidence) |
| 191 | DeadCode | advertencia | Dead code: variable 'contenido_propio' is never used (60% confidence) |
| 192 | DeadCode | advertencia | Dead code: variable 'es_correcta' is never used (60% confidence) |
| 193 | DeadCode | advertencia | Dead code: variable 'contenido_correcto' is never used (60% confidence) |
| 194 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 197 | DeadCode | advertencia | Dead code: class 'RevisionEvaluacionResponse' is never used (60% confidence) |
| 200 | DeadCode | advertencia | Dead code: variable 'evaluacion_id' is never used (60% confidence) |
| 201 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 202 | DeadCode | advertencia | Dead code: variable 'cantidad_correctas' is never used (60% confidence) |
| 203 | DeadCode | advertencia | Dead code: variable 'cantidad_incorrectas' is never used (60% confidence) |
| 204 | DeadCode | advertencia | Dead code: variable 'detalle' is never used (60% confidence) |
| 207 | DeadCode | advertencia | Dead code: class 'CrearSesionEnVivoRequest' is never used (60% confidence) |
| 214 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 215 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 216 | DeadCode | advertencia | Dead code: variable 'tiempo_limite_por_pregunta_segundos' is never used (60% confidence) |
| 217 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 219 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 223 | DeadCode | advertencia | Dead code: class 'SesionEnVivoResponse' is never used (60% confidence) |
| 226 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 227 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 228 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 229 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 230 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 231 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 232 | DeadCode | advertencia | Dead code: variable 'tiempo_limite_por_pregunta_segundos' is never used (60% confidence) |
| 233 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 234 | DeadCode | advertencia | Dead code: variable 'pregunta_actual_indice' is never used (60% confidence) |
| 238 | DeadCode | advertencia | Dead code: class 'ParticipacionEnVivoResponse' is never used (60% confidence) |
| 241 | DeadCode | advertencia | Dead code: variable 'sesion_id' is never used (60% confidence) |
| 242 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 243 | DeadCode | advertencia | Dead code: variable 'unido_en' is never used (60% confidence) |
| 246 | DeadCode | advertencia | Dead code: class 'ResponderEnVivoRequest' is never used (60% confidence) |
| 253 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 254 | DeadCode | advertencia | Dead code: variable 'contenido' is never used (60% confidence) |
| 257 | DeadCode | advertencia | Dead code: class 'RespuestaEnVivoResponse' is never used (60% confidence) |
| 260 | DeadCode | advertencia | Dead code: variable 'es_correcta' is never used (60% confidence) |
| 261 | DeadCode | advertencia | Dead code: variable 'puntaje' is never used (60% confidence) |
| 262 | DeadCode | advertencia | Dead code: variable 'puntaje_acumulado' is never used (60% confidence) |
| 268 | DeadCode | advertencia | Dead code: variable 'contenido' is never used (60% confidence) |
| 269 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 270 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 276 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 277 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 278 | DeadCode | advertencia | Dead code: variable 'tipo' is never used (60% confidence) |
| 279 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 280 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 283 | DeadCode | advertencia | Dead code: class 'EstadoSesionEnVivoResponse' is never used (60% confidence) |
| 286 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 287 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 288 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 289 | DeadCode | advertencia | Dead code: variable 'tiempo_limite_por_pregunta_segundos' is never used (60% confidence) |
| 290 | DeadCode | advertencia | Dead code: variable 'pregunta_actual_indice' is never used (60% confidence) |
| 291 | DeadCode | advertencia | Dead code: variable 'opciones_mostradas' is never used (60% confidence) |
| 292 | DeadCode | advertencia | Dead code: variable 'opciones_mostradas_en' is never used (60% confidence) |
| 293 | DeadCode | advertencia | Dead code: variable 'pregunta_actual_cerrada' is never used (60% confidence) |
| 294 | DeadCode | advertencia | Dead code: variable 'pregunta_actual' is never used (60% confidence) |
| 295 | DeadCode | advertencia | Dead code: variable 'ya_respondio' is never used (60% confidence) |
| 297 | DeadCode | advertencia | Dead code: variable 'puntaje_acumulado' is never used (60% confidence) |
| 299 | DeadCode | advertencia | Dead code: variable 'total_participantes' is never used (60% confidence) |
| 301 | DeadCode | advertencia | Dead code: variable 'cantidad_respuestas' is never used (60% confidence) |
| 303 | DeadCode | advertencia | Dead code: variable 'resultado_pregunta' is never used (60% confidence) |
| 307 | DeadCode | advertencia | Dead code: class 'ParticipanteResponse' is never used (60% confidence) |
| 310 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 311 | DeadCode | advertencia | Dead code: variable 'unido_en' is never used (60% confidence) |
| 312 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 320 | DeadCode | advertencia | Dead code: variable 'posicion' is never used (60% confidence) |
| 321 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 322 | DeadCode | advertencia | Dead code: variable 'puntaje_acumulado' is never used (60% confidence) |
| 323 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 328 | DeadCode | advertencia | Dead code: class 'SesionEnVivoResumenResponse' is never used (60% confidence) |
| 331 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 332 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 333 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 334 | DeadCode | advertencia | Dead code: variable 'materia_nombre' is never used (60% confidence) |
| 335 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 336 | DeadCode | advertencia | Dead code: variable 'tiempo_limite_por_pregunta_segundos' is never used (60% confidence) |
| 337 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 338 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 339 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 340 | DeadCode | advertencia | Dead code: variable 'creada_en' is never used (60% confidence) |
| 346 | DeadCode | advertencia | Dead code: variable 'opcion' is never used (60% confidence) |
| 347 | DeadCode | advertencia | Dead code: variable 'cantidad' is never used (60% confidence) |
| 353 | DeadCode | advertencia | Dead code: variable 'distribucion' is never used (60% confidence) |
| 354 | DeadCode | advertencia | Dead code: variable 'ranking' is never used (60% confidence) |
| 357 | DeadCode | advertencia | Dead code: class 'EliminarActividadRequest' is never used (60% confidence) |
| 360 | DeadCode | advertencia | Dead code: variable 'avisar_estudiantes' is never used (60% confidence) |

### `frameworks/api/sesiones_en_vivo_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 46 | PEP8 | advertencia | PEP8: E501 line too long (104 > 100 characters) |
| 52 | PEP8 | advertencia | PEP8: E501 line too long (105 > 100 characters) |
| 55 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 71 | DeadCode | advertencia | Dead code: variable 'logger' is never used (60% confidence) |
| 76 | DeadCode | advertencia | Dead code: function 'crear_sesion_en_vivo' is never used (60% confidence) |
| 87 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 101 | DeadCode | advertencia | Dead code: function 'iniciar_sesion_en_vivo' is never used (60% confidence) |
| 111 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 115 | DeadCode | advertencia | Dead code: function 'cancelar_sesion_en_vivo' is never used (60% confidence) |
| 129 | DeadCode | advertencia | Dead code: function 'mostrar_opciones_en_vivo' is never used (60% confidence) |
| 143 | DeadCode | advertencia | Dead code: function 'cerrar_pregunta_en_vivo' is never used (60% confidence) |
| 157 | DeadCode | advertencia | Dead code: function 'avanzar_siguiente_pregunta_en_vivo' is never used (60% confidence) |
| 171 | DeadCode | advertencia | Dead code: function 'finalizar_sesion_en_vivo' is never used (60% confidence) |
| 185 | DeadCode | advertencia | Dead code: function 'unirse_a_sesion_en_vivo' is never used (60% confidence) |
| 195 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 199 | DeadCode | advertencia | Dead code: function 'responder_pregunta_en_vivo' is never used (60% confidence) |
| 216 | DeadCode | advertencia | Dead code: function 'canal_sesion_en_vivo' is never used (60% confidence) |
| 220 | Spelling | advertencia | Spelling: 'Suscribe' should be 'Subscribe' |
| 220 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |
| 251 | DeadCode | advertencia | Dead code: function 'listar_sesiones_en_vivo' is never used (60% confidence) |
| 267 | DeadCode | advertencia | Dead code: function 'obtener_estado_sesion_en_vivo' is never used (60% confidence) |
| 277 | Spelling | advertencia | Spelling: 'avance' should be 'advance' |
| 282 | DeadCode | advertencia | Dead code: function 'listar_participantes_de_sesion' is never used (60% confidence) |
| 296 | DeadCode | advertencia | Dead code: function 'obtener_ranking_de_sesion' is never used (60% confidence) |

### `frameworks/db/models.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 22 | DeadCode | advertencia | Dead code: class 'EventoModel' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 44 | DeadCode | advertencia | Dead code: variable 'aggregate_type' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: variable 'aggregate_id' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: variable 'sequence_number' is never used (60% confidence) |
| 47 | DeadCode | advertencia | Dead code: variable 'event_type' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: variable 'payload' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: variable 'occurred_at' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: variable 'schema_version' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: class 'RankingPorSesionModel' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: variable 'sesion_id' is never used (60% confidence) |
| 61 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: variable 'puntaje_acumulado' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: variable 'ultima_actualizacion' is never used (60% confidence) |
| 66 | DeadCode | advertencia | Dead code: class 'DistribucionPorPreguntaModel' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: variable 'sesion_id' is never used (60% confidence) |
| 72 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 73 | DeadCode | advertencia | Dead code: variable 'opcion' is never used (60% confidence) |
| 74 | DeadCode | advertencia | Dead code: variable 'cantidad' is never used (60% confidence) |

### `frameworks/dependencies.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| 47 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 67 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 91 | PEP8 | advertencia | PEP8: E501 line too long (104 > 100 characters) |
| 100 | PEP8 | advertencia | PEP8: E501 line too long (105 > 100 characters) |
| 103 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 192 | DeadCode | advertencia | Dead code: function 'get_event_store' is never used (60% confidence) |
| 197 | DeadCode | advertencia | Dead code: function 'get_actividades_controller' is never used (60% confidence) |
| 231 | DeadCode | advertencia | Dead code: function 'get_eliminacion_controller' is never used (60% confidence) |
| 253 | DeadCode | advertencia | Dead code: function 'get_actividades_query_controller' is never used (60% confidence) |
| 263 | DeadCode | advertencia | Dead code: function 'get_actividades_estudiante_controller' is never used (60% confidence) |
| 281 | DeadCode | advertencia | Dead code: variable 'require_docente' is never used (60% confidence) |
| 284 | DeadCode | advertencia | Dead code: variable 'require_estudiante' is never used (60% confidence) |
| 287 | DeadCode | advertencia | Dead code: variable 'require_estudiante_o_docente' is never used (60% confidence) |
| 291 | Spelling | advertencia | Spelling: 'accesible' should be 'accessible' |
| 292 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 296 | DeadCode | advertencia | Dead code: function 'get_evaluaciones_controller' is never used (60% confidence) |
| 310 | DeadCode | advertencia | Dead code: function 'get_evaluaciones_estado_controller' is never used (60% confidence) |
| 311 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 322 | DeadCode | advertencia | Dead code: function 'get_revision_controller' is never used (60% confidence) |
| 329 | DeadCode | advertencia | Dead code: function 'get_constancia_controller' is never used (60% confidence) |
| 349 | DeadCode | advertencia | Dead code: function 'build_verificar_vencimientos_use_case' is never used (60% confidence) |
| 378 | DeadCode | advertencia | Dead code: function 'get_connection_manager' is never used (60% confidence) |
| 388 | DeadCode | advertencia | Dead code: function 'get_comision_consulta_port' is never used (60% confidence) |
| 409 | DeadCode | advertencia | Dead code: function 'puede_conectar_al_canal' is never used (60% confidence) |
| 420 | DeadCode | advertencia | Dead code: function 'autorizar_acceso_sesion' is never used (60% confidence) |
| 440 | DeadCode | advertencia | Dead code: function 'get_sesiones_en_vivo_controller' is never used (60% confidence) |
| 476 | DeadCode | advertencia | Dead code: function 'get_conduccion_en_vivo_controller' is never used (60% confidence) |
| 516 | DeadCode | advertencia | Dead code: function 'get_sesiones_en_vivo_query_controller' is never used (60% confidence) |
| 541 | DeadCode | advertencia | Dead code: function 'get_sesiones_en_vivo_listado_controller' is never used (60% confidence) |
| 554 | DeadCode | advertencia | Dead code: function 'get_participaciones_en_vivo_controller' is never used (60% confidence) |

### `frameworks/event_store/sqlalchemy_event_store.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'SQLAlchemyEventStore' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: method 'append' is never used (60% confidence) |
| 75 | DeadCode | advertencia | Dead code: method 'load' is never used (60% confidence) |

### `frameworks/repositories/actividad_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 35 | DeadCode | advertencia | Dead code: class 'SQLAlchemyActividadQueryRepository' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'listar_por_materia' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |

### `frameworks/repositories/estudiante_evaluaciones_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: class 'SQLAlchemyEstudianteEvaluacionesQueryRepository' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'tiene_evaluaciones_iniciadas' is never used (60% confidence) |

### `frameworks/repositories/evaluacion_activa_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 38 | DeadCode | advertencia | Dead code: class 'SQLAlchemyEvaluacionActivaQueryRepository' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: method 'listar_no_finalizadas' is never used (60% confidence) |

### `frameworks/repositories/evaluacion_estudiante_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: class 'SQLAlchemyEvaluacionEstudianteQueryRepository' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: method 'existentes_finalizadas' is never used (60% confidence) |

### `frameworks/repositories/participantes_sesion_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 6 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 27 | DeadCode | advertencia | Dead code: class 'SQLAlchemyParticipantesSesionQueryRepository' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |

### `frameworks/repositories/proyecciones_en_vivo_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 31 | DeadCode | advertencia | Dead code: class 'SQLAlchemyProyeccionesEnVivo' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: method 'inicializar_participante' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: method 'registrar_respuesta' is never used (60% confidence) |
| 87 | DeadCode | advertencia | Dead code: method 'descartar_pendientes' is never used (60% confidence) |
| 88 | Spelling | advertencia | Spelling: 'Hace' should be 'Have' |
| 92 | DeadCode | advertencia | Dead code: class 'SQLAlchemyProyeccionesEnVivoQuery' is never used (60% confidence) |
| 134 | DeadCode | advertencia | Dead code: method 'cantidad_respuestas' is never used (60% confidence) |

### `frameworks/repositories/sesiones_en_vivo_query_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 34 | DeadCode | advertencia | Dead code: class 'SQLAlchemySesionesEnVivoQueryRepository' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |

### `frameworks/websockets/connection_manager.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 20 | DeadCode | advertencia | Dead code: class 'ConnectionManager' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'conectar' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: method 'enviar_a_sesion' is never used (60% confidence) |
| 48 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |
| 49 | Spelling | advertencia | Spelling: 'ignora' should be 'ignore' |

### `frameworks/websockets/websocket_canal_tiempo_real.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'WebSocketCanalTiempoReal' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'publicar' is never used (60% confidence) |

### `interface_adapters/controllers/_contenido_de_evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: function 'contenidos_de' is never used (60% confidence) |

### `interface_adapters/controllers/actividades_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 24 | DeadCode | advertencia | Dead code: class 'ActividadesController' is never used (60% confidence) |
| 55 | PEP8 | advertencia | PEP8: E501 line too long (136 > 100 characters) |
| 72 | DeadCode | advertencia | Dead code: method 'modificar_periodo_disponibilidad' is never used (60% confidence) |

### `interface_adapters/controllers/actividades_estudiante_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 21 | DeadCode | advertencia | Dead code: class 'ActividadesEstudianteController' is never used (60% confidence) |
| 22 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 25 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 31 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |

### `interface_adapters/controllers/actividades_query_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'comandos' should be 'commandos' |
| 23 | DeadCode | advertencia | Dead code: class 'ActividadesQueryController' is never used (60% confidence) |

### `interface_adapters/controllers/canal_en_vivo_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: class 'CanalEnVivoController' is never used (60% confidence) |
| 20 | DeadCode | advertencia | Dead code: method 'puede_conectar' is never used (60% confidence) |

### `interface_adapters/controllers/conduccion_en_vivo_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'comandos' should be 'commandos' |
| 25 | DeadCode | advertencia | Dead code: class 'ConduccionEnVivoController' is never used (60% confidence) |

### `interface_adapters/controllers/constancia_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 16 | DeadCode | advertencia | Dead code: class 'ConstanciaController' is never used (60% confidence) |

### `interface_adapters/controllers/eliminacion_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: class 'EliminacionController' is never used (60% confidence) |

### `interface_adapters/controllers/evaluaciones_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 27 | DeadCode | advertencia | Dead code: class 'EvaluacionesController' is never used (60% confidence) |
| 42 | PEP8 | advertencia | PEP8: E501 line too long (107 > 100 characters) |

### `interface_adapters/controllers/evaluaciones_estado_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 20 | DeadCode | advertencia | Dead code: class 'EvaluacionesEstadoController' is never used (60% confidence) |

### `interface_adapters/controllers/participaciones_en_vivo_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: class 'ParticipacionesEnVivoController' is never used (60% confidence) |

### `interface_adapters/controllers/revision_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: class 'RevisionController' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'obtener_revision' is never used (60% confidence) |
| 37 | Spelling | advertencia | Spelling: 'hace' should be 'have' |

### `interface_adapters/controllers/sesiones_en_vivo_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 25 | DeadCode | advertencia | Dead code: class 'SesionesEnVivoController' is never used (60% confidence) |
| 35 | Spelling | advertencia | Spelling: 'previos' should be 'previous' |
| 41 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |

### `interface_adapters/controllers/sesiones_en_vivo_listado_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'SesionesEnVivoListadoController' is never used (60% confidence) |
| 35 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |

### `interface_adapters/controllers/sesiones_en_vivo_query_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'SesionesEnVivoQueryController' is never used (60% confidence) |
| 39 | Spelling | advertencia | Spelling: 'avance' should be 'advance' |

### `interface_adapters/presenters/actividad_presenter.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | PEP8 | advertencia | PEP8: E501 line too long (104 > 100 characters) |
| 71 | DeadCode | advertencia | Dead code: function 'presentar_actividad' is never used (60% confidence) |
| 123 | DeadCode | advertencia | Dead code: function 'presentar_actividades_resumen' is never used (60% confidence) |
| 130 | DeadCode | advertencia | Dead code: function 'presentar_actividades_visibles' is never used (60% confidence) |
| 131 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 133 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 145 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |

### `interface_adapters/presenters/constancia_presenter.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: function 'presentar_constancia' is never used (60% confidence) |

### `interface_adapters/presenters/evaluacion_presenter.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 25 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 86 | DeadCode | advertencia | Dead code: function 'presentar_evaluacion' is never used (60% confidence) |
| 123 | DeadCode | advertencia | Dead code: function 'presentar_respuesta' is never used (60% confidence) |
| 133 | DeadCode | advertencia | Dead code: function 'presentar_revision' is never used (60% confidence) |

### `interface_adapters/presenters/sesion_en_vivo_presenter.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 62 | DeadCode | advertencia | Dead code: variable 'contenido' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 149 | DeadCode | advertencia | Dead code: function 'presentar_sesion' is never used (60% confidence) |
| 149 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 152 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 153 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 154 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 155 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 156 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 157 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 158 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 159 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 160 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 164 | DeadCode | advertencia | Dead code: function 'presentar_participacion' is never used (60% confidence) |
| 173 | DeadCode | advertencia | Dead code: function 'presentar_respuesta_en_vivo' is never used (60% confidence) |
| 210 | DeadCode | advertencia | Dead code: function 'presentar_estado_sesion' is never used (60% confidence) |
| 212 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 212 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 215 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 216 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 217 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 218 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 219 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 220 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 221 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 222 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 246 | DeadCode | advertencia | Dead code: function 'presentar_participantes' is never used (60% confidence) |
| 254 | DeadCode | advertencia | Dead code: function 'presentar_sesiones_resumen' is never used (60% confidence) |

### `publico.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | PEP8 | advertencia | PEP8: E501 line too long (103 > 100 characters) |
| 33 | DeadCode | advertencia | Dead code: class 'EvaluacionesDeActividad' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'estudiante_tiene_evaluaciones' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: method 'trabajo_en_curso' is never used (60% confidence) |

### `use_cases/_comision_abierta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 11 | DeadCode | advertencia | Dead code: function 'exigir_comision_abierta' is never used (60% confidence) |

### `use_cases/_resolucion_nombres.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: function 'resolver_nombres' is never used (60% confidence) |

### `use_cases/autorizar_acceso_sesion_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'AutorizarAccesoSesionEnVivoUseCase' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/autorizar_conexion_canal.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: class 'AutorizarConexionCanalUseCase' is never used (60% confidence) |

### `use_cases/avanzar_siguiente_pregunta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 26 | DeadCode | advertencia | Dead code: class 'AvanzarSiguientePreguntaUseCase' is never used (60% confidence) |
| 27 | Spelling | advertencia | Spelling: 'avance' should be 'advance' |
| 44 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 52 | Spelling | advertencia | Spelling: 'avances' should be 'advances' |
| 56 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 58 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 60 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 62 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 76 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/cancelar_sesion_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 20 | DeadCode | advertencia | Dead code: class 'CancelarSesionEnVivoUseCase' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 49 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 51 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 54 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 60 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 62 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 64 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 66 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 68 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/cerrar_actividad.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | DeadCode | advertencia | Dead code: class 'CerrarActividadUseCase' is never used (60% confidence) |

### `use_cases/cerrar_pregunta_actual.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 67 | DeadCode | advertencia | Dead code: class 'CerrarPreguntaActualUseCase' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 104 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 105 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 107 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 121 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/crear_actividad_periodo_abierto.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 26 | DeadCode | advertencia | Dead code: class 'CrearActividadPeriodoAbiertoUseCase' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 69 | Spelling | advertencia | Spelling: 'excede' should be 'exceed' |
| 76 | PEP8 | advertencia | PEP8: E501 line too long (104 > 100 characters) |

### `use_cases/crear_sesion_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 24 | DeadCode | advertencia | Dead code: class 'CrearSesionEnVivoUseCase' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 52 | PEP8 | advertencia | PEP8: E501 line too long (139 > 100 characters) |
| 54 | Spelling | advertencia | Spelling: 'excede' should be 'exceed' |
| 77 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 87 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 89 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/eliminar_actividad.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | DeadCode | advertencia | Dead code: class 'EliminarActividadUseCase' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/eliminar_sesion_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'EliminarSesionEnVivoUseCase' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 38 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 51 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 53 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 55 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 58 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/finalizar_evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'FinalizarEvaluacionUseCase' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 44 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/finalizar_sesion_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 48 | DeadCode | advertencia | Dead code: class 'FinalizarSesionEnVivoUseCase' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 82 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 83 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 85 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 98 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/iniciar_evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 31 | DeadCode | advertencia | Dead code: class 'IniciarEvaluacionUseCase' is never used (60% confidence) |
| 47 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/iniciar_sesion_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 32 | DeadCode | advertencia | Dead code: class 'IniciarSesionEnVivoUseCase' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 67 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 68 | Spelling | advertencia | Spelling: 'persisten' should be 'persistent' |
| 74 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 75 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 76 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 78 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 91 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/listar_actividades.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'ListarActividadesUseCase' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/listar_actividades_visibles.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 34 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: class 'ListarActividadesVisiblesUseCase' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/listar_participantes.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 27 | DeadCode | advertencia | Dead code: class 'ListarParticipantesUseCase' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 55 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 57 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 59 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/listar_sesiones_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'ListarSesionesEnVivoUseCase' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 42 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 72 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 72 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/modificar_periodo_disponibilidad.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | DeadCode | advertencia | Dead code: class 'ModificarPeriodoDisponibilidadUseCase' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/modificar_titulo_actividad.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: class 'ModificarTituloActividadUseCase' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/mostrar_opciones_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 38 | DeadCode | advertencia | Dead code: class 'MostrarOpcionesEnVivoUseCase' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 67 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 69 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 71 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 74 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 78 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 88 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 90 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/obtener_actividad.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'ObtenerActividadUseCase' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/obtener_constancia_evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: class 'ObtenerConstanciaEvaluacionUseCase' is never used (60% confidence) |

### `use_cases/obtener_encabezado_de_constancia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: class 'ObtenerEncabezadoDeConstanciaUseCase' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 38 | PEP8 | advertencia | PEP8: E501 line too long (110 > 100 characters) |
| 53 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_estado_sesion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 37 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |
| 40 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 44 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 60 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 66 | DeadCode | advertencia | Dead code: variable 'resultado_pregunta' is never used (60% confidence) |
| 71 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |
| 72 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 76 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 79 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 81 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 84 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 95 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 102 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 106 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 112 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 112 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 119 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 122 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 124 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 125 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 129 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 138 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 138 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 140 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 141 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 142 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 148 | DeadCode | advertencia | Dead code: class 'ObtenerEstadoSesionUseCase' is never used (60% confidence) |
| 149 | Spelling | advertencia | Spelling: 'cliente' should be 'client,' |
| 166 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 167 | Spelling | advertencia | Spelling: 'avance' should be 'advance' |
| 178 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 179 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 181 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 185 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 188 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 191 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 194 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/obtener_ranking.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 27 | DeadCode | advertencia | Dead code: class 'ObtenerRankingUseCase' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 49 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 50 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/obtener_revision_evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 24 | DeadCode | advertencia | Dead code: class 'ObtenerRevisionEvaluacionUseCase' is never used (60% confidence) |
| 28 | Spelling | advertencia | Spelling: 'comandos' should be 'commandos' |
| 41 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/pregunta_presentada.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: function 'mensaje_pregunta_presentada' is never used (60% confidence) |

### `use_cases/reanudar_evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 20 | DeadCode | advertencia | Dead code: class 'ReanudarEvaluacionUseCase' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/registrar_respuesta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'RegistrarRespuestaUseCase' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/responder_pregunta_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 55 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 66 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 104 | DeadCode | advertencia | Dead code: class 'ResponderPreguntaEnVivoUseCase' is never used (60% confidence) |
| 124 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 137 | Spelling | advertencia | Spelling: 'doble' should be 'double' |
| 140 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 142 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 146 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 155 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/sesiones_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'SesionesEnVivo' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'cargar' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 38 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |

### `use_cases/suspender_evaluacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 26 | DeadCode | advertencia | Dead code: class 'SuspenderEvaluacionUseCase' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/unirse_a_sesion_en_vivo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 59 | DeadCode | advertencia | Dead code: class 'UnirseASesionEnVivoUseCase' is never used (60% confidence) |
| 79 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/verificar_autorizacion_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'VerificarAutorizacionComisionService' is never used (60% confidence) |
| 15 | Spelling | advertencia | Spelling: 'varios' should be 'various' |
| 24 | DeadCode | advertencia | Dead code: method 'verificar_materia' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: method 'verificar_comision' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: method 'verificar_abierta' is never used (60% confidence) |

### `use_cases/verificar_vencimientos.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 40 | DeadCode | advertencia | Dead code: class 'VerificarVencimientosUseCase' is never used (60% confidence) |
| 117 | Spelling | advertencia | Spelling: 'posible' should be 'possible' |
