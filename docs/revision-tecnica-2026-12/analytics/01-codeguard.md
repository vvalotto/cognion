# Analytics — CodeGuard

> `quality-agents` 0.4.0, análisis `full`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`codeguard-analytics.json`](../corridas/2026-12-08-78b9179/codeguard-analytics.json).

## Conclusión

**49 errores y 483 advertencias, y casi todo es ruido de la herramienta.** Quedan **tres
hallazgos menores**: funciones sin uso (`ANA-CG-01`), líneas largas (`ANA-CG-02`) y un bloque repetido
(`ANA-CG-03`). Ningún módulo supera el límite de complejidad. El defecto crítico de
[`04-diseno.md`](04-diseno.md) no aparece acá.

En 4 pasadas Pylint superó el tiempo límite. Se corrió a mano sobre esos módulos, y los imports sin
uso sobre todo el contexto.

## Hallazgos clasificados

| Id | Qué informa | Cantidad | Clase | Motivo |
|---|---|---|---|---|
| ANA-CG-01 | `get_estudiante_consulta_port`, `get_comision_consulta_port` y `get_pregunta_metadato_consulta_port` sin uso (`frameworks/dependencies.py`) | 3 | Menor | Real: no los llama nadie en `src/`, `tests/` ni `scripts/` |
| ANA-CG-02 | Líneas de más de 100 caracteres | 5 | Menor | Real: 3 docstrings y 2 imports |
| ANA-CG-03 | `_a_evento_almacenado` repetida en los dos adaptadores de desempeño | 1 | Menor | Visto al correr Pylint a mano |
| ANA-CG-04 | Resto del código muerto | 365 | Descartada | `vulture` corre archivo por archivo. Sobre todo `src/`, lo demás son 5 rutas de FastAPI y una función que usa `scripts/medir_reportes_analytics.py` |
| ANA-CG-05 | «Could not extract pylint score» en `__init__.py` sin sentencias | 13 | Descartada | Pylint no puntúa un archivo sin sentencias |
| ANA-CG-06 | Pylint superó el tiempo límite | 4 | Descartada | Límite de la herramienta. Verificado a mano |
| ANA-CG-07 | Pylint por debajo de 8 en dos puertos | 2 | Descartada | Un puerto de un método es correcto |
| ANA-CG-08 | Ortografía | 140 | Descartada | Son palabras en español; el diccionario es inglés |

## Resumen por chequeo

| Chequeo | Errores | Advertencias |
|---|---|---|
| PEP8 | 0 | 5 |
| Pylint | 14 | 2 |
| Complexity | 0 | 0 |
| Maintainability | 0 | 0 |
| Types | 0 | 0 |
| Security | 0 | 0 |
| UnusedImports | 3 | 0 |
| DeadCode | 32 | 336 |
| Spelling | 0 | 140 |
| **Total** | **49** | **483** |

## Por módulo

66 módulos: 53 con observaciones, 0 limpios y 13 `__init__.py` vacíos (afectados solo por `ANA-CG-05`).
`✓` aprobado · `E` errores · `A` advertencias · `·` el chequeo no informó ese módulo.

