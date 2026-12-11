# Banco de Preguntas — CodeGuard

> `quality-agents` 0.4.0, análisis `full`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`codeguard-banco.json`](../corridas/2026-12-08-78b9179/codeguard-banco.json).

## Conclusión

**40 errores y 442 advertencias, y casi todo es ruido de la herramienta.** Quedan **dos
hallazgos menores**: un caso de uso que no usa nadie (`BAN-CG-01`) y líneas largas en docstrings
(`BAN-CG-02`). El defecto crítico de [`04-diseno.md`](04-diseno.md) no aparece acá.

En 3 pasadas Pylint superó el tiempo límite. Se corrió a mano sobre esos módulos, y los imports sin
uso sobre todo el contexto: no apareció nada nuevo.

## Hallazgos clasificados

| Id | Qué informa | Cantidad | Clase | Motivo |
|---|---|---|---|---|
| BAN-CG-01 | `ObtenerMateriaUseCase` sin uso (`use_cases/obtener_materia.py`) | 1 | Menor | Real: solo lo llama su propio test; la vista de componentes todavía lo lista |
| BAN-CG-02 | Líneas de más de 100 caracteres | 3 | Menor | Real; son docstrings |
| BAN-CG-03 | Resto del código muerto | 364 | Descartada | `vulture` corre archivo por archivo. Sobre todo `src/`, lo demás son 6 falsos: 2 rutas de FastAPI y 4 campos de esquemas |
| BAN-CG-04 | «Could not extract pylint score» en `__init__.py` sin sentencias | 14 | Descartada | Pylint no puntúa un archivo sin sentencias |
| BAN-CG-05 | Pylint superó el tiempo límite | 3 | Descartada | Límite de la herramienta. Verificado a mano |
| BAN-CG-06 | Pylint por debajo de 8 en dos controllers | 2 | Descartada | Cantidad de parámetros, ya en `BAN-DR-06` a `08` |
| BAN-CG-07 | Ortografía | 95 | Descartada | Son palabras en español; el diccionario es inglés |

## Resumen por chequeo

| Chequeo | Errores | Advertencias |
|---|---|---|
| PEP8 | 0 | 3 |
| Pylint | 15 | 2 |
| Complexity | 0 | 0 |
| Maintainability | 0 | 0 |
| Types | 0 | 0 |
| Security | 0 | 0 |
| UnusedImports | 2 | 0 |
| DeadCode | 23 | 342 |
| Spelling | 0 | 95 |
| **Total** | **40** | **442** |

## Por módulo

70 módulos: 56 con observaciones, 0 limpios y 14 `__init__.py` vacíos (afectados solo por `BAN-CG-04`).
`✓` aprobado · `E` errores · `A` advertencias · `·` el chequeo no informó ese módulo.

| Módulo | PEP8 | Pylint | Complexity | Maintainability | Types | Security | UnusedImports | DeadCode | Spelling |
|---|---|---|---|---|---|---|---|---|---|
| `entities/banco.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `entities/dificultad.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 4A | ✓ |
| `entities/errors.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10A | ✓ |
| `entities/eventos.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 20A | ✓ |
| `entities/importacion_preguntas.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9A | 8A |
| `entities/importancia.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 4A | ✓ |
| `entities/materia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8A | ✓ |
| `entities/metadatos_pregunta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | ✓ |
| `entities/opcion.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 3A | ✓ |
| `entities/ports/banco_repository_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3E 4A | ✓ |
| `entities/ports/comision_consulta_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3E 3A | 2A |
| `entities/ports/materia_repository_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6E 7A | ✓ |
| `entities/ports/pregunta_repository_port.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11E 6A | 1A |
| `entities/pregunta_plantilla.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10A | 3A |
| `entities/regla_de_respuesta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 14A | 8A |
| `entities/resultado_paginado_preguntas.py` | ✓ | ✓ | ✓ | ✓ | · | ✓ | ✓ | 3A | ✓ |
| `frameworks/adapters/comision_consulta_port_in_process.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | ✓ |
| `frameworks/api/bancos_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A |
| `frameworks/api/importacion_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `frameworks/api/lectura_de_importacion.py` | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 7A |
| `frameworks/api/materias_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1E | ✓ | 3A |
| `frameworks/api/preguntas_router.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A |
| `frameworks/api/schemas.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 114A | 4A |
| `frameworks/cli/cargar_datos_iniciales.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 14A |
| `frameworks/db/models.py` | ✓ | 1E | ✓ | ✓ | · | ✓ | 1E | 20A | 1A |
| `frameworks/dependencies.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9A | ✓ |
| `frameworks/repositories/banco_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | ✓ |
| `frameworks/repositories/materia_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7A | ✓ |
| `frameworks/repositories/pregunta_repository.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6A | ✓ |
| `interface_adapters/controllers/bancos_controller.py` | ✓ | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/controllers/importacion_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 1A |
| `interface_adapters/controllers/lectura_importada.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `interface_adapters/controllers/materias_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/preguntas_controller.py` | 1A | 1A | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 2A |
| `interface_adapters/controllers/preguntas_edicion_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/controllers/vista_previa_importacion_controller.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `interface_adapters/importadores/json_importador.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | 7A |
| `interface_adapters/importadores/markdown_importador.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 1A | ✓ |
| `interface_adapters/presenters/banco_presenter.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 2A |
| `interface_adapters/presenters/importacion_presenter.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4A | 7A |
| `publico.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11A | ✓ |
| `use_cases/activar_materia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |
| `use_cases/cargar_datos_iniciales.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5A | 4A |
| `use_cases/cargar_pregunta_opcion_multiple.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/cargar_pregunta_verdadero_falso.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 2A |
| `use_cases/crear_materia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/editar_materia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/editar_pregunta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/eliminar_materia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/eliminar_pregunta.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/filtrar_banco.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/importar_preguntas.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 3A | 6A |
| `use_cases/listar_materias.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/obtener_materia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/previsualizar_importacion.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | ✓ |
| `use_cases/verificar_autorizacion_materia.py` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 2A | 1A |

