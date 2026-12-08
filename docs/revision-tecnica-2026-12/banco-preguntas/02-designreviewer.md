# Banco de Preguntas — DesignReviewer

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`designreviewer.json`](../corridas/2026-12-08-78b9179/designreviewer.json).

## Conclusión

**0 críticas y 32 advertencias:** 14 menores y 18 descartadas, ninguna mayor. La herramienta no vio ninguno
de los defectos de comportamiento de [`04-diseno.md`](04-diseno.md).

## Hallazgos

| Id | Analizador | Módulo | Medido / umbral | Clase | Observación |
|---|---|---|---|---|---|
| BAN-DR-01 | DataClumps | `interface_adapters/controllers/preguntas_controller.py`  | 2 / 2 | Menor | Los datos de la pregunta viajan sueltos |
| BAN-DR-02 | DataClumps | `publico.py`  | 2 / 2 | Menor | Los filtros podrían ser un objeto |
| BAN-DR-03 | LongMethod | `frameworks/repositories/pregunta_repository.py` SQLAlchemyPreguntaRepository | 42 / 40 | Menor | Consulta con filtros; legible |
| BAN-DR-04 | LongParameterList | `entities/ports/pregunta_repository_port.py` PreguntaRepositoryPort | 7 / 5 | Menor | Los filtros podrían ser un objeto |
| BAN-DR-05 | LongParameterList | `frameworks/repositories/pregunta_repository.py` SQLAlchemyPreguntaRepository | 7 / 5 | Menor | Los filtros podrían ser un objeto |
| BAN-DR-06 | LongParameterList | `interface_adapters/controllers/bancos_controller.py` BancosController | 8 / 5 | Menor | Los filtros podrían ser un objeto |
| BAN-DR-07 | LongParameterList | `interface_adapters/controllers/preguntas_controller.py` PreguntasController | 8 / 5 | Menor | Los datos de la pregunta viajan sueltos |
| BAN-DR-08 | LongParameterList | `interface_adapters/controllers/preguntas_controller.py` PreguntasController | 8 / 5 | Menor | Los datos de la pregunta viajan sueltos |
| BAN-DR-09 | LongParameterList | `interface_adapters/controllers/preguntas_edicion_controller.py` PreguntasEdicionController | 9 / 5 | Menor | Los datos de la pregunta viajan sueltos |
| BAN-DR-10 | LongParameterList | `use_cases/cargar_datos_iniciales.py` CargarDatosInicialesUseCase | 6 / 5 | Menor | Muchas dependencias en un caso de uso de carga |
| BAN-DR-11 | LongParameterList | `use_cases/filtrar_banco.py` FiltrarBancoUseCase | 8 / 5 | Menor | Los filtros podrían ser un objeto |
| BAN-DR-12 | PrimitiveObsession | `interface_adapters/controllers/preguntas_controller.py` PreguntasController.cargar_pregunta_opcion_multiple | 3 / 3 | Menor | Podrían viajar como `MetadatosPregunta` |
| BAN-DR-13 | PrimitiveObsession | `interface_adapters/controllers/preguntas_controller.py` PreguntasController.cargar_pregunta_verdadero_falso | 3 / 3 | Menor | Podrían viajar como `MetadatosPregunta` |
| BAN-DR-14 | PrimitiveObsession | `interface_adapters/controllers/preguntas_edicion_controller.py` PreguntasEdicionController.editar_pregunta | 3 / 3 | Menor | Podrían viajar como `MetadatosPregunta` |
| BAN-DR-15 | DataClumps | `frameworks/api/preguntas_router.py`  | 3 / 2 | Descartada | Firmas que impone FastAPI |
| BAN-DR-16 | DataClumps | `frameworks/api/preguntas_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| BAN-DR-17 | FanOut | `frameworks/cli/cargar_datos_iniciales.py`  | 8 / 7 | Descartada | Guion de arranque: arma sus dependencias |
| BAN-DR-18 | FeatureEnvy | `frameworks/repositories/materia_repository.py` SQLAlchemyMateriaRepository | 3 / 2 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| BAN-DR-19 | LCOM | `entities/materia.py` Materia | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| BAN-DR-20 | LCOM | `entities/metadatos_pregunta.py` MetadatosPregunta | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| BAN-DR-21 | LCOM | `entities/regla_de_respuesta.py` ReglaOpcionMultiple | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| BAN-DR-22 | LongParameterList | `frameworks/api/bancos_router.py`  | 9 / 5 | Descartada | Firmas que impone FastAPI |
| BAN-DR-23 | PrimitiveObsession | `entities/metadatos_pregunta.py` MetadatosPregunta.desde_valores_persistidos | 5 / 3 | Descartada | Es la fábrica del objeto de valor a partir de textos |
| BAN-DR-24 | PrimitiveObsession | `entities/regla_de_respuesta.py` ReglaVerdaderoFalso.validar | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
| BAN-DR-25 | PrimitiveObsession | `entities/regla_de_respuesta.py` ReglaVerdaderoFalso.es_correcta | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
| BAN-DR-26 | PrimitiveObsession | `entities/regla_de_respuesta.py` ReglaVerdaderoFalso.texto_de_respuesta | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
| BAN-DR-27 | PrimitiveObsession | `entities/regla_de_respuesta.py` ReglaVerdaderoFalso.clave_de_histograma | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
| BAN-DR-28 | PrimitiveObsession | `entities/regla_de_respuesta.py` ReglaOpcionMultiple.validar | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
| BAN-DR-29 | PrimitiveObsession | `entities/regla_de_respuesta.py` ReglaOpcionMultiple.es_correcta | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
| BAN-DR-30 | PrimitiveObsession | `entities/regla_de_respuesta.py` ReglaOpcionMultiple.texto_de_respuesta | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
| BAN-DR-31 | PrimitiveObsession | `entities/regla_de_respuesta.py` ReglaOpcionMultiple.clave_de_histograma | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
| BAN-DR-32 | PrimitiveObsession | `publico.py` PreguntasDeBanco.corregir | 1 / 0 | Descartada | El contenido de la respuesta es JSON con forma propia de cada tipo; la regla lo valida |