| Módulo | PEP8 | Pylint | Complexity | Maintainability | Types | Security | UnusedImports | DeadCode | Spelling |
|---|---|---|---|---|---|---|---|---|---|
| `entities/calculo/componentes.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `entities/calculo/parametros.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 4A |
| `entities/calculo/politica.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | 11A |
| `entities/calculo/resultado.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 3A |
| `entities/errors.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11A | ✓ |
| `entities/ports/actividades_de_comision_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2E 4A | 1A |
| `entities/ports/comision_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7E 13A | 4A |
| `entities/ports/estudiante_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 2A | ✓ |
| `entities/ports/evaluacion_desempeno_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10E 19A | 4A |
| `entities/ports/materia_consulta_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 2A | ✓ |
| `entities/ports/parametros_de_calculo_repository_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2E 5A | ✓ |
| `entities/ports/pregunta_metadato_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E 5A | ✓ |
| `entities/ports/reporte_de_cierre_pdf_port.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 2E 2A | 1A |
| `entities/ports/resultado_de_cierre_repository_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3E 3A | 3A |
| `entities/ports/sesion_en_vivo_desempeno_consulta_port.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3E 16A | ✓ |
| `entities/resultado_de_cierre.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 23A | 4A |
| `frameworks/adapters/actividades_de_comision_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `frameworks/adapters/comision_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A | ✓ |
| `frameworks/adapters/estudiante_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/adapters/evaluacion_desempeno_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | 8A | 4A |
| `frameworks/adapters/materia_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/adapters/pregunta_metadato_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `frameworks/adapters/reporte_de_cierre_pdf_port_fpdf.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `frameworks/adapters/sesion_en_vivo_desempeno_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | 3A | 14A |
| `frameworks/api/analytics_router.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 3A |
| `frameworks/api/schemas.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 90A | 3A |
| `frameworks/db/models.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | 1E | 14A | 3A |
| `frameworks/dependencies.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11A | 2A |
| `frameworks/repositories/parametros_de_calculo_repository.py` | ✓ | 1E | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 1A |
| `frameworks/repositories/resultado_de_cierre_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 5A |
| `interface_adapters/controllers/analytics_completitud_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `interface_adapters/controllers/analytics_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | ✓ |
| `interface_adapters/controllers/analytics_informes_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/analytics_parametros_de_calculo_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/analytics_resultado_cierre_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `interface_adapters/controllers/parametros_entrada.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/presenters/analytics_presenter.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10A | 7A |
| `use_cases/_acceso_a_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 8A |
| `use_cases/_datos_de_cierre.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `use_cases/_foto_de_cierre.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `use_cases/_periodo_abierto_de_cierre.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 2A |
| `use_cases/consultar_parametros_de_calculo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `use_cases/generar_reporte_de_cierre.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 3A |
| `use_cases/guardar_parametros_de_calculo.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `use_cases/obtener_completitud_por_actividad.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8A | 4A |
| `use_cases/obtener_desempeno_estudiante.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 3A |
| `use_cases/obtener_desempeno_por_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 2A |
| `use_cases/obtener_evolucion_temporal_comision.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | 5A |
| `use_cases/obtener_evolucion_temporal_estudiante.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | 5A |
| `use_cases/obtener_ranking_preguntas_falladas.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | 2A |
| `use_cases/obtener_resultado_de_cierre.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 5A |
| `use_cases/obtener_tasa_error_por_tema.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `use_cases/prever_resultado_de_cierre.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 5A |

Módulos limpios: ninguno.

## Detalle

### `entities/calculo/componentes.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | DeadCode | advertencia | Dead code: function 'calcular_evaluaciones' is never used (60% confidence) |
| 36 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 69 | DeadCode | advertencia | Dead code: function 'calcular_en_vivo' is never used (60% confidence) |
| 81 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 81 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `entities/calculo/parametros.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 21 | PEP8 | advertencia | PEP8: E501 line too long (102 > 100 characters) |
| 25 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 42 | DeadCode | advertencia | Dead code: method 'como_datos' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 49 | DeadCode | advertencia | Dead code: method 'desde_datos' is never used (60% confidence) |
| 51 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |

### `entities/calculo/politica.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'inmutable' should be 'immutable,' |
| 16 | DeadCode | advertencia | Dead code: variable 'POLITICA_VIGENTE' is never used (60% confidence) |
| 21 | Spelling | advertencia | Spelling: 'Componentes' should be 'Components' |
| 22 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 29 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 33 | DeadCode | advertencia | Dead code: method 'combinar' is never used (60% confidence) |
| 33 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 33 | Spelling | advertencia | Spelling: 'Componentes' should be 'Components' |
| 43 | DeadCode | advertencia | Dead code: method 'combinar' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 43 | Spelling | advertencia | Spelling: 'Componentes' should be 'Components' |
| 44 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 45 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 45 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 68 | DeadCode | advertencia | Dead code: function 'politica_por_id' is never used (60% confidence) |

### `entities/calculo/resultado.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 9 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 16 | Spelling | advertencia | Spelling: 'Componentes' should be 'Components' |
| 33 | DeadCode | advertencia | Dead code: function 'calcular_filas' is never used (60% confidence) |
| 47 | Spelling | advertencia | Spelling: 'Componentes' should be 'Components' |

### `entities/errors.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: class 'ComisionNoPerteneceAMateria' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: class 'ActividadNoExiste' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: class 'EstudianteNoExiste' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: class 'MateriaNoAutorizada' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: class 'ComisionNoAutorizada' is never used (60% confidence) |
| 64 | DeadCode | advertencia | Dead code: class 'ComisionNoCerrada' is never used (60% confidence) |
| 73 | DeadCode | advertencia | Dead code: class 'ComisionSinEstudiantes' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: class 'PoliticaDeCalculoDesconocida' is never used (60% confidence) |
| 91 | DeadCode | advertencia | Dead code: class 'ParametrosDeCalculoInvalidos' is never used (60% confidence) |
| 95 | DeadCode | advertencia | Dead code: class 'ComisionNoExiste' is never used (60% confidence) |
| 104 | DeadCode | advertencia | Dead code: class 'ComisionYaCerrada' is never used (60% confidence) |

### `entities/ports/actividades_de_comision_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 15 | DeadCode | advertencia | Dead code: variable 'titulo' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: class 'ActividadesDeComisionConsultaPort' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: method 'listar_actividades_de_comision' is never used (60% confidence) |
| 23 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 23 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 25 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |

