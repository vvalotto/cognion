# Actividad Evaluativa — DesignReviewer

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`designreviewer.json`](../corridas/2026-12-08-78b9179/designreviewer.json).

## Conclusión

**0 críticas y 66 advertencias:** 2 mayores, 28 menores y 36 descartadas. La herramienta no vio ninguno
de los defectos de comportamiento de [`04-diseno.md`](04-diseno.md).

## Hallazgos

| Id | Analizador | Módulo | Medido / umbral | Clase | Observación |
|---|---|---|---|---|---|
| ACT-DR-01 | LongMethod | `use_cases/cerrar_actividad.py` CerrarActividadUseCase | 42 / 40 | Mayor | Cerrar, finalizar y notificar sin tolerar fallas intermedias (`ACT-DI-02`) |
| ACT-DR-02 | LongMethod | `use_cases/iniciar_evaluacion.py` IniciarEvaluacionUseCase | 63 / 40 | Mayor | Concentra las validaciones del inicio y faltan dos (`ACT-DI-01`, `03`) |
| ACT-DR-03 | DataClumps | `entities/conduccion_de_pregunta.py`  | 2 / 2 | Menor | Datos que viajan juntos |
| ACT-DR-04 | DataClumps | `entities/ports/notificacion_port.py`  | 3 / 2 | Menor | Los datos de la actividad podrían viajar juntos |
| ACT-DR-05 | DataClumps | `entities/ports/pregunta_consulta_port.py`  | 2 / 2 | Menor | Materia, unidad y tema podrían ser un filtro |
| ACT-DR-06 | DataClumps | `frameworks/adapters/notificacion_port_in_process.py`  | 3 / 2 | Menor | Los datos de la actividad podrían viajar juntos |
| ACT-DR-07 | DataClumps | `frameworks/adapters/pregunta_consulta_port_in_process.py`  | 2 / 2 | Menor | Materia, unidad y tema podrían ser un filtro |
| ACT-DR-08 | DataClumps | `use_cases/listar_sesiones_en_vivo.py`  | 2 / 2 | Menor | Datos que viajan juntos |
| ACT-DR-09 | FeatureEnvy | `use_cases/obtener_revision_evaluacion.py` ObtenerRevisionEvaluacionUseCase | 4 / 1 | Menor | Armar la fila de revisión podría vivir en `RevisionEvaluacion` |
| ACT-DR-10 | LongMethod | `use_cases/crear_actividad_periodo_abierto.py` CrearActividadPeriodoAbiertoUseCase | 70 / 40 | Menor | Secuencia lineal; legible |
| ACT-DR-11 | LongMethod | `use_cases/crear_sesion_en_vivo.py` CrearSesionEnVivoUseCase | 50 / 40 | Menor | Secuencia lineal; legible |
| ACT-DR-12 | LongMethod | `use_cases/registrar_respuesta.py` RegistrarRespuestaUseCase | 48 / 40 | Menor | Secuencia lineal; legible |
| ACT-DR-13 | LongParameterList | `entities/actividad_evaluativa_en_vivo.py` ActividadEvaluativaEnVivo | 7 / 5 | Menor | Muchos datos sueltos al construir |
| ACT-DR-14 | LongParameterList | `entities/actividad_evaluativa_periodo_abierto.py` ActividadEvaluativaPeriodoAbierto | 10 / 5 | Menor | Muchos datos sueltos al construir |
| ACT-DR-15 | LongParameterList | `entities/participacion_en_vivo.py` ParticipacionEnVivo | 6 / 5 | Menor | Muchos datos sueltos al construir |
| ACT-DR-16 | LongParameterList | `entities/ports/notificacion_port.py` NotificacionPort | 7 / 5 | Menor | Los datos de la actividad podrían viajar juntos |
| ACT-DR-17 | LongParameterList | `frameworks/adapters/notificacion_port_in_process.py` NotificacionPortInProcess | 7 / 5 | Menor | Los datos de la actividad podrían viajar juntos |
| ACT-DR-18 | LongParameterList | `interface_adapters/controllers/actividades_controller.py` ActividadesController | 10 / 5 | Menor | Muchos datos sueltos al construir |
| ACT-DR-19 | LongParameterList | `interface_adapters/controllers/sesiones_en_vivo_controller.py` SesionesEnVivoController | 6 / 5 | Menor | Muchos datos sueltos al construir |
| ACT-DR-20 | LongParameterList | `use_cases/cerrar_actividad.py` CerrarActividadUseCase | 7 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-21 | LongParameterList | `use_cases/cerrar_pregunta_actual.py` CerrarPreguntaActualUseCase | 7 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-22 | LongParameterList | `use_cases/crear_actividad_periodo_abierto.py` CrearActividadPeriodoAbiertoUseCase | 6 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-23 | LongParameterList | `use_cases/crear_actividad_periodo_abierto.py` CrearActividadPeriodoAbiertoUseCase | 10 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-24 | LongParameterList | `use_cases/crear_sesion_en_vivo.py` CrearSesionEnVivoUseCase | 6 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-25 | LongParameterList | `use_cases/eliminar_actividad.py` EliminarActividadUseCase | 6 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-26 | LongParameterList | `use_cases/finalizar_sesion_en_vivo.py` FinalizarSesionEnVivoUseCase | 6 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-27 | LongParameterList | `use_cases/iniciar_sesion_en_vivo.py` IniciarSesionEnVivoUseCase | 6 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-28 | LongParameterList | `use_cases/responder_pregunta_en_vivo.py` ResponderPreguntaEnVivoUseCase | 6 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-29 | LongParameterList | `use_cases/unirse_a_sesion_en_vivo.py` UnirseASesionEnVivoUseCase | 6 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-30 | LongParameterList | `use_cases/verificar_vencimientos.py` VerificarVencimientosUseCase | 6 / 5 | Menor | Muchas dependencias o datos sueltos en el caso de uso |
| ACT-DR-31 | DataClumps | `frameworks/api/actividades_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| ACT-DR-32 | DataClumps | `frameworks/api/actividades_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| ACT-DR-33 | DataClumps | `frameworks/api/evaluaciones_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| ACT-DR-34 | DataClumps | `frameworks/api/evaluaciones_router.py`  | 4 / 2 | Descartada | Firmas que impone FastAPI |
| ACT-DR-35 | DataClumps | `frameworks/api/sesiones_en_vivo_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| ACT-DR-36 | DataClumps | `frameworks/api/sesiones_en_vivo_router.py`  | 11 / 2 | Descartada | Firmas que impone FastAPI |
| ACT-DR-37 | FeatureEnvy | `entities/eventos.py` ActividadEvaluativaCreada | 4 / 0 | Descartada | Serializar el evento es su tarea |
| ACT-DR-38 | LCOM | `entities/actividad_evaluativa_en_vivo.py` ActividadEvaluativaEnVivo | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| ACT-DR-39 | LCOM | `entities/evaluacion.py` Evaluacion | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| ACT-DR-40 | LCOM | `frameworks/repositories/actividad_query_repository.py` SQLAlchemyActividadQueryRepository | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| ACT-DR-41 | PrimitiveObsession | `entities/evaluacion.py` Evaluacion.registrar_respuesta | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-42 | PrimitiveObsession | `entities/eventos.py` ActividadEvaluativaCreada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-43 | PrimitiveObsession | `entities/eventos.py` PeriodoDisponibilidadModificado.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-44 | PrimitiveObsession | `entities/eventos.py` TituloActividadModificado.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-45 | PrimitiveObsession | `entities/eventos.py` EvaluacionIniciada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-46 | PrimitiveObsession | `entities/eventos.py` RespuestaRegistrada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-47 | PrimitiveObsession | `entities/eventos.py` EvaluacionSuspendida.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-48 | PrimitiveObsession | `entities/eventos.py` EvaluacionFinalizada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-49 | PrimitiveObsession | `entities/eventos_base.py` HechoSinDatos.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-50 | PrimitiveObsession | `entities/eventos_en_vivo.py` SesionEnVivoCreada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-51 | PrimitiveObsession | `entities/eventos_en_vivo.py` EstudianteUnido.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-52 | PrimitiveObsession | `entities/eventos_en_vivo.py` SesionEnVivoIniciada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-53 | PrimitiveObsession | `entities/eventos_en_vivo.py` SiguientePreguntaPresentada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-54 | PrimitiveObsession | `entities/eventos_en_vivo.py` OpcionesEnVivoMostradas.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-55 | PrimitiveObsession | `entities/eventos_en_vivo.py` PreguntaEnVivoCerrada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-56 | PrimitiveObsession | `entities/eventos_en_vivo.py` RespuestaEnVivoRegistrada.desde_payload | 1 / 0 | Descartada | El payload de un evento guardado es JSON por definición |
| ACT-DR-57 | PrimitiveObsession | `entities/participacion_en_vivo.py` ParticipacionEnVivo.responder | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-58 | PrimitiveObsession | `entities/ports/canal_tiempo_real_port.py` CanalTiempoRealPort.publicar | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-59 | PrimitiveObsession | `entities/ports/pregunta_consulta_port.py` PreguntaConsultaPort.corregir | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-60 | PrimitiveObsession | `frameworks/adapters/pregunta_consulta_port_in_process.py` PreguntaConsultaPortInProcess.corregir | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-61 | PrimitiveObsession | `frameworks/websockets/connection_manager.py` ConnectionManager.enviar_a_sesion | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-62 | PrimitiveObsession | `frameworks/websockets/websocket_canal_tiempo_real.py` WebSocketCanalTiempoReal.publicar | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-63 | PrimitiveObsession | `interface_adapters/controllers/evaluaciones_controller.py` EvaluacionesController.registrar_respuesta | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-64 | PrimitiveObsession | `interface_adapters/controllers/participaciones_en_vivo_controller.py` ParticipacionesEnVivoController.responder | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-65 | PrimitiveObsession | `use_cases/registrar_respuesta.py` RegistrarRespuestaUseCase.execute | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
| ACT-DR-66 | PrimitiveObsession | `use_cases/responder_pregunta_en_vivo.py` ResponderPreguntaEnVivoUseCase.execute | 1 / 0 | Descartada | Contenido de respuesta o mensaje del canal: JSON con forma propia |