Módulos limpios: ninguno.

## Detalle

### `entities/banco.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 16 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |

### `entities/dificultad.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 8 | DeadCode | advertencia | Dead code: class 'Dificultad' is never used (60% confidence) |
| 11 | DeadCode | advertencia | Dead code: variable 'ALTO' is never used (60% confidence) |
| 12 | DeadCode | advertencia | Dead code: variable 'MEDIO' is never used (60% confidence) |
| 13 | DeadCode | advertencia | Dead code: variable 'BAJO' is never used (60% confidence) |

### `entities/errors.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 8 | DeadCode | advertencia | Dead code: class 'MateriaYaExiste' is never used (60% confidence) |
| 17 | DeadCode | advertencia | Dead code: class 'MateriaNoExiste' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: class 'BancoNoExiste' is never used (60% confidence) |
| 35 | DeadCode | advertencia | Dead code: class 'MateriaNoAutorizada' is never used (60% confidence) |
| 44 | DeadCode | advertencia | Dead code: class 'OpcionesInvalidas' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: class 'PreguntaNoExiste' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: class 'PreguntaInactiva' is never used (60% confidence) |
| 66 | DeadCode | advertencia | Dead code: class 'PreguntaYaEliminada' is never used (60% confidence) |
| 75 | DeadCode | advertencia | Dead code: class 'FormaDeRespuestaInvalida' is never used (60% confidence) |
| 79 | DeadCode | advertencia | Dead code: class 'ImportacionInvalida' is never used (60% confidence) |

### `entities/eventos.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'MateriaCreada' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 20 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: class 'BancoCreado' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: class 'PreguntaCargada' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 39 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: class 'PreguntaEditada' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 47 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 48 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: class 'PreguntaEliminada' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: variable 'pregunta_id' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: variable 'ocurrido_en' is never used (60% confidence) |

### `entities/importacion_preguntas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 4 | Spelling | advertencia | Spelling: 'pares' should be 'pairs' |
| 26 | Spelling | advertencia | Spelling: 'hace' should be 'have' |
| 35 | DeadCode | advertencia | Dead code: variable 'campo' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'problema' is never used (60% confidence) |
| 41 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 48 | DeadCode | advertencia | Dead code: property 'es_opcion_multiple' is never used (60% confidence) |
| 50 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 53 | DeadCode | advertencia | Dead code: method 'crear_plantilla' is never used (60% confidence) |
| 85 | DeadCode | advertencia | Dead code: variable 'posicion_original' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: variable 'total' is never used (60% confidence) |
| 93 | DeadCode | advertencia | Dead code: variable 'activas_en_banco' is never used (60% confidence) |
| 97 | DeadCode | advertencia | Dead code: variable 'pares_nuevos' is never used (60% confidence) |
| 100 | DeadCode | advertencia | Dead code: function 'analizar_importacion' is never used (60% confidence) |
| 139 | PEP8 | advertencia | PEP8: E501 line too long (102 > 100 characters) |
| 139 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 174 | Spelling | advertencia | Spelling: 'Pares' should be 'Pairs' |
| 176 | Spelling | advertencia | Spelling: 'pares' should be 'pairs' |
| 179 | Spelling | advertencia | Spelling: 'pares' should be 'pairs' |