### `entities/ports/comision_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 21 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 23 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 37 | Spelling | advertencia | Spelling: 'importan' should be 'important,' |
| 42 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: variable 'cerrada_en' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: method 'encabezado' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: class 'ComisionConsultaPort' is never used (60% confidence) |
| 58 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 60 | DeadCode | advertencia | Dead code: method 'listar_comisiones_por_materia' is never used (60% confidence) |
| 61 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 65 | DeadCode | advertencia | Dead code: method 'listar_estudiantes' is never used (60% confidence) |
| 66 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 70 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_materia' is never used (60% confidence) |
| 71 | DeadCode | error | Dead code: variable 'docente_id' is never used (100% confidence) |
| 71 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 79 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_comision' is never used (60% confidence) |
| 80 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 80 | DeadCode | error | Dead code: variable 'docente_id' is never used (100% confidence) |
| 87 | DeadCode | advertencia | Dead code: method 'obtener_cierre' is never used (60% confidence) |
| 88 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |

### `entities/ports/estudiante_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 16 | DeadCode | advertencia | Dead code: class 'EstudianteConsultaPort' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'existe' is never used (60% confidence) |
| 20 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |

### `entities/ports/evaluacion_desempeno_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 24 | DeadCode | advertencia | Dead code: variable 'evaluacion_id' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'actividad_id' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'cantidad_correctas' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'cantidad_incorrectas' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'cantidad_asignadas' is never used (60% confidence) |
| 38 | Spelling | advertencia | Spelling: 'aplicable' should be 'applicable' |
| 44 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: variable 'comisiones_ids' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'es_correcta' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: function 'agrupar_por_estudiante' is never used (60% confidence) |
| 75 | DeadCode | advertencia | Dead code: class 'EvaluacionDesempenoConsultaPort' is never used (60% confidence) |
| 78 | DeadCode | advertencia | Dead code: method 'listar_evaluaciones_finalizadas' is never used (60% confidence) |
| 80 | DeadCode | error | Dead code: variable 'estudiante_ids' is never used (100% confidence) |
| 80 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 84 | Spelling | advertencia | Spelling: 'varios' should be 'various' |
| 92 | DeadCode | advertencia | Dead code: method 'listar_respuestas_vigentes_de_materia' is never used (60% confidence) |
| 94 | DeadCode | error | Dead code: variable 'estudiante_ids' is never used (100% confidence) |
| 94 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 103 | DeadCode | advertencia | Dead code: method 'listar_actividades_abiertas' is never used (60% confidence) |
| 104 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 104 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 105 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 115 | DeadCode | advertencia | Dead code: method 'obtener_titulos_actividades' is never used (60% confidence) |
| 116 | DeadCode | error | Dead code: variable 'actividad_ids' is never used (100% confidence) |
| 125 | DeadCode | advertencia | Dead code: method 'obtener_actividad_resumen' is never used (60% confidence) |
| 126 | DeadCode | error | Dead code: variable 'actividad_id' is never used (100% confidence) |
| 129 | Spelling | advertencia | Spelling: 'aplicable' should be 'applicable' |
| 134 | DeadCode | advertencia | Dead code: method 'listar_estados_de_actividad' is never used (60% confidence) |
| 136 | DeadCode | error | Dead code: variable 'actividad_id' is never used (100% confidence) |
| 136 | DeadCode | error | Dead code: variable 'estudiante_ids' is never used (100% confidence) |

### `entities/ports/materia_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 6.67/10 (< 8.0). Run 'pylint materia_consulta_port.py' for details. |
| 9 | DeadCode | advertencia | Dead code: class 'MateriaConsultaPort' is never used (60% confidence) |
| 12 | DeadCode | advertencia | Dead code: method 'nombre_de' is never used (60% confidence) |
| 13 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |

### `entities/ports/parametros_de_calculo_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'valores' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: class 'ParametrosDeCalculoRepositoryPort' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |
| 36 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 40 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 41 | DeadCode | error | Dead code: variable 'guardados' is never used (100% confidence) |

### `entities/ports/pregunta_metadato_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 25 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: class 'PreguntaMetadatoConsultaPort' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'obtener_metadatos' is never used (60% confidence) |
| 35 | DeadCode | error | Dead code: variable 'pregunta_ids' is never used (100% confidence) |

### `entities/ports/reporte_de_cierre_pdf_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 6.67/10 (< 8.0). Run 'pylint reporte_de_cierre_pdf_port.py' for details. |
| 10 | DeadCode | advertencia | Dead code: class 'ReporteDeCierrePdfPort' is never used (60% confidence) |
| 11 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 13 | DeadCode | advertencia | Dead code: method 'generar' is never used (60% confidence) |
| 14 | DeadCode | error | Dead code: variable 'generado_en_local' is never used (100% confidence) |
| 14 | DeadCode | error | Dead code: variable 'resultado' is never used (100% confidence) |

### `entities/ports/resultado_de_cierre_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'ResultadoDeCierreRepositoryPort' is never used (60% confidence) |
| 13 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 15 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |
| 16 | DeadCode | error | Dead code: variable 'cerrada_en' is never used (100% confidence) |
| 16 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 17 | Spelling | advertencia | Spelling: 'Foto' should be 'Photo' |
| 20 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 21 | DeadCode | error | Dead code: variable 'resultado' is never used (100% confidence) |
| 22 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |

### `entities/ports/sesion_en_vivo_desempeno_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 26 | DeadCode | advertencia | Dead code: variable 'sesion_id' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'cantidad_correctas' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'cantidad_incorrectas' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'puntaje_final' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'posicion' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'total_participantes' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: variable 'sesion_id' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 44 | DeadCode | advertencia | Dead code: variable 'puntos' is never used (60% confidence) |
| 47 | DeadCode | advertencia | Dead code: class 'SesionEnVivoDesempenoConsultaPort' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: method 'listar_sesiones_finalizadas' is never used (60% confidence) |
| 52 | DeadCode | error | Dead code: variable 'estudiante_id' is never used (100% confidence) |
| 52 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 61 | DeadCode | advertencia | Dead code: method 'listar_puntajes_de_comision' is never used (60% confidence) |
| 62 | DeadCode | error | Dead code: variable 'comision_id' is never used (100% confidence) |
| 63 | PEP8 | advertencia | PEP8: E501 line too long (107 > 100 characters) |

### `entities/resultado_de_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'Foto' should be 'Photo' |
| 3 | Spelling | advertencia | Spelling: 'inmutable' should be 'immutable,' |
| 21 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: variable 'evaluaciones' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: variable 'en_vivo' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'final' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'titulo' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 46 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 48 | DeadCode | advertencia | Dead code: variable 'materia_nombre' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: variable 'cerrada_por_nombre' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: class 'ResultadoDeCierre' is never used (60% confidence) |
| 55 | Spelling | advertencia | Spelling: 'Foto' should be 'Photo' |
| 57 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'cerrada_en' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: variable 'politica_id' is never used (60% confidence) |
| 61 | DeadCode | advertencia | Dead code: variable 'parametros' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: variable 'calculado_en' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: variable 'encabezado' is never used (60% confidence) |
| 64 | DeadCode | advertencia | Dead code: variable 'actividades' is never used (60% confidence) |
| 65 | DeadCode | advertencia | Dead code: variable 'sesiones' is never used (60% confidence) |
| 66 | DeadCode | advertencia | Dead code: variable 'filas' is never used (60% confidence) |

### `frameworks/adapters/actividades_de_comision_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'ActividadesDeComisionConsultaPortInProcess' is never used (60% confidence) |
| 19 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 25 | DeadCode | advertencia | Dead code: method 'listar_actividades_de_comision' is never used (60% confidence) |

### `frameworks/adapters/comision_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | DeadCode | advertencia | Dead code: method 'listar_comisiones_por_materia' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'listar_estudiantes' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_materia' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_comision' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: method 'obtener_cierre' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_comisiones' is never used (60% confidence) |

### `frameworks/adapters/estudiante_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | DeadCode | advertencia | Dead code: method 'existe' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_estudiantes' is never used (60% confidence) |

### `frameworks/adapters/evaluacion_desempeno_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 56 | DeadCode | advertencia | Dead code: class 'EvaluacionDesempenoConsultaPortInProcess' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: method 'listar_evaluaciones_finalizadas' is never used (60% confidence) |
| 79 | DeadCode | advertencia | Dead code: method 'listar_respuestas_vigentes_de_materia' is never used (60% confidence) |
| 103 | DeadCode | advertencia | Dead code: method 'listar_actividades_abiertas' is never used (60% confidence) |
| 116 | DeadCode | advertencia | Dead code: method 'obtener_titulos_actividades' is never used (60% confidence) |
| 129 | DeadCode | advertencia | Dead code: method 'obtener_actividad_resumen' is never used (60% confidence) |
| 139 | DeadCode | advertencia | Dead code: method 'listar_estados_de_actividad' is never used (60% confidence) |
| 229 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 432 | DeadCode | advertencia | Dead code: function 'actividades_visibles' is never used (60% confidence) |
| 435 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 444 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |
| 449 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |

### `frameworks/adapters/materia_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | DeadCode | advertencia | Dead code: method 'nombre_de' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_materias' is never used (60% confidence) |

### `frameworks/adapters/pregunta_metadato_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'PreguntaMetadatoConsultaPortInProcess' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'obtener_metadatos' is never used (60% confidence) |