### `entities/importancia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 8 | DeadCode | advertencia | Dead code: class 'Importancia' is never used (60% confidence) |
| 11 | DeadCode | advertencia | Dead code: variable 'ALTO' is never used (60% confidence) |
| 12 | DeadCode | advertencia | Dead code: variable 'MEDIO' is never used (60% confidence) |
| 13 | DeadCode | advertencia | Dead code: variable 'BAJO' is never used (60% confidence) |

### `entities/materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 15 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 17 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'renombrar' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'deshabilitar' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: attribute 'activa' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'activar' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: attribute 'activa' is never used (60% confidence) |

### `entities/metadatos_pregunta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 26 | DeadCode | advertencia | Dead code: property 'dificultad_valor' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: property 'importancia_valor' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: method 'desde_valores_persistidos' is never used (60% confidence) |

### `entities/opcion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 8 | DeadCode | advertencia | Dead code: class 'Opcion' is never used (60% confidence) |
| 12 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 13 | DeadCode | advertencia | Dead code: variable 'es_correcta' is never used (60% confidence) |

### `entities/ports/banco_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 11 | DeadCode | advertencia | Dead code: class 'BancoRepositoryPort' is never used (60% confidence) |
| 14 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 15 | DeadCode | error | Dead code: variable 'banco' is never used (100% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 19 | DeadCode | error | Dead code: variable 'banco_id' is never used (100% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'obtener_por_materia_id' is never used (60% confidence) |
| 23 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |

### `entities/ports/comision_consulta_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 14 | DeadCode | advertencia | Dead code: class 'ComisionConsultaPort' is never used (60% confidence) |
| 15 | Spelling | advertencia | Spelling: 'Comision' should be 'Commission' |
| 17 | DeadCode | advertencia | Dead code: method 'tiene_comisiones' is never used (60% confidence) |
| 18 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 21 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_materia' is never used (60% confidence) |
| 22 | DeadCode | error | Dead code: variable 'docente_id' is never used (100% confidence) |
| 22 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |

### `entities/ports/materia_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 11 | DeadCode | advertencia | Dead code: class 'MateriaRepositoryPort' is never used (60% confidence) |
| 14 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 15 | DeadCode | error | Dead code: variable 'materia' is never used (100% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 19 | DeadCode | error | Dead code: variable 'materia' is never used (100% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'eliminar' is never used (60% confidence) |
| 23 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 26 | DeadCode | advertencia | Dead code: method 'obtener_por_nombre' is never used (60% confidence) |
| 27 | DeadCode | error | Dead code: variable 'nombre' is never used (100% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 31 | DeadCode | error | Dead code: variable 'materia_id' is never used (100% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |
| 35 | DeadCode | error | Dead code: variable 'incluir_inactivas' is never used (100% confidence) |

### `entities/ports/pregunta_repository_port.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: class 'PreguntaRepositoryPort' is never used (60% confidence) |
| 20 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 22 | DeadCode | error | Dead code: variable 'pregunta' is never used (100% confidence) |
| 24 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 26 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 28 | DeadCode | error | Dead code: variable 'pregunta_id' is never used (100% confidence) |
| 32 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 34 | DeadCode | error | Dead code: variable 'pregunta' is never used (100% confidence) |
| 38 | DeadCode | advertencia | Dead code: method 'existen_preguntas' is never used (60% confidence) |
| 39 | DeadCode | error | Dead code: variable 'banco_id' is never used (100% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'filtrar' is never used (60% confidence) |
| 45 | DeadCode | error | Dead code: variable 'banco_id' is never used (100% confidence) |
| 46 | DeadCode | error | Dead code: variable 'unidad' is never used (100% confidence) |
| 47 | DeadCode | error | Dead code: variable 'tema' is never used (100% confidence) |
| 48 | DeadCode | error | Dead code: variable 'dificultad' is never used (100% confidence) |
| 49 | DeadCode | error | Dead code: variable 'importancia' is never used (100% confidence) |
| 50 | DeadCode | error | Dead code: variable 'pagina' is never used (100% confidence) |
| 51 | DeadCode | error | Dead code: variable 'tamanio_pagina' is never used (100% confidence) |

### `entities/pregunta_plantilla.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 41 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 48 | DeadCode | advertencia | Dead code: variable 'fecha_creacion' is never used (60% confidence) |
| 85 | DeadCode | advertencia | Dead code: property 'regla' is never used (60% confidence) |
| 87 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 90 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 104 | DeadCode | advertencia | Dead code: method 'editar' is never used (60% confidence) |
| 115 | DeadCode | advertencia | Dead code: method 'eliminar' is never used (60% confidence) |
| 135 | DeadCode | advertencia | Dead code: variable 'fecha_creacion' is never used (60% confidence) |
| 172 | DeadCode | advertencia | Dead code: property 'regla' is never used (60% confidence) |
| 174 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 177 | DeadCode | advertencia | Dead code: method 'crear' is never used (60% confidence) |
| 193 | DeadCode | advertencia | Dead code: method 'editar' is never used (60% confidence) |
| 207 | DeadCode | advertencia | Dead code: method 'eliminar' is never used (60% confidence) |

### `entities/regla_de_respuesta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 22 | DeadCode | advertencia | Dead code: class 'ReglaVerdaderoFalso' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'tipo' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'validar' is never used (60% confidence) |
| 32 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 38 | DeadCode | advertencia | Dead code: method 'contenido_correcto' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: method 'textos_de_opciones' is never used (60% confidence) |
| 43 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 46 | DeadCode | advertencia | Dead code: method 'texto_de_respuesta' is never used (60% confidence) |
| 47 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 48 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 50 | DeadCode | advertencia | Dead code: method 'clave_de_histograma' is never used (60% confidence) |
| 51 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 52 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 55 | DeadCode | advertencia | Dead code: class 'ReglaOpcionMultiple' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'tipo' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: method 'validar' is never used (60% confidence) |
| 76 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 84 | DeadCode | advertencia | Dead code: method 'contenido_correcto' is never used (60% confidence) |
| 88 | DeadCode | advertencia | Dead code: method 'textos_de_opciones' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: method 'texto_de_respuesta' is never used (60% confidence) |
| 99 | DeadCode | advertencia | Dead code: method 'clave_de_histograma' is never used (60% confidence) |

### `entities/resultado_paginado_preguntas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: class 'ResultadoPaginadoPreguntas' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: variable 'preguntas' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'total' is never used (60% confidence) |

### `frameworks/adapters/comision_consulta_port_in_process.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 25 | DeadCode | advertencia | Dead code: method 'tiene_comisiones' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: method 'esta_asignado_a_materia' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: function 'crear_adaptador_de_comisiones' is never used (60% confidence) |

### `frameworks/api/bancos_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 47 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/importacion_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 34 | DeadCode | advertencia | Dead code: function 'previsualizar_importacion' is never used (60% confidence) |
| 46 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 54 | DeadCode | advertencia | Dead code: function 'importar_preguntas' is never used (60% confidence) |
| 67 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/lectura_de_importacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 4 | PEP8 | advertencia | PEP8: E501 line too long (101 > 100 characters) |
| 35 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 37 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 38 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 42 | DeadCode | advertencia | Dead code: function 'leer_archivo' is never used (60% confidence) |
| 81 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 87 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 147 | Spelling | advertencia | Spelling: 'caracteres' should be 'characters' |
| 149 | Spelling | advertencia | Spelling: 'ser' should be 'set' |

### `frameworks/api/materias_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 52 | Spelling | advertencia | Spelling: 'responde' should be 'respond,' |
| 74 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 115 | Spelling | advertencia | Spelling: 'Fase' should be 'Faze,' |

### `frameworks/api/preguntas_router.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 51 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 77 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 79 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 109 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |
| 141 | Spelling | advertencia | Spelling: 'Responde' should be 'Respond,' |

### `frameworks/api/schemas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: variable 'MAX_PREGUNTAS_POR_ARCHIVO' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: class 'CrearMateriaRequest' is never used (60% confidence) |
| 24 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: class 'EditarMateriaRequest' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: class 'MateriaResponse' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 38 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 41 | DeadCode | advertencia | Dead code: class 'MateriaBasicaResponse' is never used (60% confidence) |
| 44 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 45 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 46 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 49 | DeadCode | advertencia | Dead code: class 'MateriaListItemResponse' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 55 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas_activas' is never used (60% confidence) |
| 56 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: variable 'es_correcta' is never used (60% confidence) |
| 66 | DeadCode | advertencia | Dead code: class 'CargarPreguntaOpcionMultipleRequest' is never used (60% confidence) |
| 69 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 70 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 72 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 73 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 74 | DeadCode | advertencia | Dead code: variable 'dificultad' is never used (60% confidence) |
| 75 | DeadCode | advertencia | Dead code: variable 'importancia' is never used (60% confidence) |
| 81 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 83 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 84 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 85 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 86 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 87 | DeadCode | advertencia | Dead code: variable 'dificultad' is never used (60% confidence) |
| 88 | DeadCode | advertencia | Dead code: variable 'importancia' is never used (60% confidence) |
| 89 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 92 | DeadCode | advertencia | Dead code: class 'CargarPreguntaVerdaderoFalsoRequest' is never used (60% confidence) |
| 93 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 95 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 96 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 97 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 98 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 99 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 100 | DeadCode | advertencia | Dead code: variable 'dificultad' is never used (60% confidence) |
| 101 | DeadCode | advertencia | Dead code: variable 'importancia' is never used (60% confidence) |
| 104 | DeadCode | advertencia | Dead code: class 'EditarPreguntaRequest' is never used (60% confidence) |
| 108 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 111 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 112 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 113 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 114 | DeadCode | advertencia | Dead code: variable 'dificultad' is never used (60% confidence) |
| 115 | DeadCode | advertencia | Dead code: variable 'importancia' is never used (60% confidence) |
| 116 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 117 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 121 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 123 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 124 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 125 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 126 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 127 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 128 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 129 | DeadCode | advertencia | Dead code: variable 'dificultad' is never used (60% confidence) |
| 130 | DeadCode | advertencia | Dead code: variable 'importancia' is never used (60% confidence) |
| 131 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 134 | DeadCode | advertencia | Dead code: class 'PreguntasPaginadasResponse' is never used (60% confidence) |
| 137 | DeadCode | advertencia | Dead code: variable 'preguntas' is never used (60% confidence) |
| 138 | DeadCode | advertencia | Dead code: variable 'total' is never used (60% confidence) |
| 141 | DeadCode | advertencia | Dead code: class 'OpcionImportadaSchema' is never used (60% confidence) |
| 144 | DeadCode | advertencia | Dead code: variable 'model_config' is never used (60% confidence) |
| 146 | DeadCode | advertencia | Dead code: variable 'es_correcta' is never used (60% confidence) |
| 152 | DeadCode | advertencia | Dead code: variable 'model_config' is never used (60% confidence) |
| 154 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 155 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 156 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 157 | DeadCode | advertencia | Dead code: variable 'dificultad' is never used (60% confidence) |
| 158 | DeadCode | advertencia | Dead code: variable 'importancia' is never used (60% confidence) |
| 161 | DeadCode | advertencia | Dead code: class 'OpcionMultipleImportadaSchema' is never used (60% confidence) |
| 164 | DeadCode | advertencia | Dead code: variable 'tipo' is never used (60% confidence) |
| 165 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 168 | DeadCode | advertencia | Dead code: class 'VerdaderoFalsoImportadaSchema' is never used (60% confidence) |
| 169 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 171 | DeadCode | advertencia | Dead code: variable 'tipo' is never used (60% confidence) |
| 172 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 175 | DeadCode | advertencia | Dead code: class 'ImportacionRequest' is never used (60% confidence) |
| 182 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 183 | DeadCode | advertencia | Dead code: variable 'archivo' is never used (60% confidence) |
| 189 | DeadCode | advertencia | Dead code: variable 'motivo' is never used (60% confidence) |
| 190 | DeadCode | advertencia | Dead code: variable 'mensaje' is never used (60% confidence) |
| 196 | DeadCode | advertencia | Dead code: variable 'posicion' is never used (60% confidence) |
| 197 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 198 | DeadCode | advertencia | Dead code: variable 'campo' is never used (60% confidence) |
| 199 | DeadCode | advertencia | Dead code: variable 'problema' is never used (60% confidence) |
| 205 | DeadCode | advertencia | Dead code: variable 'posicion' is never used (60% confidence) |
| 206 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 207 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 208 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 209 | DeadCode | advertencia | Dead code: variable 'dificultad' is never used (60% confidence) |
| 210 | DeadCode | advertencia | Dead code: variable 'importancia' is never used (60% confidence) |
| 211 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 212 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 218 | DeadCode | advertencia | Dead code: variable 'posicion' is never used (60% confidence) |
| 219 | DeadCode | advertencia | Dead code: variable 'enunciado' is never used (60% confidence) |
| 220 | DeadCode | advertencia | Dead code: variable 'posicion_original' is never used (60% confidence) |
| 226 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 227 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 230 | DeadCode | advertencia | Dead code: class 'VistaPreviaImportacionResponse' is never used (60% confidence) |
| 233 | DeadCode | advertencia | Dead code: variable 'rechazo' is never used (60% confidence) |
| 234 | DeadCode | advertencia | Dead code: variable 'total' is never used (60% confidence) |
| 235 | DeadCode | advertencia | Dead code: variable 'errores' is never used (60% confidence) |
| 236 | DeadCode | advertencia | Dead code: variable 'a_importar' is never used (60% confidence) |
| 237 | DeadCode | advertencia | Dead code: variable 'duplicadas' is never used (60% confidence) |
| 238 | DeadCode | advertencia | Dead code: variable 'pares_nuevos' is never used (60% confidence) |
| 241 | DeadCode | advertencia | Dead code: class 'ImportacionResponse' is never used (60% confidence) |
| 244 | DeadCode | advertencia | Dead code: variable 'agregadas' is never used (60% confidence) |
| 245 | DeadCode | advertencia | Dead code: variable 'omitidas' is never used (60% confidence) |
| 246 | DeadCode | advertencia | Dead code: variable 'total_activas' is never used (60% confidence) |

### `frameworks/cli/cargar_datos_iniciales.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'Comando' should be 'Commando' |
| 60 | Spelling | advertencia | Spelling: 'argumentos' should be 'arguments' |
| 61 | Spelling | advertencia | Spelling: 'argumentos' should be 'arguments' |
| 61 | Spelling | advertencia | Spelling: 'comandos' should be 'commandos' |
| 69 | Spelling | advertencia | Spelling: 'argumentos' should be 'arguments' |
| 116 | Spelling | advertencia | Spelling: 'simular' should be 'similar,' |
| 119 | Spelling | advertencia | Spelling: 'simular' should be 'similar,' |
| 119 | Spelling | advertencia | Spelling: 'simular' should be 'similar,' |
| 133 | Spelling | advertencia | Spelling: 'argumentos' should be 'arguments' |
| 138 | Spelling | advertencia | Spelling: 'argumentos' should be 'arguments' |
| 155 | Spelling | advertencia | Spelling: 'argumentos' should be 'arguments' |
| 156 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 170 | Spelling | advertencia | Spelling: 'argumentos' should be 'arguments' |
| 174 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |

### `frameworks/db/models.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | error | pylint execution timed out (>10s) |
| — | UnusedImports | error | pylint execution timed out (>5s) |
| 17 | DeadCode | advertencia | Dead code: class 'MateriaModel' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: variable 'nombre' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 29 | DeadCode | advertencia | Dead code: class 'BancoModel' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 37 | DeadCode | advertencia | Dead code: variable 'materia_id' is never used (60% confidence) |
| 42 | DeadCode | advertencia | Dead code: class 'PreguntaPlantillaModel' is never used (60% confidence) |
| 45 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 51 | DeadCode | advertencia | Dead code: variable 'id' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: variable 'banco_id' is never used (60% confidence) |
| 57 | DeadCode | advertencia | Dead code: variable 'tipo' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: variable 'texto' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: variable 'respuesta_correcta' is never used (60% confidence) |
| 61 | DeadCode | advertencia | Dead code: variable 'unidad_tematica' is never used (60% confidence) |
| 62 | DeadCode | advertencia | Dead code: variable 'tema' is never used (60% confidence) |
| 63 | DeadCode | advertencia | Dead code: variable 'dificultad' is never used (60% confidence) |
| 64 | DeadCode | advertencia | Dead code: variable 'importancia' is never used (60% confidence) |
| 65 | DeadCode | advertencia | Dead code: variable 'activa' is never used (60% confidence) |
| 66 | DeadCode | advertencia | Dead code: variable 'fecha_creacion' is never used (60% confidence) |

### `frameworks/dependencies.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 64 | DeadCode | advertencia | Dead code: function 'get_materias_controller' is never used (60% confidence) |
| 79 | DeadCode | advertencia | Dead code: function 'get_preguntas_controller' is never used (60% confidence) |
| 90 | DeadCode | advertencia | Dead code: function 'get_preguntas_edicion_controller' is never used (60% confidence) |
| 102 | DeadCode | advertencia | Dead code: function 'get_bancos_controller' is never used (60% confidence) |
| 119 | DeadCode | advertencia | Dead code: function 'get_vista_previa_importacion_controller' is never used (60% confidence) |
| 126 | DeadCode | advertencia | Dead code: function 'get_importacion_controller' is never used (60% confidence) |
| 143 | DeadCode | advertencia | Dead code: variable 'require_docente' is never used (60% confidence) |
| 146 | DeadCode | advertencia | Dead code: variable 'require_docente_o_administrador' is never used (60% confidence) |
| 153 | DeadCode | advertencia | Dead code: variable 'require_administrador' is never used (60% confidence) |

### `frameworks/repositories/banco_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'SQLAlchemyBancoRepository' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 34 | DeadCode | advertencia | Dead code: method 'obtener_por_materia_id' is never used (60% confidence) |

### `frameworks/repositories/materia_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'SQLAlchemyMateriaRepository' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 27 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |
| 36 | DeadCode | advertencia | Dead code: method 'eliminar' is never used (60% confidence) |
| 54 | DeadCode | advertencia | Dead code: method 'obtener_por_nombre' is never used (60% confidence) |
| 64 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 71 | DeadCode | advertencia | Dead code: method 'listar' is never used (60% confidence) |

### `frameworks/repositories/pregunta_repository.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 137 | DeadCode | advertencia | Dead code: class 'SQLAlchemyPreguntaRepository' is never used (60% confidence) |
| 144 | DeadCode | advertencia | Dead code: method 'guardar' is never used (60% confidence) |
| 156 | DeadCode | advertencia | Dead code: method 'obtener_por_id' is never used (60% confidence) |
| 165 | DeadCode | advertencia | Dead code: method 'existen_preguntas' is never used (60% confidence) |
| 171 | DeadCode | advertencia | Dead code: method 'filtrar' is never used (60% confidence) |
| 214 | DeadCode | advertencia | Dead code: method 'actualizar' is never used (60% confidence) |

### `interface_adapters/controllers/bancos_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 7.00/10 (< 8.0). Run 'pylint bancos_controller.py' for details. |
| 14 | DeadCode | advertencia | Dead code: class 'BancosController' is never used (60% confidence) |
| 21 | DeadCode | advertencia | Dead code: method 'filtrar_preguntas' is never used (60% confidence) |

### `interface_adapters/controllers/importacion_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'comando' should be 'commando' |
| 18 | DeadCode | advertencia | Dead code: class 'ImportacionController' is never used (60% confidence) |

### `interface_adapters/controllers/lectura_importada.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 53 | DeadCode | advertencia | Dead code: function 'lecturas_de' is never used (60% confidence) |
| 58 | DeadCode | advertencia | Dead code: function 'rechazo_de' is never used (60% confidence) |

### `interface_adapters/controllers/materias_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: class 'MateriasController' is never used (60% confidence) |

### `interface_adapters/controllers/preguntas_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| — | Pylint | advertencia | ⚠ Pylint score: 7.37/10 (< 8.0). Run 'pylint preguntas_controller.py' for details. |
| 1 | PEP8 | advertencia | PEP8: E501 line too long (115 > 100 characters) |
| 25 | DeadCode | advertencia | Dead code: class 'PreguntasController' is never used (60% confidence) |
| 50 | Spelling | advertencia | Spelling: 'pares' should be 'pairs' |
| 72 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |

### `interface_adapters/controllers/preguntas_edicion_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 23 | DeadCode | advertencia | Dead code: class 'PreguntasEdicionController' is never used (60% confidence) |

### `interface_adapters/controllers/vista_previa_importacion_controller.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'VistaPreviaImportacionController' is never used (60% confidence) |
| 28 | DeadCode | advertencia | Dead code: method 'vista_previa' is never used (60% confidence) |
| 32 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 33 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |

### `interface_adapters/importadores/json_importador.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 28 | Spelling | advertencia | Spelling: 'caracteres' should be 'characters' |
| 37 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 49 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 71 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 71 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 73 | Spelling | advertencia | Spelling: 'ser' should be 'set' |
| 76 | DeadCode | advertencia | Dead code: function 'leer_json' is never used (60% confidence) |
| 86 | Spelling | advertencia | Spelling: 'ser' should be 'set' |

### `interface_adapters/importadores/markdown_importador.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 67 | DeadCode | advertencia | Dead code: function 'leer_cuestionario' is never used (60% confidence) |

### `interface_adapters/presenters/banco_presenter.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 48 | DeadCode | advertencia | Dead code: variable 'cantidad_preguntas_activas' is never used (60% confidence) |
| 77 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 101 | DeadCode | advertencia | Dead code: function 'presentar_materia_creada' is never used (60% confidence) |
| 106 | DeadCode | advertencia | Dead code: function 'presentar_materia_basica' is never used (60% confidence) |
| 111 | DeadCode | advertencia | Dead code: function 'presentar_materias' is never used (60% confidence) |
| 147 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 170 | DeadCode | advertencia | Dead code: function 'presentar_preguntas_paginadas' is never used (60% confidence) |

### `interface_adapters/presenters/importacion_presenter.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: variable 'motivo' is never used (60% confidence) |
| 22 | DeadCode | advertencia | Dead code: variable 'mensaje' is never used (60% confidence) |
| 37 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 87 | DeadCode | advertencia | Dead code: function 'presentar_vista_previa' is never used (60% confidence) |
| 88 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 93 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 96 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 98 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 101 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 103 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 107 | DeadCode | advertencia | Dead code: function 'presentar_importacion' is never used (60% confidence) |

### `publico.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 45 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 59 | DeadCode | advertencia | Dead code: variable 'opciones' is never used (60% confidence) |
| 60 | DeadCode | advertencia | Dead code: variable 'como_texto' is never used (60% confidence) |
| 83 | DeadCode | advertencia | Dead code: class 'MateriasDeBanco' is never used (60% confidence) |
| 90 | DeadCode | advertencia | Dead code: method 'obtener' is never used (60% confidence) |
| 100 | DeadCode | advertencia | Dead code: class 'PreguntasDeBanco' is never used (60% confidence) |
| 108 | DeadCode | advertencia | Dead code: method 'contar_activas' is never used (60% confidence) |
| 117 | DeadCode | advertencia | Dead code: method 'listar_ids_activas' is never used (60% confidence) |
| 136 | DeadCode | advertencia | Dead code: method 'detalle_de_correccion' is never used (60% confidence) |
| 148 | DeadCode | advertencia | Dead code: method 'niveles' is never used (60% confidence) |
| 155 | DeadCode | advertencia | Dead code: method 'corregir' is never used (60% confidence) |

### `use_cases/activar_materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'ActivarMateriaUseCase' is never used (60% confidence) |
| 13 | Spelling | advertencia | Spelling: 'normales' should be 'normals' |
| 19 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/cargar_datos_iniciales.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 30 | Spelling | advertencia | Spelling: 'falso' should be 'false' |
| 41 | DeadCode | advertencia | Dead code: variable 'origen' is never used (60% confidence) |
| 51 | DeadCode | advertencia | Dead code: variable 'materia_creada' is never used (60% confidence) |
| 52 | DeadCode | advertencia | Dead code: variable 'cargadas' is never used (60% confidence) |
| 53 | DeadCode | advertencia | Dead code: variable 'omitidas' is never used (60% confidence) |
| 82 | DeadCode | advertencia | Dead code: class 'CargarDatosInicialesUseCase' is never used (60% confidence) |
| 102 | Spelling | advertencia | Spelling: 'simular' should be 'similar,' |
| 103 | Spelling | advertencia | Spelling: 'simular' should be 'similar,' |
| 119 | Spelling | advertencia | Spelling: 'simular' should be 'similar,' |

### `use_cases/cargar_pregunta_opcion_multiple.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 17 | DeadCode | advertencia | Dead code: class 'CargarPreguntaOpcionMultipleUseCase' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/cargar_pregunta_verdadero_falso.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 1 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 16 | DeadCode | advertencia | Dead code: class 'CargarPreguntaVerdaderoFalsoUseCase' is never used (60% confidence) |
| 17 | Spelling | advertencia | Spelling: 'Falso' should be 'False' |
| 30 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/crear_materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 13 | DeadCode | advertencia | Dead code: class 'CrearMateriaUseCase' is never used (60% confidence) |
| 25 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/editar_materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'EditarMateriaUseCase' is never used (60% confidence) |
| 19 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/editar_pregunta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 21 | DeadCode | advertencia | Dead code: class 'EditarPreguntaUseCase' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/eliminar_materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'EliminarMateriaUseCase' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/eliminar_pregunta.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 18 | DeadCode | advertencia | Dead code: class 'EliminarPreguntaUseCase' is never used (60% confidence) |
| 32 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/filtrar_banco.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 16 | DeadCode | advertencia | Dead code: class 'FiltrarBancoUseCase' is never used (60% confidence) |
| 30 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/importar_preguntas.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 22 | DeadCode | advertencia | Dead code: variable 'omitidas' is never used (60% confidence) |
| 23 | DeadCode | advertencia | Dead code: variable 'total_activas' is never used (60% confidence) |
| 26 | DeadCode | advertencia | Dead code: class 'ImportarPreguntasUseCase' is never used (60% confidence) |
| 53 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 56 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 59 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 62 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 65 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |
| 66 | Spelling | advertencia | Spelling: 'analisis' should be 'analysis' |

### `use_cases/listar_materias.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 15 | DeadCode | advertencia | Dead code: class 'ListarMateriasUseCase' is never used (60% confidence) |
| 31 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/obtener_materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 11 | DeadCode | advertencia | Dead code: class 'ObtenerMateriaUseCase' is never used (60% confidence) |
| 18 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/previsualizar_importacion.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 19 | DeadCode | advertencia | Dead code: class 'PrevisualizarImportacionUseCase' is never used (60% confidence) |
| 33 | DeadCode | advertencia | Dead code: method 'execute' is never used (60% confidence) |

### `use_cases/verificar_autorizacion_materia.py`

| Línea | Chequeo | Severidad | Mensaje |
|---|---|---|---|
| 12 | DeadCode | advertencia | Dead code: class 'VerificarAutorizacionMateriaService' is never used (60% confidence) |
| 15 | Spelling | advertencia | Spelling: 'varios' should be 'various' |
| 26 | DeadCode | advertencia | Dead code: method 'verificar' is never used (60% confidence) |