### `frameworks/adapters/reporte_de_cierre_pdf_port_fpdf.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 111 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 168 | DeadCode | advertencia | Dead code: class 'ReporteDeCierrePdfPortFpdf' is never used (60% confidence) |
| 171 | DeadCode | advertencia | Dead code: method 'generar' is never used (60% confidence) |

### `frameworks/adapters/sesion_en_vivo_desempeno_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 46 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 50 | DeadCode | advertencia | Dead code: class 'SesionEnVivoDesempenoConsultaPortInProcess' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: method 'listar_sesiones_finalizadas' is never used (60% confidence) |
| 73 | DeadCode | advertencia | Dead code: method 'listar_puntajes_de_comision' is never used (60% confidence) |
| 91 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 91 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 157 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 160 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 162 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 168 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 168 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 248 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 248 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 251 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 252 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 253 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 255 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `frameworks/api/analytics_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 41 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 100 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 222 | Spelling | advertencia | Spelling: 'aplicable' should be 'applicable' |
| 230 | DeadCode | advertencia | Dead code: function 'obtener_resultado_final' is never used (60% confidence) |
| 244 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 250 | DeadCode | advertencia | Dead code: function 'obtener_reporte_de_cierre' is never used (60% confidence) |
| 277 | DeadCode | advertencia | Dead code: function 'consultar_parametros_de_calculo' is never used (60% confidence) |
| 296 | DeadCode | advertencia | Dead code: function 'guardar_parametros_de_calculo' is never used (60% confidence) |
| 317 | DeadCode | advertencia | Dead code: function 'prever_resultado_final' is never used (60% confidence) |

### `frameworks/api/schemas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 14 | DeadCode | advertencia | Dead code: variable 'evaluacion_id' is never used (60% confidence) |
| 15 | DeadCode | advertencia | Dead code: variable 'actividad_id' is never used (60% confidence) |
| 16 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 17 | DeadCode | advertencia | Dead code: variable 'cantidad_correctas' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: variable 'cantidad_incorrectas' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: variable 'total_correctas' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'total_incorrectas' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'porcentaje_acierto' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'cantidad_evaluaciones' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'sesion_id' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'comision_horario' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'cantidad_correctas' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'cantidad_incorrectas' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: variable 'puntaje_final' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: variable 'posicion' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: variable 'total_participantes' is never used (60% confidence) |
| 44 | DeadCode | advertencia | Dead code: class 'DesempenoEstudianteResponse' is never used (60% confidence) |
| 50 | DeadCode | advertencia | Dead code: variable 'evaluaciones' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: variable 'resumen' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: variable 'sesiones_en_vivo' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: class 'TasaErrorTemaResponse' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: variable 'cantidad_respuestas' is never used (60% confidence) |
| 61 | DeadCode | advertencia | Dead code: variable 'cantidad_incorrectas' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: variable 'tasa_error' is never used (60% confidence) |
| 65 | DeadCode | advertencia | Dead code: class 'DesempenoComisionFilaResponse' is never used (60% confidence) |
| 68 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 69 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 70 | DeadCode | advertencia | Dead code: variable 'porcentaje_aciertos_acumulado' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: variable 'actividades_pendientes' is never used (60% confidence) |
| 74 | DeadCode | advertencia | Dead code: class 'EvolucionTemporalPuntoResponse' is never used (60% confidence) |
| 75 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 77 | DeadCode | advertencia | Dead code: variable 'actividad_id' is never used (60% confidence) |
| 78 | DeadCode | advertencia | Dead code: variable 'titulo_actividad' is never used (60% confidence) |
| 79 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 80 | DeadCode | advertencia | Dead code: variable 'porcentaje_acierto' is never used (60% confidence) |
| 83 | DeadCode | advertencia | Dead code: class 'EvolucionTemporalComisionPuntoResponse' is never used (60% confidence) |
| 84 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 86 | DeadCode | advertencia | Dead code: variable 'actividad_id' is never used (60% confidence) |
| 87 | DeadCode | advertencia | Dead code: variable 'titulo_actividad' is never used (60% confidence) |
| 88 | DeadCode | advertencia | Dead code: variable 'porcentaje_aciertos_promedio' is never used (60% confidence) |
| 91 | DeadCode | advertencia | Dead code: class 'RankingPreguntaFalladaResponse' is never used (60% confidence) |
| 94 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 95 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 96 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 97 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 98 | DeadCode | advertencia | Dead code: variable 'cantidad_presentaciones' is never used (60% confidence) |
| 99 | DeadCode | advertencia | Dead code: variable 'cantidad_fallos' is never used (60% confidence) |
| 100 | DeadCode | advertencia | Dead code: variable 'tasa_error' is never used (60% confidence) |
| 106 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 107 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 108 | DeadCode | advertencia | Dead code: variable 'estado' is never used (60% confidence) |
| 114 | DeadCode | advertencia | Dead code: variable 'finalizadas' is never used (60% confidence) |
| 115 | DeadCode | advertencia | Dead code: variable 'en_curso' is never used (60% confidence) |
| 116 | DeadCode | advertencia | Dead code: variable 'suspendidas' is never used (60% confidence) |
| 117 | DeadCode | advertencia | Dead code: variable 'sin_iniciar' is never used (60% confidence) |
| 120 | DeadCode | advertencia | Dead code: class 'CompletitudPorActividadResponse' is never used (60% confidence) |
| 123 | DeadCode | advertencia | Dead code: variable 'detalle' is never used (60% confidence) |
| 124 | DeadCode | advertencia | Dead code: variable 'resumen' is never used (60% confidence) |
| 130 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 131 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 132 | DeadCode | advertencia | Dead code: variable 'evaluaciones' is never used (60% confidence) |
| 133 | DeadCode | advertencia | Dead code: variable 'en_vivo' is never used (60% confidence) |
| 134 | DeadCode | advertencia | Dead code: variable 'final' is never used (60% confidence) |
| 140 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 141 | DeadCode | advertencia | Dead code: variable 'titulo' is never used (60% confidence) |
| 147 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 148 | DeadCode | advertencia | Dead code: variable 'finalizada_en' is never used (60% confidence) |
| 151 | DeadCode | advertencia | Dead code: class 'ResultadoDeCierreResponse' is never used (60% confidence) |
| 152 | Spelling | advertencia | Spelling: 'Foto' should be 'Photo' |
| 154 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 155 | DeadCode | advertencia | Dead code: variable 'materia_nombre' is never used (60% confidence) |
| 156 | DeadCode | advertencia | Dead code: variable 'horario' is never used (60% confidence) |
| 157 | DeadCode | advertencia | Dead code: variable 'cerrada_en' is never used (60% confidence) |
| 158 | DeadCode | advertencia | Dead code: variable 'cerrada_por_nombre' is never used (60% confidence) |
| 159 | DeadCode | advertencia | Dead code: variable 'politica_id' is never used (60% confidence) |
| 160 | DeadCode | advertencia | Dead code: variable 'peso_evaluaciones' is never used (60% confidence) |
| 161 | DeadCode | advertencia | Dead code: variable 'no_realizada_cuenta_cero' is never used (60% confidence) |
| 162 | DeadCode | advertencia | Dead code: variable 'calculado_en' is never used (60% confidence) |
| 163 | DeadCode | advertencia | Dead code: variable 'actividades' is never used (60% confidence) |
| 164 | DeadCode | advertencia | Dead code: variable 'sesiones' is never used (60% confidence) |
| 165 | DeadCode | advertencia | Dead code: variable 'filas' is never used (60% confidence) |
| 168 | DeadCode | advertencia | Dead code: class 'ParametrosDeCalculoRequest' is never used (60% confidence) |
| 171 | DeadCode | advertencia | Dead code: variable 'peso_evaluaciones' is never used (60% confidence) |
| 172 | DeadCode | advertencia | Dead code: variable 'no_realizada_cuenta_cero' is never used (60% confidence) |
| 175 | DeadCode | advertencia | Dead code: class 'ParametrosDeCalculoResponse' is never used (60% confidence) |
| 178 | DeadCode | advertencia | Dead code: variable 'peso_evaluaciones' is never used (60% confidence) |
| 179 | DeadCode | advertencia | Dead code: variable 'no_realizada_cuenta_cero' is never used (60% confidence) |
| 182 | DeadCode | advertencia | Dead code: class 'VistaPreviaResponse' is never used (60% confidence) |
| 185 | DeadCode | advertencia | Dead code: variable 'filas' is never used (60% confidence) |

### `frameworks/db/models.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 1 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 18 | DeadCode | advertencia | Dead code: class 'ResultadoDeCierreModel' is never used (60% confidence) |
| 19 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 19 | Spelling | advertencia | Spelling: 'inmutable' should be 'immutable,' |
| 24 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'cerrada_en' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: variable 'politica_id' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'parametros' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'calculado_en' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'resultado' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: class 'ParametrosDeCalculoModel' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'comision_id' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: variable 'peso_evaluaciones' is never used (60% confidence) |
| 40 | DeadCode | advertencia | Dead code: variable 'no_realizada_cuenta_cero' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: variable 'actualizado_por' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: variable 'actualizado_en' is never used (60% confidence) |

### `frameworks/dependencies.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 61 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 110 | DeadCode | advertencia | Dead code: function 'get_evaluacion_desempeno_consulta_port' is never used (60% confidence) |
| 117 | DeadCode | advertencia | Dead code: function 'get_estudiante_consulta_port' is never used (60% confidence) |
| 122 | DeadCode | advertencia | Dead code: function 'get_comision_consulta_port' is never used (60% confidence) |
| 123 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 127 | DeadCode | advertencia | Dead code: function 'get_pregunta_metadato_consulta_port' is never used (60% confidence) |
| 132 | DeadCode | advertencia | Dead code: function 'get_analytics_controller' is never used (60% confidence) |
| 146 | DeadCode | advertencia | Dead code: function 'get_analytics_informes_controller' is never used (60% confidence) |
| 167 | DeadCode | advertencia | Dead code: function 'get_analytics_completitud_controller' is never used (60% confidence) |
| 181 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 193 | DeadCode | advertencia | Dead code: function 'get_analytics_parametros_de_calculo_controller' is never used (60% confidence) |
| 205 | DeadCode | advertencia | Dead code: function 'get_analytics_resultado_cierre_controller' is never used (60% confidence) |
| 235 | DeadCode | advertencia | Dead code: variable 'require_estudiante' is never used (60% confidence) |
| 238 | DeadCode | advertencia | Dead code: variable 'require_docente' is never used (60% confidence) |

### `frameworks/repositories/parametros_de_calculo_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| 3 | Spelling | advertencia | Spelling: 'Hace' should be 'Have' |
| 22 | DeadCode | advertencia | Dead code: class 'SQLAlchemyParametrosDeCalculoRepository' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |
| 43 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |

### `frameworks/repositories/resultado_de_cierre_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'Hace' should be 'Have' |
| 34 | DeadCode | advertencia | Dead code: class 'SQLAlchemyResultadoDeCierreRepository' is never used (60% confidence) |
| 35 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 52 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 66 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 79 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 105 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |

### `interface_adapters/controllers/analytics_completitud_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'AnalyticsCompletitudController' is never used (60% confidence) |
| 33 | Spelling | advertencia | Spelling: 'aplicable' should be 'applicable' |

### `interface_adapters/controllers/analytics_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | DeadCode | advertencia | Dead code: class 'AnalyticsController' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'obtener_mi_desempeno' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: method 'obtener_desempeno_de_estudiante' is never used (60% confidence) |

### `interface_adapters/controllers/analytics_informes_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 38 | DeadCode | advertencia | Dead code: class 'AnalyticsInformesController' is never used (60% confidence) |

### `interface_adapters/controllers/analytics_parametros_de_calculo_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'AnalyticsParametrosDeCalculoController' is never used (60% confidence) |

### `interface_adapters/controllers/analytics_resultado_cierre_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 26 | DeadCode | advertencia | Dead code: class 'AnalyticsResultadoCierreController' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'Foto' should be 'Photo' |

### `interface_adapters/controllers/parametros_entrada.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 11 | DeadCode | advertencia | Dead code: class 'ParametrosEntrada' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'al_dominio' is never used (60% confidence) |

### `interface_adapters/presenters/analytics_presenter.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 96 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 106 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 147 | Spelling | advertencia | Spelling: 'aplicable' should be 'applicable' |
| 153 | DeadCode | advertencia | Dead code: function 'presentar_desempeno_estudiante' is never used (60% confidence) |
| 189 | DeadCode | advertencia | Dead code: function 'presentar_tasas_error' is never used (60% confidence) |
| 203 | DeadCode | advertencia | Dead code: function 'presentar_desempeno_comision' is never used (60% confidence) |
| 218 | DeadCode | advertencia | Dead code: function 'presentar_evolucion_estudiante' is never used (60% confidence) |
| 221 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 233 | DeadCode | advertencia | Dead code: function 'presentar_evolucion_comision' is never used (60% confidence) |
| 236 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 247 | DeadCode | advertencia | Dead code: function 'presentar_ranking_preguntas' is never used (60% confidence) |
| 265 | DeadCode | advertencia | Dead code: function 'presentar_completitud' is never used (60% confidence) |
| 310 | Spelling | advertencia | Spelling: 'Foto' should be 'Photo' |
| 360 | DeadCode | advertencia | Dead code: function 'presentar_parametros' is never used (60% confidence) |
| 367 | DeadCode | advertencia | Dead code: function 'presentar_vista_previa' is never used (60% confidence) |
| 372 | DeadCode | advertencia | Dead code: function 'presentar_resultado_de_cierre' is never used (60% confidence) |
| 373 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |

### `use_cases/_acceso_a_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'AccesoAComision' is never used (60% confidence) |
| 25 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 29 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 30 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 32 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 35 | DeadCode | advertencia | Dead code: function 'exigir_abierta' is never used (60% confidence) |
| 35 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 37 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 38 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 39 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/_datos_de_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'varios' should be 'various' |
| 30 | DeadCode | advertencia | Dead code: variable 'datos' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: class 'LectorDeDatosDeCierre' is never used (60% confidence) |
| 69 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |
| 69 | Spelling | advertencia | Spelling: 'sesion' should be 'session' |

### `use_cases/_foto_de_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 20 | DeadCode | advertencia | Dead code: class 'TomadorDeFoto' is never used (60% confidence) |
| 21 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 34 | DeadCode | advertencia | Dead code: method 'tomar' is never used (60% confidence) |
| 35 | Spelling | advertencia | Spelling: 'Foto' should be 'Photo' |

### `use_cases/_periodo_abierto_de_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 9 | Spelling | advertencia | Spelling: 'componentes' should be 'components' |
| 27 | DeadCode | advertencia | Dead code: variable 'realizadas' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: class 'LectorDePeriodoAbierto' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'leer' is never used (60% confidence) |
| 45 | Spelling | advertencia | Spelling: 'visibles' should be 'visible' |

### `use_cases/consultar_parametros_de_calculo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'ConsultarParametrosDeCalculoUseCase' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 33 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/generar_reporte_de_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: variable 'nombre_archivo' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: class 'GenerarReporteDeCierreUseCase' is never used (60% confidence) |
| 23 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 31 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 37 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |

### `use_cases/guardar_parametros_de_calculo.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 16 | DeadCode | advertencia | Dead code: class 'GuardarParametrosDeCalculoUseCase' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 34 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_completitud_por_actividad.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | Spelling | advertencia | Spelling: 'aplicable' should be 'applicable' |
| 25 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'finalizadas' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'en_curso' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'suspendidas' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'sin_iniciar' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: variable 'resumen' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: class 'ObtenerCompletitudPorActividadUseCase' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 61 | Spelling | advertencia | Spelling: 'aplicable' should be 'applicable' |
| 95 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 95 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_desempeno_estudiante.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 41 | DeadCode | advertencia | Dead code: variable 'cantidad_evaluaciones' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: variable 'comision_horario' is never used (60% confidence) |
| 68 | DeadCode | advertencia | Dead code: variable 'resumen' is never used (60% confidence) |
| 72 | DeadCode | advertencia | Dead code: class 'ObtenerDesempenoEstudianteUseCase' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 133 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 133 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 133 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_desempeno_por_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | DeadCode | advertencia | Dead code: variable 'estudiante_id' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'porcentaje_aciertos_acumulado' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: variable 'actividades_pendientes' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: class 'ObtenerDesempenoPorComisionUseCase' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 71 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 71 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_evolucion_temporal_comision.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 27 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 30 | DeadCode | advertencia | Dead code: variable 'titulo_actividad' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: variable 'porcentaje_aciertos_promedio' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: class 'ObtenerEvolucionTemporalComisionUseCase' is never used (60% confidence) |
| 35 | Spelling | advertencia | Spelling: 'Serie' should be 'Series' |
| 51 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 54 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 65 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 65 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_evolucion_temporal_estudiante.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 22 | DeadCode | advertencia | Dead code: variable 'titulo_actividad' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: variable 'porcentaje_acierto' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: class 'ObtenerEvolucionTemporalEstudianteUseCase' is never used (60% confidence) |
| 28 | Spelling | advertencia | Spelling: 'Serie' should be 'Series' |
| 31 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 44 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 47 | Spelling | advertencia | Spelling: 'serie' should be 'series' |
| 71 | Spelling | advertencia | Spelling: 'serie' should be 'series' |

### `use_cases/obtener_ranking_preguntas_falladas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 32 | DeadCode | advertencia | Dead code: variable 'cantidad_presentaciones' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: variable 'cantidad_fallos' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: class 'ObtenerRankingPreguntasFalladasUseCase' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 97 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 97 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/obtener_resultado_de_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 4 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 24 | DeadCode | advertencia | Dead code: class 'ObtenerResultadoDeCierreUseCase' is never used (60% confidence) |
| 25 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 33 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 38 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 39 | Spelling | advertencia | Spelling: 'Foto' should be 'Photo' |

### `use_cases/obtener_tasa_error_por_tema.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 33 | DeadCode | advertencia | Dead code: class 'ObtenerTasaErrorPorTemaUseCase' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 56 | PEP8 | advertencia | PEP8: E501 line too long (102 > 100 characters) |
| 120 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 120 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |

### `use_cases/prever_resultado_de_cierre.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 3 | Spelling | advertencia | Spelling: 'momento' should be 'memento' |
| 18 | DeadCode | advertencia | Dead code: class 'PreverResultadoDeCierreUseCase' is never used (60% confidence) |
| 19 | Spelling | advertencia | Spelling: 'foto' should be 'photo' |
| 26 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |
| 33 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 33 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
| 34 | Spelling | advertencia | Spelling: 'comision' should be 'commission' |
