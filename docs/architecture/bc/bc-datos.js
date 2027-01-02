// Generado por scripts/diagramas_bc.py a partir de src/. No editar a mano.
window.BCDATA = {
 "bc": {
  "actividad_evaluativa": {
   "adr": "ADR-001 (Clean Architecture por BC) · ADR-002 · ADR-005 · ADR-006",
   "aristas": [
    [
     "actor:verificador",
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "usa"
    ],
    [
     "actor:web",
     "src.actividad_evaluativa.frameworks.api.actividades_router",
     "usa"
    ],
    [
     "actor:web",
     "src.actividad_evaluativa.frameworks.api.constancia_router",
     "usa"
    ],
    [
     "actor:web",
     "src.actividad_evaluativa.frameworks.api.eliminacion_router",
     "usa"
    ],
    [
     "actor:web",
     "src.actividad_evaluativa.frameworks.api.evaluaciones_router",
     "usa"
    ],
    [
     "actor:web",
     "src.actividad_evaluativa.frameworks.api.revision_router",
     "usa"
    ],
    [
     "actor:web",
     "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "src.actividad_evaluativa.entities.pregunta_asignada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "src.actividad_evaluativa.entities.vigencia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "src.actividad_evaluativa.entities.eventos",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "src.actividad_evaluativa.entities.vigencia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "src.actividad_evaluativa.entities.pregunta_asignada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.constancia",
     "src.actividad_evaluativa.entities.revision_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eliminacion",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eliminacion",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eliminacion",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eliminacion",
     "src.actividad_evaluativa.entities.eventos",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eliminacion",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.evaluacion",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.evaluacion",
     "src.actividad_evaluativa.entities.eventos",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.evaluacion",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.evaluacion",
     "src.actividad_evaluativa.entities.pregunta_asignada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos",
     "src.actividad_evaluativa.entities.pregunta_asignada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos_base",
     "src.actividad_evaluativa.entities.pregunta_asignada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "src.actividad_evaluativa.entities.pregunta_asignada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos_registro",
     "src.actividad_evaluativa.entities.eventos",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos_registro",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos_registro",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.eventos_registro",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.participacion_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.participacion_en_vivo",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.participacion_en_vivo",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.actividad_query_port",
     "src.actividad_evaluativa.frameworks.repositories.actividad_query_repository",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "src.actividad_evaluativa.frameworks.websockets.websocket_canal_tiempo_real",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "src.actividad_evaluativa.frameworks.adapters.comision_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.constancia_pdf_port",
     "src.actividad_evaluativa.entities.constancia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.constancia_pdf_port",
     "src.actividad_evaluativa.frameworks.adapters.constancia_pdf_port_fpdf",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "src.actividad_evaluativa.entities.inscripciones_del_estudiante",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "src.actividad_evaluativa.frameworks.adapters.estudiante_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.estudiante_evaluaciones_query_port",
     "src.actividad_evaluativa.frameworks.repositories.estudiante_evaluaciones_query_repository",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port",
     "src.actividad_evaluativa.frameworks.repositories.evaluacion_activa_query_repository",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.evaluacion_estudiante_query_port",
     "src.actividad_evaluativa.frameworks.repositories.evaluacion_estudiante_query_repository",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "src.actividad_evaluativa.frameworks.adapters.materia_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.notificacion_port",
     "src.actividad_evaluativa.frameworks.adapters.notificacion_port_in_process",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.participantes_sesion_query_port",
     "src.actividad_evaluativa.frameworks.repositories.participantes_sesion_query_repository",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "src.actividad_evaluativa.entities.puntaje_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "src.actividad_evaluativa.frameworks.repositories.proyecciones_en_vivo_repository",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.sesiones_en_vivo_query_port",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.ports.sesiones_en_vivo_query_port",
     "src.actividad_evaluativa.frameworks.repositories.sesiones_en_vivo_query_repository",
     "implementa"
    ],
    [
     "src.actividad_evaluativa.entities.vigencia",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.vigencia",
     "src.actividad_evaluativa.entities.eventos",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.vigencia",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.entities.vigencia",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.comision_consulta_port_in_process",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.constancia_pdf_port_fpdf",
     "src.actividad_evaluativa.entities.constancia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.estudiante_consulta_port_in_process",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.estudiante_consulta_port_in_process",
     "src.actividad_evaluativa.entities.inscripciones_del_estudiante",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.materia_consulta_port_in_process",
     "externo:banco_preguntas:codigo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.notificacion_port_in_process",
     "externo:notificaciones:codigo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process",
     "externo:banco_preguntas:codigo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process",
     "src.actividad_evaluativa.entities.puntaje_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.actividades_router",
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.actividades_router",
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_estudiante_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.actividades_router",
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_query_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.actividades_router",
     "src.actividad_evaluativa.interface_adapters.presenters.actividad_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.constancia_router",
     "src.actividad_evaluativa.interface_adapters.controllers.constancia_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.eliminacion_router",
     "src.actividad_evaluativa.interface_adapters.controllers.eliminacion_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.evaluaciones_router",
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.evaluaciones_router",
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.evaluaciones_router",
     "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.revision_router",
     "src.actividad_evaluativa.interface_adapters.controllers.revision_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.revision_router",
     "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "src.actividad_evaluativa.interface_adapters.controllers.conduccion_en_vivo_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "src.actividad_evaluativa.interface_adapters.controllers.participaciones_en_vivo_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_listado_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_query_controller",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store",
     "tabla:events",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.actividad_query_repository",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.actividad_query_repository",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.actividad_query_repository",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.actividad_query_repository",
     "src.actividad_evaluativa.entities.vigencia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.actividad_query_repository",
     "tabla:events",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.estudiante_evaluaciones_query_repository",
     "tabla:events",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.estudiante_evaluaciones_query_repository",
     "tabla:ranking_por_sesion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.evaluacion_activa_query_repository",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.evaluacion_activa_query_repository",
     "tabla:events",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.evaluacion_estudiante_query_repository",
     "tabla:events",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.participantes_sesion_query_repository",
     "tabla:events",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.proyecciones_en_vivo_repository",
     "tabla:distribucion_por_pregunta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.proyecciones_en_vivo_repository",
     "tabla:ranking_por_sesion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.sesiones_en_vivo_query_repository",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.sesiones_en_vivo_query_repository",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.repositories.sesiones_en_vivo_query_repository",
     "tabla:events",
     "usa"
    ],
    [
     "src.actividad_evaluativa.frameworks.websockets.websocket_canal_tiempo_real",
     "src.actividad_evaluativa.frameworks.websockets.connection_manager",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers._contenido_de_evaluacion",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers._contenido_de_evaluacion",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.actividad_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_controller",
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_controller",
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_controller",
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_controller",
     "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_estudiante_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.actividad_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_estudiante_controller",
     "src.actividad_evaluativa.use_cases.listar_actividades_visibles",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_query_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.actividad_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_query_controller",
     "src.actividad_evaluativa.use_cases.listar_actividades",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.actividades_query_controller",
     "src.actividad_evaluativa.use_cases.obtener_actividad",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.canal_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.autorizar_conexion_canal",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.conduccion_en_vivo_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.conduccion_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.conduccion_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.conduccion_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.conduccion_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.constancia_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.constancia_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.constancia_controller",
     "src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.eliminacion_controller",
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.eliminacion_controller",
     "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_controller",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_controller",
     "src.actividad_evaluativa.interface_adapters.controllers._contenido_de_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_controller",
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_controller",
     "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller",
     "src.actividad_evaluativa.interface_adapters.controllers._contenido_de_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller",
     "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller",
     "src.actividad_evaluativa.use_cases.reanudar_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller",
     "src.actividad_evaluativa.use_cases.suspender_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.participaciones_en_vivo_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.participaciones_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.revision_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.revision_controller",
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.revision_controller",
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_controller",
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_listado_controller",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_listado_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_listado_controller",
     "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_query_controller",
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_query_controller",
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_query_controller",
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_query_controller",
     "src.actividad_evaluativa.use_cases.obtener_ranking",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.actividad_presenter",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.actividad_presenter",
     "src.actividad_evaluativa.entities.ports.actividad_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.actividad_presenter",
     "src.actividad_evaluativa.use_cases.listar_actividades_visibles",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.constancia_presenter",
     "src.actividad_evaluativa.entities.constancia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "src.actividad_evaluativa.entities.revision_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "src.actividad_evaluativa.entities.participacion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "src.actividad_evaluativa.entities.ports.participantes_sesion_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "src.actividad_evaluativa.entities.ports.sesiones_en_vivo_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases._comision_abierta",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases._comision_abierta",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases._materia_activa",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases._materia_activa",
     "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases._resolucion_nombres",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.autorizar_conexion_canal",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.autorizar_conexion_canal",
     "src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.use_cases.pregunta_presentada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.entities.eventos",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.entities.ports.notificacion_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.use_cases._resolucion_nombres",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.entities.eventos",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.entities.ports.notificacion_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.use_cases._materia_activa",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases._comision_abierta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases._materia_activa",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.entities.eliminacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.entities.ports.actividad_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.entities.ports.notificacion_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.eliminacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases._resolucion_nombres",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.participantes_sesion_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases.pregunta_presentada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_actividades",
     "src.actividad_evaluativa.entities.ports.actividad_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_actividades",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_actividades",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_actividades_visibles",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_actividades_visibles",
     "src.actividad_evaluativa.entities.ports.actividad_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_actividades_visibles",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_actividades_visibles",
     "src.actividad_evaluativa.entities.ports.evaluacion_estudiante_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.entities.ports.participantes_sesion_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_participantes",
     "src.actividad_evaluativa.use_cases._resolucion_nombres",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "src.actividad_evaluativa.entities.ports.sesiones_en_vivo_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_actividad",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_actividad",
     "src.actividad_evaluativa.entities.ports.actividad_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_actividad",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_actividad",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion",
     "src.actividad_evaluativa.entities.constancia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion",
     "src.actividad_evaluativa.entities.nombre_de_archivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion",
     "src.actividad_evaluativa.entities.ports.constancia_pdf_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion",
     "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion",
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "src.actividad_evaluativa.entities.constancia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "src.actividad_evaluativa.entities.ports.actividad_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "src.actividad_evaluativa.entities.revision_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.participacion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.ports.participantes_sesion_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "src.actividad_evaluativa.use_cases._resolucion_nombres",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_ranking",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_ranking",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_ranking",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_ranking",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_ranking",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_ranking",
     "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_ranking",
     "src.actividad_evaluativa.use_cases._resolucion_nombres",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.entities.revision_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "src.actividad_evaluativa.entities.pregunta_asignada",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "src.actividad_evaluativa.entities.revision_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.pregunta_presentada",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.reanudar_evaluacion",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.reanudar_evaluacion",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.reanudar_evaluacion",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.reanudar_evaluacion",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.reanudar_evaluacion",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.reanudar_evaluacion",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.eventos_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.participacion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.actividad_evaluativa.entities.puntaje_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "src.actividad_evaluativa.entities.eventos_base",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.suspender_evaluacion",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.suspender_evaluacion",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.suspender_evaluacion",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.suspender_evaluacion",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.suspender_evaluacion",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.participacion_en_vivo",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.participantes_sesion_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.actividad_evaluativa.use_cases._resolucion_nombres",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "src.actividad_evaluativa.use_cases._comision_abierta",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.entities.errors",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.entities.evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.entities.eventos_registro",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.entities.ports.event_store_port",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.entities.vigencia",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.actividad_evaluativa.use_cases.suspender_evaluacion",
     "usa"
    ],
    [
     "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.shared.entities.ports.reloj",
     "src.shared.frameworks.reloj",
     "implementa"
    ]
   ],
   "cadenas": [
    {
     "pasos": [
      {
       "capa": "fw",
       "t": "Router"
      },
      {
       "capa": "ia",
       "t": "Controller"
      },
      {
       "capa": "uc",
       "t": "Comando"
      },
      {
       "capa": "ent",
       "t": "Agregado emite evento"
      },
      {
       "capa": "ent",
       "t": "EventStorePort"
      },
      {
       "capa": "fw",
       "t": "SQLAlchemyEventStore"
      },
      {
       "capa": "ext",
       "t": "events"
      }
     ],
     "rotulo": "Escritura (Event Sourcing)"
    },
    {
     "pasos": [
      {
       "capa": "fw",
       "t": "Router"
      },
      {
       "capa": "ia",
       "t": "Controller"
      },
      {
       "capa": "uc",
       "t": "Consulta"
      },
      {
       "capa": "ent",
       "t": "Puerto de consulta"
      },
      {
       "capa": "fw",
       "t": "Repositorio"
      },
      {
       "capa": "ext",
       "t": "events y read models"
      }
     ],
     "rotulo": "Lectura (CQRS)"
    },
    {
     "pasos": [
      {
       "capa": "uc",
       "t": "Comando"
      },
      {
       "capa": "ent",
       "t": "CanalTiempoRealPort"
      },
      {
       "capa": "fw",
       "t": "WebSocket"
      },
      {
       "capa": "ext",
       "t": "Navegadores"
      }
     ],
     "rotulo": "Aviso en vivo"
    }
   ],
   "desviaciones": [],
   "grupos": {
    "dominio": [
     "Eventos",
     "Agregados",
     "Errores",
     "Reglas y valores"
    ],
    "puertos": [
     "Event store",
     "Read models y tiempo real",
     "Consultas (CQRS)",
     "Hacia otros BC",
     "De shared/"
    ],
    "uc": [
     "Consultas",
     "Autorización",
     "Soporte compartido",
     "Comandos"
    ]
   },
   "identificada": "Clean Architecture con Event Sourcing y CQRS",
   "nodos": [
    {
     "col": "actores",
     "d": "La aplicación web que consume la API del BC.",
     "grupo": "Usuarios",
     "id": "actor:web",
     "items": [],
     "s": "HTTP con JWT",
     "t": "Frontend React"
    },
    {
     "col": "dominio",
     "d": "Aggregate `ActividadEvaluativaEnVivo` (`BC-actividad-evaluativa-modelo.md` §14).",
     "file": "src/actividad_evaluativa/entities/actividad_evaluativa_en_vivo.py",
     "grupo": "Agregados",
     "id": "src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo",
     "items": [
      "EstadoSesionEnVivo",
      "ActividadEvaluativaEnVivo"
     ],
     "t": "ActividadEvaluativaEnVivo"
    },
    {
     "col": "dominio",
     "d": "Aggregate `ActividadEvaluativaPeriodoAbierto` (`BC-actividad-evaluativa-modelo.md` §5).",
     "file": "src/actividad_evaluativa/entities/actividad_evaluativa_periodo_abierto.py",
     "grupo": "Agregados",
     "id": "src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto",
     "items": [
      "ActividadEvaluativaPeriodoAbierto"
     ],
     "t": "ActividadEvaluativaPeriodoAbierto"
    },
    {
     "col": "dominio",
     "d": "Conducción de la pregunta actual de una sesión en vivo (`US-12.3.2`, `ADR-002`).",
     "file": "src/actividad_evaluativa/entities/conduccion_de_pregunta.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.conduccion_de_pregunta",
     "items": [
      "ConduccionDePregunta"
     ],
     "t": "ConduccionDePregunta"
    },
    {
     "col": "dominio",
     "d": "Aggregate `Evaluacion` (`BC-actividad-evaluativa-modelo.md` §3, §5).",
     "file": "src/actividad_evaluativa/entities/evaluacion.py",
     "grupo": "Agregados",
     "id": "src.actividad_evaluativa.entities.evaluacion",
     "items": [
      "EstadoEvaluacion",
      "Respuesta",
      "Evaluacion"
     ],
     "t": "Evaluacion"
    },
    {
     "col": "dominio",
     "d": "Las inscripciones de un Estudiante, vistas desde Actividad Evaluativa (`US-13.1.2`).",
     "file": "src/actividad_evaluativa/entities/inscripciones_del_estudiante.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.inscripciones_del_estudiante",
     "items": [
      "InscripcionEnComision",
      "InscripcionesDelEstudiante"
     ],
     "t": "InscripcionesDelEstudiante"
    },
    {
     "col": "dominio",
     "d": "Aggregate `ParticipacionEnVivo` (`BC-actividad-evaluativa-modelo.md` §14).",
     "file": "src/actividad_evaluativa/entities/participacion_en_vivo.py",
     "grupo": "Agregados",
     "id": "src.actividad_evaluativa.entities.participacion_en_vivo",
     "items": [
      "RespuestaEnVivo",
      "ParticipacionEnVivo"
     ],
     "t": "ParticipacionEnVivo"
    },
    {
     "col": "dominio",
     "d": "Value Object `PreguntaAsignada`, compartido por los agregados y sus eventos.",
     "file": "src/actividad_evaluativa/entities/pregunta_asignada.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.pregunta_asignada",
     "items": [
      "PreguntaAsignada"
     ],
     "t": "PreguntaAsignada"
    },
    {
     "col": "dominio",
     "d": "Value Objects de resultado de la query `ObtenerRevisionEvaluacion` (US-3.2.3, RF-13).",
     "file": "src/actividad_evaluativa/entities/revision_evaluacion.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.revision_evaluacion",
     "items": [
      "DetallePreguntaRevision",
      "RevisionEvaluacion"
     ],
     "t": "RevisionEvaluacion"
    },
    {
     "col": "dominio",
     "d": "Constancia de una evaluación finalizada, lista para imprimir (`US-MF-03`, `RF-13`).",
     "file": "src/actividad_evaluativa/entities/constancia.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.constancia",
     "items": [
      "PreguntaDeConstancia",
      "ConstanciaEvaluacion",
      "ConstanciaGenerada",
      "EncabezadoDeConstancia"
     ],
     "t": "constancia"
    },
    {
     "col": "dominio",
     "d": "Qué actividades se pueden eliminar: solo las que nadie inició (`US-MF-02`).",
     "file": "src/actividad_evaluativa/entities/eliminacion.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.eliminacion",
     "items": [],
     "t": "eliminacion"
    },
    {
     "col": "dominio",
     "d": "Errores de infraestructura y de dominio del BC Actividad Evaluativa.",
     "file": "src/actividad_evaluativa/entities/errors.py",
     "grupo": "Errores",
     "id": "src.actividad_evaluativa.entities.errors",
     "items": [
      "ConcurrenciaOptimistaError",
      "MateriaNoExiste",
      "MateriaNoAutorizada",
      "RespuestaConFormaInvalida",
      "ActividadSinPreguntasSuficientes",
      "PreguntasInsuficientes",
      "PeriodoInvalido",
      "CantidadIntentosInvalida",
      "ActividadNoExiste",
      "NoSePuedeAcortarConEvaluacionesActivas",
      "ActividadYaCerrada",
      "EstudianteNoExiste",
      "FueraDePeriodo",
      "EvaluacionNoExiste",
      "PreguntaNoAsignada",
      "IntentosAgotados",
      "EvaluacionSuspendida",
      "EvaluacionYaFinalizada",
      "EvaluacionYaSuspendida",
      "EvaluacionNoSuspendida",
      "EvaluacionNoFinalizada",
      "ComisionNoExiste",
      "ComisionCerrada",
      "ComisionesRequeridas",
      "EstudianteFueraDeLaActividad",
      "TiempoLimiteInvalido",
      "SesionNoExiste",
      "SesionYaFinalizada",
      "SesionYaIniciada",
      "SesionNoEnCurso",
      "OpcionesYaMostradas",
      "ParticipacionNoExiste",
      "PreguntaNoActual",
      "OpcionesNoMostradasTodavia",
      "PreguntaYaCerrada",
      "TiempoAgotado",
      "RespuestaYaRegistrada",
      "PreguntaActualNoCerrada",
      "NoQuedanPreguntas",
      "RankingNoDisponible",
      "ComisionRequerida",
      "ComisionNoAutorizada",
      "EvaluacionNoAutorizada",
      "SesionYaCancelada",
      "SinParticipantes",
      "ActividadConEvaluaciones",
      "MateriaDeshabilitada"
     ],
     "t": "errors"
    },
    {
     "col": "dominio",
     "d": "Eventos de dominio emitidos por el BC Actividad Evaluativa.",
     "file": "src/actividad_evaluativa/entities/eventos.py",
     "grupo": "Eventos",
     "id": "src.actividad_evaluativa.entities.eventos",
     "items": [
      "ActividadEvaluativaCreada",
      "ComisionesAsignadas",
      "PeriodoDisponibilidadModificado",
      "TituloActividadModificado",
      "ActividadEvaluativaCerrada",
      "EvaluacionIniciada",
      "RespuestaRegistrada",
      "EvaluacionSuspendida",
      "EvaluacionReanudada",
      "EvaluacionFinalizada",
      "ActividadEvaluativaEliminada"
     ],
     "t": "eventos"
    },
    {
     "col": "dominio",
     "d": "Lo que todo evento de dominio de este contexto sabe hacer (`ADR-002`).",
     "file": "src/actividad_evaluativa/entities/eventos_base.py",
     "grupo": "Eventos",
     "id": "src.actividad_evaluativa.entities.eventos_base",
     "items": [
      "EventoDeDominio",
      "HechoSinDatos"
     ],
     "t": "eventos_base"
    },
    {
     "col": "dominio",
     "d": "Eventos de dominio del modo en vivo del BC Actividad Evaluativa (`US-6.1.2` en adelante).",
     "file": "src/actividad_evaluativa/entities/eventos_en_vivo.py",
     "grupo": "Eventos",
     "id": "src.actividad_evaluativa.entities.eventos_en_vivo",
     "items": [
      "SesionEnVivoCreada",
      "EstudianteUnido",
      "SesionEnVivoIniciada",
      "SiguientePreguntaPresentada",
      "OpcionesEnVivoMostradas",
      "PreguntaEnVivoCerrada",
      "SesionEnVivoFinalizada",
      "SesionEnVivoCancelada",
      "RespuestaEnVivoRegistrada",
      "SesionEnVivoEliminada"
     ],
     "t": "eventos_en_vivo"
    },
    {
     "col": "dominio",
     "d": "Único punto de traducción entre los eventos de dominio y el event store (`ADR-002`).",
     "file": "src/actividad_evaluativa/entities/eventos_registro.py",
     "grupo": "Eventos",
     "id": "src.actividad_evaluativa.entities.eventos_registro",
     "items": [
      "VersionDeEventoDesconocida"
     ],
     "t": "eventos_registro"
    },
    {
     "col": "dominio",
     "d": "Nombre del archivo PDF de la constancia (`US-MF-03`).",
     "file": "src/actividad_evaluativa/entities/nombre_de_archivo.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.nombre_de_archivo",
     "items": [],
     "t": "nombre_de_archivo"
    },
    {
     "col": "dominio",
     "d": "Puntaje de una respuesta en sesión en vivo (RF-10, spike 2026-09-17).",
     "file": "src/actividad_evaluativa/entities/puntaje_en_vivo.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.puntaje_en_vivo",
     "items": [
      "NivelPregunta",
      "NivelesDePregunta"
     ],
     "t": "puntaje_en_vivo"
    },
    {
     "col": "dominio",
     "d": "Si una actividad sigue existiendo: una eliminada no se puede reconstruir (`US-MF-02`).",
     "file": "src/actividad_evaluativa/entities/vigencia.py",
     "grupo": "Reglas y valores",
     "id": "src.actividad_evaluativa.entities.vigencia",
     "items": [],
     "t": "vigencia"
    },
    {
     "col": "entrada",
     "d": "Tarea en segundo plano del ciclo de vida de la aplicación.",
     "file": "src/app.py",
     "grupo": "Tarea periódica",
     "id": "actor:verificador",
     "items": [],
     "t": "Verificador de vencimientos"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de operaciones sobre actividades de período abierto.",
     "file": "src/actividad_evaluativa/frameworks/api/actividades_router.py",
     "grupo": "Routers",
     "id": "src.actividad_evaluativa.frameworks.api.actividades_router",
     "items": [
      "GET /actividades",
      "GET /actividades/mis-actividades",
      "GET /actividades/{actividad_id}",
      "POST /actividades",
      "PATCH /actividades/{actividad_id}/periodo",
      "PATCH /actividades/{actividad_id}/titulo",
      "POST /actividades/{actividad_id}/cerrar"
     ],
     "t": "actividades_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de la constancia en PDF de una evaluación finalizada (`US-MF-03`, RF-13).",
     "file": "src/actividad_evaluativa/frameworks/api/constancia_router.py",
     "grupo": "Routers",
     "id": "src.actividad_evaluativa.frameworks.api.constancia_router",
     "items": [
      "GET /evaluaciones/{evaluacion_id}/constancia"
     ],
     "t": "constancia_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de la eliminación de actividades que nadie inició (`US-MF-02`).",
     "file": "src/actividad_evaluativa/frameworks/api/eliminacion_router.py",
     "grupo": "Routers",
     "id": "src.actividad_evaluativa.frameworks.api.eliminacion_router",
     "items": [
      "POST /actividades/{actividad_id}/eliminar",
      "POST /sesiones-en-vivo/{sesion_id}/eliminar"
     ],
     "t": "eliminacion_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de operaciones sobre evaluaciones de un Estudiante.",
     "file": "src/actividad_evaluativa/frameworks/api/evaluaciones_router.py",
     "grupo": "Routers",
     "id": "src.actividad_evaluativa.frameworks.api.evaluaciones_router",
     "items": [
      "POST /evaluaciones",
      "POST /evaluaciones/{evaluacion_id}/respuestas",
      "POST /evaluaciones/{evaluacion_id}/suspender",
      "POST /evaluaciones/{evaluacion_id}/reanudar",
      "POST /evaluaciones/{evaluacion_id}/finalizar"
     ],
     "t": "evaluaciones_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de la revisión completa de una evaluación finalizada.",
     "file": "src/actividad_evaluativa/frameworks/api/revision_router.py",
     "grupo": "Routers",
     "id": "src.actividad_evaluativa.frameworks.api.revision_router",
     "items": [
      "GET /evaluaciones/{evaluacion_id}/revision"
     ],
     "t": "revision_router"
    },
    {
     "col": "entrada",
     "d": "Router de infraestructura de tiempo real de sesiones en vivo (`US-6.1.1`).",
     "file": "src/actividad_evaluativa/frameworks/api/sesiones_en_vivo_router.py",
     "grupo": "Routers",
     "id": "src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router",
     "items": [
      "POST /sesiones-en-vivo",
      "POST /sesiones-en-vivo/{sesion_id}/iniciar",
      "POST /sesiones-en-vivo/{sesion_id}/cancelar",
      "POST /sesiones-en-vivo/{sesion_id}/mostrar-opciones",
      "POST /sesiones-en-vivo/{sesion_id}/cerrar-pregunta",
      "POST /sesiones-en-vivo/{sesion_id}/avanzar",
      "POST /sesiones-en-vivo/{sesion_id}/finalizar",
      "POST /sesiones-en-vivo/{sesion_id}/unirse",
      "POST /sesiones-en-vivo/{sesion_id}/responder",
      "WEBSOCKET /sesiones-en-vivo/{sesion_id}/canal",
      "GET /sesiones-en-vivo",
      "GET /sesiones-en-vivo/{sesion_id}",
      "GET /sesiones-en-vivo/{sesion_id}/participantes",
      "GET /sesiones-en-vivo/{sesion_id}/ranking"
     ],
     "t": "sesiones_en_vivo_router"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:banco_preguntas:codigo",
     "items": [
      "MateriasDeBanco",
      "PreguntasDeBanco",
      "RespuestaNoCorregible"
     ],
     "s": "código interno",
     "t": "BC Banco de Preguntas"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:identidad:codigo",
     "items": [
      "ComisionesDeIdentidad",
      "CuentasDeIdentidad"
     ],
     "s": "código interno",
     "t": "BC Identidad"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:notificaciones:codigo",
     "items": [
      "AvisosDeNotificaciones"
     ],
     "s": "código interno",
     "t": "BC Notificaciones"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/actividad_evaluativa/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:distribucion_por_pregunta",
     "items": [],
     "s": "DistribucionPorPreguntaModel",
     "t": "distribucion_por_pregunta"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/actividad_evaluativa/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:events",
     "items": [],
     "s": "EventoModel",
     "t": "events"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/actividad_evaluativa/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:ranking_por_sesion",
     "items": [],
     "s": "RankingPorSesionModel",
     "t": "ranking_por_sesion"
    },
    {
     "col": "ia",
     "d": "Controller de la API para operaciones sobre actividades de período abierto.",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/actividades_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.actividades_controller",
     "items": [
      "ActividadesController"
     ],
     "t": "ActividadesController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para el listado de actividades visibles del Estudiante (`US-3.4.5`).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/actividades_estudiante_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.actividades_estudiante_controller",
     "items": [
      "ActividadesEstudianteController"
     ],
     "t": "ActividadesEstudianteController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para consultas de solo lectura sobre actividades (`US-3.4.2`).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/actividades_query_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.actividades_query_controller",
     "items": [
      "ActividadesQueryController"
     ],
     "t": "ActividadesQueryController"
    },
    {
     "col": "ia",
     "d": "Controller de la autorización del canal de tiempo real de una sesión en vivo (`US-12.1.1`).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/canal_en_vivo_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.canal_en_vivo_controller",
     "items": [
      "CanalEnVivoController"
     ],
     "t": "CanalEnVivoController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para los comandos con que el Docente conduce una sesión en vivo.",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/conduccion_en_vivo_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.conduccion_en_vivo_controller",
     "items": [
      "ConduccionEnVivoController"
     ],
     "t": "ConduccionEnVivoController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para la constancia en PDF de una evaluación finalizada (`US-MF-03`).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/constancia_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.constancia_controller",
     "items": [
      "ConstanciaController"
     ],
     "t": "ConstanciaController"
    },
    {
     "col": "ia",
     "d": "Presentador de la constancia en PDF (`US-MF-03`, `ADR-031`).",
     "file": "src/actividad_evaluativa/interface_adapters/presenters/constancia_presenter.py",
     "grupo": "Presenters",
     "id": "src.actividad_evaluativa.interface_adapters.presenters.constancia_presenter",
     "items": [
      "ConstanciaSalida"
     ],
     "t": "ConstanciaSalida"
    },
    {
     "col": "ia",
     "d": "Controller de la API para eliminar actividades que nadie inició (`US-MF-02`).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/eliminacion_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.eliminacion_controller",
     "items": [
      "EliminacionController"
     ],
     "t": "EliminacionController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para iniciar una evaluación y registrar respuestas.",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/evaluaciones_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_controller",
     "items": [
      "EvaluacionesController"
     ],
     "t": "EvaluacionesController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para suspender, reanudar y finalizar una evaluación (INV-AE-12).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/evaluaciones_estado_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller",
     "items": [
      "EvaluacionesEstadoController"
     ],
     "t": "EvaluacionesEstadoController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para las respuestas de un Estudiante en una sesión en vivo (`US-6.2.4`).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/participaciones_en_vivo_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.participaciones_en_vivo_controller",
     "items": [
      "ParticipacionesEnVivoController"
     ],
     "t": "ParticipacionesEnVivoController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para la revisión de una evaluación finalizada.",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/revision_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.revision_controller",
     "items": [
      "RevisionController"
     ],
     "t": "RevisionController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para operaciones sobre sesiones en vivo (`US-6.1.2` en adelante).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/sesiones_en_vivo_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_controller",
     "items": [
      "SesionesEnVivoController"
     ],
     "t": "SesionesEnVivoController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para listar las sesiones en vivo de una Comisión (US-6.3.2).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/sesiones_en_vivo_listado_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_listado_controller",
     "items": [
      "SesionesEnVivoListadoController"
     ],
     "t": "SesionesEnVivoListadoController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para las consultas de una sesión en vivo (command/query separado).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/sesiones_en_vivo_query_controller.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_query_controller",
     "items": [
      "SesionesEnVivoQueryController"
     ],
     "t": "SesionesEnVivoQueryController"
    },
    {
     "col": "ia",
     "d": "Enriquecimiento de una evaluación con el contenido de sus preguntas (`US-3.4.6`, `US-12.2.4`).",
     "file": "src/actividad_evaluativa/interface_adapters/controllers/_contenido_de_evaluacion.py",
     "grupo": "Controllers",
     "id": "src.actividad_evaluativa.interface_adapters.controllers._contenido_de_evaluacion",
     "items": [],
     "t": "_contenido_de_evaluacion"
    },
    {
     "col": "ia",
     "d": "Presenters de actividades de período abierto (`ADR-031`): entidades y resúmenes -> API.",
     "file": "src/actividad_evaluativa/interface_adapters/presenters/actividad_presenter.py",
     "grupo": "Presenters",
     "id": "src.actividad_evaluativa.interface_adapters.presenters.actividad_presenter",
     "items": [
      "ActividadSalida",
      "ActividadResumenSalida",
      "ActividadVisibleSalida"
     ],
     "t": "actividad_presenter"
    },
    {
     "col": "ia",
     "d": "Presenters de evaluaciones y revisión (`ADR-031`): entidades -> salidas de la API.",
     "file": "src/actividad_evaluativa/interface_adapters/presenters/evaluacion_presenter.py",
     "grupo": "Presenters",
     "id": "src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter",
     "items": [
      "PreguntaAsignadaSalida",
      "RespuestaConfirmadaSalida",
      "EvaluacionSalida",
      "RespuestaSalida",
      "DetallePreguntaRevisionSalida",
      "RevisionEvaluacionSalida"
     ],
     "t": "evaluacion_presenter"
    },
    {
     "col": "ia",
     "d": "Presenters del modo en vivo (`ADR-031`): entidades y resultados -> salidas de la API.",
     "file": "src/actividad_evaluativa/interface_adapters/presenters/sesion_en_vivo_presenter.py",
     "grupo": "Presenters",
     "id": "src.actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter",
     "items": [
      "SesionEnVivoSalida",
      "ParticipacionEnVivoSalida",
      "RespuestaEnVivoSalida",
      "RespuestaCorrectaSalida",
      "PreguntaActualSalida",
      "OpcionDistribuidaSalida",
      "RankingItemSalida",
      "ResultadoPreguntaSalida",
      "EstadoSesionEnVivoSalida",
      "ParticipanteSalida",
      "SesionEnVivoResumenSalida"
     ],
     "t": "sesion_en_vivo_presenter"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta (CQRS) para el listado de `ActividadEvaluativaPeriodoAbierto` (`US-3.4.2`).",
     "file": "src/actividad_evaluativa/entities/ports/actividad_query_port.py",
     "grupo": "Consultas (CQRS)",
     "id": "src.actividad_evaluativa.entities.ports.actividad_query_port",
     "items": [
      "ActividadResumen",
      "ActividadQueryPort"
     ],
     "t": "ActividadQueryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de broadcast en tiempo real por sesión (`US-6.1.1`).",
     "file": "src/actividad_evaluativa/entities/ports/canal_tiempo_real_port.py",
     "grupo": "Read models y tiempo real",
     "id": "src.actividad_evaluativa.entities.ports.canal_tiempo_real_port",
     "items": [
      "CanalTiempoRealPort"
     ],
     "t": "CanalTiempoRealPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de `Comision`, dueña de BC Identidad (`US-6.1.1`).",
     "file": "src/actividad_evaluativa/entities/ports/comision_consulta_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.actividad_evaluativa.entities.ports.comision_consulta_port",
     "items": [
      "ComisionConsultaPort"
     ],
     "t": "ComisionConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto que dibuja la constancia de una evaluación como PDF (`US-MF-03`, `ADR-037`).",
     "file": "src/actividad_evaluativa/entities/ports/constancia_pdf_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.actividad_evaluativa.entities.ports.constancia_pdf_port",
     "items": [
      "ConstanciaPdfPort"
     ],
     "t": "ConstanciaPdfPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de `Usuario` con rol Estudiante, dueño de BC Identidad.",
     "file": "src/actividad_evaluativa/entities/ports/estudiante_consulta_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.actividad_evaluativa.entities.ports.estudiante_consulta_port",
     "items": [
      "DatosEstudiante",
      "EstudianteConsultaPort"
     ],
     "t": "EstudianteConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta (CQRS): ¿el estudiante inició alguna vez una evaluación? (`US-9.4.3`).",
     "file": "src/actividad_evaluativa/entities/ports/estudiante_evaluaciones_query_port.py",
     "grupo": "Consultas (CQRS)",
     "id": "src.actividad_evaluativa.entities.ports.estudiante_evaluaciones_query_port",
     "items": [
      "EstudianteEvaluacionesQueryPort"
     ],
     "t": "EstudianteEvaluacionesQueryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta (CQRS) para `Evaluacion` no finalizadas — `VerificadorDeVencimientos`.",
     "file": "src/actividad_evaluativa/entities/ports/evaluacion_activa_query_port.py",
     "grupo": "Consultas (CQRS)",
     "id": "src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port",
     "items": [
      "EvaluacionActivaResumen",
      "EvaluacionActivaQueryPort"
     ],
     "t": "EvaluacionActivaQueryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta (CQRS) para saber qué evaluaciones de un Estudiante están Finalizadas.",
     "file": "src/actividad_evaluativa/entities/ports/evaluacion_estudiante_query_port.py",
     "grupo": "Consultas (CQRS)",
     "id": "src.actividad_evaluativa.entities.ports.evaluacion_estudiante_query_port",
     "items": [
      "EvaluacionEstudianteQueryPort"
     ],
     "t": "EvaluacionEstudianteQueryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto del event store append-only (`ADR-002`, `BC-actividad-evaluativa-modelo.md` §6).",
     "file": "src/actividad_evaluativa/entities/ports/event_store_port.py",
     "grupo": "Event store",
     "id": "src.actividad_evaluativa.entities.ports.event_store_port",
     "items": [
      "EventoParaAlmacenar",
      "EventoAlmacenado",
      "EventStorePort"
     ],
     "t": "EventStorePort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de `Materia`, dueña de BC Banco de Preguntas.",
     "file": "src/actividad_evaluativa/entities/ports/materia_consulta_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.actividad_evaluativa.entities.ports.materia_consulta_port",
     "items": [
      "MateriaDTO",
      "MateriaConsultaPort"
     ],
     "t": "MateriaConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de disparo de notificaciones, dueño de BC Actividad Evaluativa (`US-5.1.1`).",
     "file": "src/actividad_evaluativa/entities/ports/notificacion_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.actividad_evaluativa.entities.ports.notificacion_port",
     "items": [
      "NotificacionPort"
     ],
     "t": "NotificacionPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta (CQRS) del read model `participantes_por_sesion` (`US-6.1.3`).",
     "file": "src/actividad_evaluativa/entities/ports/participantes_sesion_query_port.py",
     "grupo": "Consultas (CQRS)",
     "id": "src.actividad_evaluativa.entities.ports.participantes_sesion_query_port",
     "items": [
      "ParticipanteResumen",
      "ParticipantesSesionQueryPort"
     ],
     "t": "ParticipantesSesionQueryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de preguntas activas, dueño de BC Banco de Preguntas.",
     "file": "src/actividad_evaluativa/entities/ports/pregunta_consulta_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.actividad_evaluativa.entities.ports.pregunta_consulta_port",
     "items": [
      "ContenidoPregunta",
      "Correccion",
      "DetalleCorreccionPregunta",
      "PreguntaConsultaPort"
     ],
     "t": "PreguntaConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puertos de los read models `ranking_por_sesion` y `distribucion_por_pregunta` (`US-6.2.3`).",
     "file": "src/actividad_evaluativa/entities/ports/proyecciones_en_vivo_port.py",
     "grupo": "Read models y tiempo real",
     "id": "src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port",
     "items": [
      "ParticipanteEnRanking",
      "OpcionDistribuida",
      "ProyeccionesEnVivoPort",
      "ProyeccionesEnVivoQueryPort"
     ],
     "t": "ProyeccionesEnVivoPort"
    },
    {
     "col": "puertos",
     "d": "Puerto del reloj: la hora de un hecho se toma una sola vez y se pasa al dominio (`ADR-002`).",
     "file": "src/shared/entities/ports/reloj.py",
     "grupo": "De shared/",
     "id": "src.shared.entities.ports.reloj",
     "items": [
      "Reloj"
     ],
     "t": "Reloj"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta (CQRS) para listar sesiones en vivo de una Comisión (`US-6.3.2`).",
     "file": "src/actividad_evaluativa/entities/ports/sesiones_en_vivo_query_port.py",
     "grupo": "Consultas (CQRS)",
     "id": "src.actividad_evaluativa.entities.ports.sesiones_en_vivo_query_port",
     "items": [
      "SesionEnVivoResumen",
      "SesionesEnVivoQueryPort"
     ],
     "t": "SesionesEnVivoQueryPort"
    },
    {
     "col": "salida",
     "d": "Adaptador de `ComisionConsultaPort` — llamada in-process a BC Identidad (`US-6.1.1`).",
     "file": "src/actividad_evaluativa/frameworks/adapters/comision_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.actividad_evaluativa.frameworks.adapters.comision_consulta_port_in_process",
     "items": [
      "ComisionConsultaPortInProcess"
     ],
     "t": "ComisionConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "`ConnectionManager` — registro en memoria de conexiones WebSocket por sesión (`US-6.1.1`).",
     "file": "src/actividad_evaluativa/frameworks/websockets/connection_manager.py",
     "grupo": "WebSocket",
     "id": "src.actividad_evaluativa.frameworks.websockets.connection_manager",
     "items": [
      "ConnectionManager"
     ],
     "t": "ConnectionManager"
    },
    {
     "col": "salida",
     "d": "Adaptador de `ConstanciaPdfPort` con `fpdf2` (`US-MF-03`, `ADR-037`).",
     "file": "src/actividad_evaluativa/frameworks/adapters/constancia_pdf_port_fpdf.py",
     "grupo": "Infraestructura",
     "id": "src.actividad_evaluativa.frameworks.adapters.constancia_pdf_port_fpdf",
     "items": [
      "ConstanciaPdfPortFpdf"
     ],
     "t": "ConstanciaPdfPortFpdf"
    },
    {
     "col": "salida",
     "d": "Adaptador de `EstudianteConsultaPort` — llamada in-process a BC Identidad.",
     "file": "src/actividad_evaluativa/frameworks/adapters/estudiante_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.actividad_evaluativa.frameworks.adapters.estudiante_consulta_port_in_process",
     "items": [
      "EstudianteConsultaPortInProcess"
     ],
     "t": "EstudianteConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `MateriaConsultaPort` — llamada in-process a BC Banco de Preguntas.",
     "file": "src/actividad_evaluativa/frameworks/adapters/materia_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.actividad_evaluativa.frameworks.adapters.materia_consulta_port_in_process",
     "items": [
      "MateriaConsultaPortInProcess"
     ],
     "t": "MateriaConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `NotificacionPort` — llamada in-process a BC Notificaciones (`US-5.1.2`).",
     "file": "src/actividad_evaluativa/frameworks/adapters/notificacion_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.actividad_evaluativa.frameworks.adapters.notificacion_port_in_process",
     "items": [
      "NotificacionPortInProcess"
     ],
     "t": "NotificacionPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `PreguntaConsultaPort` — llamada in-process a BC Banco de Preguntas.",
     "file": "src/actividad_evaluativa/frameworks/adapters/pregunta_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process",
     "items": [
      "PreguntaConsultaPortInProcess"
     ],
     "t": "PreguntaConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Implementación del puerto `Reloj` sobre el reloj del sistema.",
     "file": "src/shared/frameworks/reloj.py",
     "grupo": "De shared/",
     "id": "src.shared.frameworks.reloj",
     "items": [
      "RelojDelSistema"
     ],
     "t": "RelojDelSistema"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `ActividadQueryPort` (`US-3.4.2`).",
     "file": "src/actividad_evaluativa/frameworks/repositories/actividad_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.actividad_evaluativa.frameworks.repositories.actividad_query_repository",
     "items": [
      "SQLAlchemyActividadQueryRepository"
     ],
     "t": "SQLAlchemyActividadQueryRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `EstudianteEvaluacionesQueryPort` (`US-9.4.3`).",
     "file": "src/actividad_evaluativa/frameworks/repositories/estudiante_evaluaciones_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.actividad_evaluativa.frameworks.repositories.estudiante_evaluaciones_query_repository",
     "items": [
      "SQLAlchemyEstudianteEvaluacionesQueryRepository"
     ],
     "t": "SQLAlchemyEstudianteEvaluacionesQueryRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `EvaluacionActivaQueryPort` (US-3.2.4).",
     "file": "src/actividad_evaluativa/frameworks/repositories/evaluacion_activa_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.actividad_evaluativa.frameworks.repositories.evaluacion_activa_query_repository",
     "items": [
      "SQLAlchemyEvaluacionActivaQueryRepository"
     ],
     "t": "SQLAlchemyEvaluacionActivaQueryRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `EvaluacionEstudianteQueryPort` (`US-3.4.5`).",
     "file": "src/actividad_evaluativa/frameworks/repositories/evaluacion_estudiante_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.actividad_evaluativa.frameworks.repositories.evaluacion_estudiante_query_repository",
     "items": [
      "SQLAlchemyEvaluacionEstudianteQueryRepository"
     ],
     "t": "SQLAlchemyEvaluacionEstudianteQueryRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `EventStorePort`.",
     "file": "src/actividad_evaluativa/frameworks/event_store/sqlalchemy_event_store.py",
     "grupo": "Event store",
     "id": "src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store",
     "items": [
      "SQLAlchemyEventStore"
     ],
     "t": "SQLAlchemyEventStore"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `ParticipantesSesionQueryPort` (US-6.1.3).",
     "file": "src/actividad_evaluativa/frameworks/repositories/participantes_sesion_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.actividad_evaluativa.frameworks.repositories.participantes_sesion_query_repository",
     "items": [
      "SQLAlchemyParticipantesSesionQueryRepository"
     ],
     "t": "SQLAlchemyParticipantesSesionQueryRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `SesionesEnVivoQueryPort` (US-6.3.2).",
     "file": "src/actividad_evaluativa/frameworks/repositories/sesiones_en_vivo_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.actividad_evaluativa.frameworks.repositories.sesiones_en_vivo_query_repository",
     "items": [
      "SQLAlchemySesionesEnVivoQueryRepository"
     ],
     "t": "SQLAlchemySesionesEnVivoQueryRepository"
    },
    {
     "col": "salida",
     "d": "Implementación de `CanalTiempoRealPort` sobre WebSockets (`US-6.1.1`).",
     "file": "src/actividad_evaluativa/frameworks/websockets/websocket_canal_tiempo_real.py",
     "grupo": "WebSocket",
     "id": "src.actividad_evaluativa.frameworks.websockets.websocket_canal_tiempo_real",
     "items": [
      "WebSocketCanalTiempoReal"
     ],
     "t": "WebSocketCanalTiempoReal"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa los puertos de proyecciones de la sesión en vivo (US-6.2.3).",
     "file": "src/actividad_evaluativa/frameworks/repositories/proyecciones_en_vivo_repository.py",
     "grupo": "Repositorios",
     "id": "src.actividad_evaluativa.frameworks.repositories.proyecciones_en_vivo_repository",
     "items": [
      "SQLAlchemyProyeccionesEnVivo",
      "SQLAlchemyProyeccionesEnVivoQuery"
     ],
     "t": "proyecciones_en_vivo_repository"
    },
    {
     "col": "uc",
     "d": "La regla de acceso del docente, en un solo lugar (`US-RT-08`, `ACT-PR-05`).",
     "file": "src/actividad_evaluativa/use_cases/_autorizacion_docente.py",
     "grupo": "Soporte compartido",
     "id": "src.actividad_evaluativa.use_cases._autorizacion_docente",
     "items": [],
     "t": "_autorizacion_docente"
    },
    {
     "col": "uc",
     "d": "Verificación común: la comisión no está cerrada (`US-MF-04a`).",
     "file": "src/actividad_evaluativa/use_cases/_comision_abierta.py",
     "grupo": "Soporte compartido",
     "id": "src.actividad_evaluativa.use_cases._comision_abierta",
     "items": [],
     "t": "_comision_abierta"
    },
    {
     "col": "uc",
     "d": "Verificación común: la materia no está dada de baja (`US-RT-10`, `BAN-PR-03`).",
     "file": "src/actividad_evaluativa/use_cases/_materia_activa.py",
     "grupo": "Soporte compartido",
     "id": "src.actividad_evaluativa.use_cases._materia_activa",
     "items": [],
     "t": "_materia_activa"
    },
    {
     "col": "uc",
     "d": "Resolución compartida de nombres de Estudiantes en la sesión en vivo (`US-6.3.1`).",
     "file": "src/actividad_evaluativa/use_cases/_resolucion_nombres.py",
     "grupo": "Soporte compartido",
     "id": "src.actividad_evaluativa.use_cases._resolucion_nombres",
     "items": [],
     "t": "_resolucion_nombres"
    },
    {
     "col": "uc",
     "d": "Caso de uso: exige que un usuario pertenezca a la comisión de una sesión en vivo (US-12.1.2).",
     "file": "src/actividad_evaluativa/use_cases/autorizar_acceso_sesion_en_vivo.py",
     "grupo": "Autorización",
     "id": "src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo",
     "items": [
      "AutorizarAccesoSesionEnVivoUseCase"
     ],
     "t": "autorizar_acceso_sesion_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: decide si un usuario puede abrir el canal en vivo de una sesión (US-12.1.1).",
     "file": "src/actividad_evaluativa/use_cases/autorizar_conexion_canal.py",
     "grupo": "Autorización",
     "id": "src.actividad_evaluativa.use_cases.autorizar_conexion_canal",
     "items": [
      "AutorizarConexionCanalUseCase"
     ],
     "t": "autorizar_conexion_canal"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente avanza a la siguiente pregunta de la sesión en vivo (US-6.2.6, RF-09).",
     "file": "src/actividad_evaluativa/use_cases/avanzar_siguiente_pregunta.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta",
     "items": [
      "AvanzarSiguientePreguntaUseCase"
     ],
     "t": "avanzar_siguiente_pregunta"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente cancela una sesión en vivo que nunca inició (US-ADJ-58).",
     "file": "src/actividad_evaluativa/use_cases/cancelar_sesion_en_vivo.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo",
     "items": [
      "CancelarSesionEnVivoUseCase"
     ],
     "t": "cancelar_sesion_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: Docente cierra una actividad manualmente antes de tiempo (RF-11b, US-3.3.2).",
     "file": "src/actividad_evaluativa/use_cases/cerrar_actividad.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.cerrar_actividad",
     "items": [
      "CerrarActividadUseCase"
     ],
     "t": "cerrar_actividad"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente cierra la pregunta actual de la sesión en vivo (US-6.2.5, RF-09).",
     "file": "src/actividad_evaluativa/use_cases/cerrar_pregunta_actual.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.cerrar_pregunta_actual",
     "items": [
      "CerrarPreguntaActualUseCase"
     ],
     "t": "cerrar_pregunta_actual"
    },
    {
     "col": "uc",
     "d": "Caso de uso: alta de una `ActividadEvaluativaPeriodoAbierto` (US-3.1.2, RF-11).",
     "file": "src/actividad_evaluativa/use_cases/crear_actividad_periodo_abierto.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto",
     "items": [
      "CrearActividadPeriodoAbiertoUseCase"
     ],
     "t": "crear_actividad_periodo_abierto"
    },
    {
     "col": "uc",
     "d": "Caso de uso: alta de una `ActividadEvaluativaEnVivo` (US-6.1.2, RF-08).",
     "file": "src/actividad_evaluativa/use_cases/crear_sesion_en_vivo.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.crear_sesion_en_vivo",
     "items": [
      "CrearSesionEnVivoUseCase"
     ],
     "t": "crear_sesion_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente elimina una actividad de período abierto sin uso (`US-MF-02`).",
     "file": "src/actividad_evaluativa/use_cases/eliminar_actividad.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.eliminar_actividad",
     "items": [
      "EliminarActividadUseCase"
     ],
     "t": "eliminar_actividad"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente elimina una sesión en vivo que nunca inició (`US-MF-02`).",
     "file": "src/actividad_evaluativa/use_cases/eliminar_sesion_en_vivo.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo",
     "items": [
      "EliminarSesionEnVivoUseCase"
     ],
     "t": "eliminar_sesion_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: cierre explícito de una `Evaluacion` `EnCurso`/`Suspendida` (US-3.2.3).",
     "file": "src/actividad_evaluativa/use_cases/finalizar_evaluacion.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.finalizar_evaluacion",
     "items": [
      "FinalizarEvaluacionUseCase"
     ],
     "t": "finalizar_evaluacion"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente finaliza la sesión en vivo y todos ven el ranking (US-6.2.7).",
     "file": "src/actividad_evaluativa/use_cases/finalizar_sesion_en_vivo.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo",
     "items": [
      "FinalizarSesionEnVivoUseCase"
     ],
     "t": "finalizar_sesion_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: inicio de una `Evaluacion` con set aleatorio fijo (US-3.1.3, RF-12).",
     "file": "src/actividad_evaluativa/use_cases/iniciar_evaluacion.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.iniciar_evaluacion",
     "items": [
      "IniciarEvaluacionUseCase"
     ],
     "t": "iniciar_evaluacion"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente inicia una sesión en vivo (US-6.1.4, RF-08).",
     "file": "src/actividad_evaluativa/use_cases/iniciar_sesion_en_vivo.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo",
     "items": [
      "IniciarSesionEnVivoUseCase"
     ],
     "t": "iniciar_sesion_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: listado de actividades de una materia (`US-3.4.2`, RF-11).",
     "file": "src/actividad_evaluativa/use_cases/listar_actividades.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.listar_actividades",
     "items": [
      "ListarActividadesUseCase"
     ],
     "t": "listar_actividades"
    },
    {
     "col": "uc",
     "d": "Caso de uso: actividades visibles para el Estudiante, con estado por-estudiante (`US-3.4.5`).",
     "file": "src/actividad_evaluativa/use_cases/listar_actividades_visibles.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.listar_actividades_visibles",
     "items": [
      "ActividadVisible",
      "ListarActividadesVisiblesUseCase"
     ],
     "t": "listar_actividades_visibles"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente lista los participantes de la sala de espera (US-6.2.8).",
     "file": "src/actividad_evaluativa/use_cases/listar_participantes.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.listar_participantes",
     "items": [
      "ListarParticipantesUseCase"
     ],
     "t": "listar_participantes"
    },
    {
     "col": "uc",
     "d": "Caso de uso: listar las sesiones en vivo de una Comisión (US-6.3.2).",
     "file": "src/actividad_evaluativa/use_cases/listar_sesiones_en_vivo.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo",
     "items": [
      "ListarSesionesEnVivoUseCase"
     ],
     "t": "listar_sesiones_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: Docente modifica el período de disponibilidad de una actividad (RF-11b).",
     "file": "src/actividad_evaluativa/use_cases/modificar_periodo_disponibilidad.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad",
     "items": [
      "ModificarPeriodoDisponibilidadUseCase"
     ],
     "t": "modificar_periodo_disponibilidad"
    },
    {
     "col": "uc",
     "d": "Caso de uso: Docente edita el título de una actividad ya creada (`US-ADJ-10`).",
     "file": "src/actividad_evaluativa/use_cases/modificar_titulo_actividad.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.modificar_titulo_actividad",
     "items": [
      "ModificarTituloActividadUseCase"
     ],
     "t": "modificar_titulo_actividad"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Docente muestra las opciones de la pregunta actual (US-6.2.2, RF-09).",
     "file": "src/actividad_evaluativa/use_cases/mostrar_opciones_en_vivo.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo",
     "items": [
      "MostrarOpcionesEnVivoUseCase"
     ],
     "t": "mostrar_opciones_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: detalle de una actividad puntual (`US-3.4.4`, RF-11b).",
     "file": "src/actividad_evaluativa/use_cases/obtener_actividad.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.obtener_actividad",
     "items": [
      "ObtenerActividadUseCase"
     ],
     "t": "obtener_actividad"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el Estudiante descarga la constancia en PDF de su evaluación (`US-MF-03`, RF-13).",
     "file": "src/actividad_evaluativa/use_cases/obtener_constancia_evaluacion.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion",
     "items": [
      "ObtenerConstanciaEvaluacionUseCase"
     ],
     "t": "obtener_constancia_evaluacion"
    },
    {
     "col": "uc",
     "d": "Caso de uso: reúne los datos que rodean a la evaluación en la constancia (`US-MF-03`).",
     "file": "src/actividad_evaluativa/use_cases/obtener_encabezado_de_constancia.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia",
     "items": [
      "ObtenerEncabezadoDeConstanciaUseCase"
     ],
     "t": "obtener_encabezado_de_constancia"
    },
    {
     "col": "uc",
     "d": "Caso de uso: consultar el estado actual de la sesión en vivo (US-6.2.8, reconexión).",
     "file": "src/actividad_evaluativa/use_cases/obtener_estado_sesion.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.obtener_estado_sesion",
     "items": [
      "PreguntaActualVista",
      "ResultadoPregunta",
      "EstadoSesion",
      "ObtenerEstadoSesionUseCase"
     ],
     "t": "obtener_estado_sesion"
    },
    {
     "col": "uc",
     "d": "Caso de uso: consultar el ranking de la sesión en vivo (US-6.2.8, RF-10).",
     "file": "src/actividad_evaluativa/use_cases/obtener_ranking.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.obtener_ranking",
     "items": [
      "ObtenerRankingUseCase"
     ],
     "t": "obtener_ranking"
    },
    {
     "col": "uc",
     "d": "Caso de uso: un Docente pide la revisión de una evaluación de su comisión (`US-RT-08`).",
     "file": "src/actividad_evaluativa/use_cases/obtener_revision_como_docente.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.obtener_revision_como_docente",
     "items": [
      "ObtenerRevisionComoDocenteUseCase"
     ],
     "t": "obtener_revision_como_docente"
    },
    {
     "col": "uc",
     "d": "Caso de uso: query de revisión completa de una `Evaluacion` `Finalizada` (US-3.2.3, RF-13).",
     "file": "src/actividad_evaluativa/use_cases/obtener_revision_evaluacion.py",
     "grupo": "Consultas",
     "id": "src.actividad_evaluativa.use_cases.obtener_revision_evaluacion",
     "items": [
      "ObtenerRevisionEvaluacionUseCase"
     ],
     "t": "obtener_revision_evaluacion"
    },
    {
     "col": "uc",
     "d": "Armado compartido del mensaje `pregunta_presentada` (`US-6.1.4`, `US-6.2.6`).",
     "file": "src/actividad_evaluativa/use_cases/pregunta_presentada.py",
     "grupo": "Soporte compartido",
     "id": "src.actividad_evaluativa.use_cases.pregunta_presentada",
     "items": [],
     "t": "pregunta_presentada"
    },
    {
     "col": "uc",
     "d": "Caso de uso: reanudación explícita de una `Evaluacion` `Suspendida` (US-3.2.2).",
     "file": "src/actividad_evaluativa/use_cases/reanudar_evaluacion.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.reanudar_evaluacion",
     "items": [
      "ReanudarEvaluacionUseCase"
     ],
     "t": "reanudar_evaluacion"
    },
    {
     "col": "uc",
     "d": "Caso de uso: confirmación de una respuesta con persistencia atómica (US-3.2.1, RF-13).",
     "file": "src/actividad_evaluativa/use_cases/registrar_respuesta.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.registrar_respuesta",
     "items": [
      "RegistrarRespuestaUseCase"
     ],
     "t": "registrar_respuesta"
    },
    {
     "col": "uc",
     "d": "Caso de uso: un Estudiante responde la pregunta actual de la sesión en vivo (US-6.2.4).",
     "file": "src/actividad_evaluativa/use_cases/responder_pregunta_en_vivo.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo",
     "items": [
      "ResultadoRespuestaEnVivo",
      "ResponderPreguntaEnVivoUseCase"
     ],
     "t": "responder_pregunta_en_vivo"
    },
    {
     "col": "uc",
     "d": "Acceso al stream de una sesión en vivo, compartido por sus casos de uso (`US-12.3.2`).",
     "file": "src/actividad_evaluativa/use_cases/sesiones_en_vivo.py",
     "grupo": "Soporte compartido",
     "id": "src.actividad_evaluativa.use_cases.sesiones_en_vivo",
     "items": [
      "SesionesEnVivo"
     ],
     "t": "sesiones_en_vivo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: pausa explícita de una `Evaluacion` `EnCurso` (US-3.2.2).",
     "file": "src/actividad_evaluativa/use_cases/suspender_evaluacion.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.suspender_evaluacion",
     "items": [
      "SuspenderEvaluacionUseCase"
     ],
     "t": "suspender_evaluacion"
    },
    {
     "col": "uc",
     "d": "Caso de uso: un Estudiante se une a una sesión en vivo (US-6.1.3, RF-08).",
     "file": "src/actividad_evaluativa/use_cases/unirse_a_sesion_en_vivo.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo",
     "items": [
      "UnirseASesionEnVivoUseCase"
     ],
     "t": "unirse_a_sesion_en_vivo"
    },
    {
     "col": "uc",
     "d": "Servicio compartido de autorización por Comisión/Materia (`US-ADJ-57`).",
     "file": "src/actividad_evaluativa/use_cases/verificar_autorizacion_comision.py",
     "grupo": "Autorización",
     "id": "src.actividad_evaluativa.use_cases.verificar_autorizacion_comision",
     "items": [
      "VerificarAutorizacionComisionService"
     ],
     "t": "verificar_autorizacion_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: Policy `VerificadorDeVencimientos`, Reglas 1 y 2 (US-3.2.4).",
     "file": "src/actividad_evaluativa/use_cases/verificar_vencimientos.py",
     "grupo": "Comandos",
     "id": "src.actividad_evaluativa.use_cases.verificar_vencimientos",
     "items": [
      "ResumenVerificacion",
      "VerificarVencimientosUseCase"
     ],
     "t": "verificar_vencimientos"
    }
   ],
   "nombre": "Actividad Evaluativa",
   "patron": "Event Sourcing + CQRS",
   "resumen": "Actividades de período abierto y sesiones en vivo: intentos, respuestas, puntaje y ranking.",
   "tipo": "Core Domain",
   "veredictos": [
    [
     "Sí",
     "Cuatro capas, dependencias hacia adentro y puertos implementados afuera."
    ],
    [
     "No",
     "Hay capas, pero la persistencia no está debajo del dominio: el dominio define puertos y frameworks los implementa (inversión de dependencia)."
    ],
    [
     "No",
     "Guarda el estado como eventos, pero nadie se suscribe a ellos: las proyecciones se actualizan en la misma operación, la notificación es una llamada directa (ADR-006) y el WebSocket avisa al navegador, no a otro componente."
    ]
   ],
   "vista_doc": "12-componentes-actividad-evaluativa.md"
  },
  "analytics": {
   "adr": "ADR-001 (Clean Architecture por BC) · ADR-002 · ADR-026",
   "aristas": [
    [
     "actor:web",
     "src.analytics.frameworks.api.analytics_router",
     "usa"
    ],
    [
     "src.analytics.entities.calculo.componentes",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.entities.calculo.parametros",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.entities.calculo.politica",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.entities.calculo.politica",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.entities.calculo.resultado",
     "src.analytics.entities.calculo.componentes",
     "usa"
    ],
    [
     "src.analytics.entities.calculo.resultado",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.entities.calculo.resultado",
     "src.analytics.entities.calculo.politica",
     "usa"
    ],
    [
     "src.analytics.entities.calculo.resultado",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.entities.ports.actividades_de_comision_consulta_port",
     "src.analytics.frameworks.adapters.actividades_de_comision_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.comision_consulta_port",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.entities.ports.comision_consulta_port",
     "src.analytics.frameworks.adapters.comision_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.estudiante_consulta_port",
     "src.analytics.frameworks.adapters.estudiante_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.materia_consulta_port",
     "src.analytics.frameworks.adapters.materia_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.parametros_de_calculo_repository_port",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.entities.ports.parametros_de_calculo_repository_port",
     "src.analytics.frameworks.repositories.parametros_de_calculo_repository",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.pregunta_metadato_consulta_port",
     "src.analytics.frameworks.adapters.pregunta_metadato_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.reporte_de_cierre_pdf_port",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.entities.ports.reporte_de_cierre_pdf_port",
     "src.analytics.frameworks.adapters.reporte_de_cierre_pdf_port_fpdf",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.resultado_de_cierre_repository_port",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.entities.ports.resultado_de_cierre_repository_port",
     "src.analytics.frameworks.repositories.resultado_de_cierre_repository",
     "implementa"
    ],
    [
     "src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port",
     "src.analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.analytics.entities.resultado_de_cierre",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.actividades_de_comision_consulta_port_in_process",
     "src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.comision_consulta_port_in_process",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.estudiante_consulta_port_in_process",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process",
     "externo:actividad_evaluativa:codigo",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process",
     "externo:actividad_evaluativa:orm",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process",
     "src.analytics.entities.ports.actividades_de_comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.materia_consulta_port_in_process",
     "externo:banco_preguntas:codigo",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.pregunta_metadato_consulta_port_in_process",
     "externo:banco_preguntas:orm",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.reporte_de_cierre_pdf_port_fpdf",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process",
     "externo:actividad_evaluativa:codigo",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process",
     "externo:actividad_evaluativa:orm",
     "usa"
    ],
    [
     "src.analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process",
     "src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process",
     "usa"
    ],
    [
     "src.analytics.frameworks.api.analytics_router",
     "src.analytics.interface_adapters.controllers.analytics_completitud_controller",
     "usa"
    ],
    [
     "src.analytics.frameworks.api.analytics_router",
     "src.analytics.interface_adapters.controllers.analytics_controller",
     "usa"
    ],
    [
     "src.analytics.frameworks.api.analytics_router",
     "src.analytics.interface_adapters.controllers.analytics_informes_controller",
     "usa"
    ],
    [
     "src.analytics.frameworks.api.analytics_router",
     "src.analytics.interface_adapters.controllers.analytics_parametros_de_calculo_controller",
     "usa"
    ],
    [
     "src.analytics.frameworks.api.analytics_router",
     "src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller",
     "usa"
    ],
    [
     "src.analytics.frameworks.api.analytics_router",
     "src.analytics.interface_adapters.controllers.parametros_entrada",
     "usa"
    ],
    [
     "src.analytics.frameworks.api.analytics_router",
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "usa"
    ],
    [
     "src.analytics.frameworks.repositories.parametros_de_calculo_repository",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.frameworks.repositories.parametros_de_calculo_repository",
     "tabla:parametros_de_calculo",
     "usa"
    ],
    [
     "src.analytics.frameworks.repositories.resultado_de_cierre_repository",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.frameworks.repositories.resultado_de_cierre_repository",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.frameworks.repositories.resultado_de_cierre_repository",
     "tabla:resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_completitud_controller",
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_completitud_controller",
     "src.analytics.use_cases.obtener_completitud_por_actividad",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_controller",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_controller",
     "src.analytics.entities.ports.estudiante_consulta_port",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_controller",
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_controller",
     "src.analytics.use_cases.obtener_desempeno_estudiante",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_controller",
     "src.analytics.use_cases.obtener_evolucion_temporal_estudiante",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_informes_controller",
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_informes_controller",
     "src.analytics.use_cases.obtener_desempeno_por_comision",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_informes_controller",
     "src.analytics.use_cases.obtener_evolucion_temporal_comision",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_informes_controller",
     "src.analytics.use_cases.obtener_ranking_preguntas_falladas",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_informes_controller",
     "src.analytics.use_cases.obtener_tasa_error_por_tema",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_parametros_de_calculo_controller",
     "src.analytics.interface_adapters.controllers.parametros_entrada",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_parametros_de_calculo_controller",
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_parametros_de_calculo_controller",
     "src.analytics.use_cases.consultar_parametros_de_calculo",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_parametros_de_calculo_controller",
     "src.analytics.use_cases.guardar_parametros_de_calculo",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller",
     "src.analytics.interface_adapters.controllers.parametros_entrada",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller",
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller",
     "src.analytics.use_cases.generar_reporte_de_cierre",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller",
     "src.analytics.use_cases.obtener_resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller",
     "src.analytics.use_cases.prever_resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.controllers.parametros_entrada",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.use_cases.obtener_completitud_por_actividad",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.use_cases.obtener_desempeno_estudiante",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.use_cases.obtener_desempeno_por_comision",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.use_cases.obtener_evolucion_temporal_comision",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.use_cases.obtener_evolucion_temporal_estudiante",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.use_cases.obtener_ranking_preguntas_falladas",
     "usa"
    ],
    [
     "src.analytics.interface_adapters.presenters.analytics_presenter",
     "src.analytics.use_cases.obtener_tasa_error_por_tema",
     "usa"
    ],
    [
     "src.analytics.use_cases._acceso_a_comision",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases._acceso_a_comision",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._datos_de_cierre",
     "src.analytics.entities.calculo.resultado",
     "usa"
    ],
    [
     "src.analytics.use_cases._datos_de_cierre",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases._datos_de_cierre",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._datos_de_cierre",
     "src.analytics.entities.ports.materia_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._datos_de_cierre",
     "src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._datos_de_cierre",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases._datos_de_cierre",
     "src.analytics.use_cases._periodo_abierto_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases._foto_de_cierre",
     "src.analytics.entities.calculo.politica",
     "usa"
    ],
    [
     "src.analytics.use_cases._foto_de_cierre",
     "src.analytics.entities.calculo.resultado",
     "usa"
    ],
    [
     "src.analytics.use_cases._foto_de_cierre",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._foto_de_cierre",
     "src.analytics.entities.ports.parametros_de_calculo_repository_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._foto_de_cierre",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases._foto_de_cierre",
     "src.analytics.use_cases._datos_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases._foto_de_cierre",
     "src.analytics.use_cases.consultar_parametros_de_calculo",
     "usa"
    ],
    [
     "src.analytics.use_cases._foto_de_cierre",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.analytics.use_cases._periodo_abierto_de_cierre",
     "src.analytics.entities.calculo.componentes",
     "usa"
    ],
    [
     "src.analytics.use_cases._periodo_abierto_de_cierre",
     "src.analytics.entities.ports.actividades_de_comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._periodo_abierto_de_cierre",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._periodo_abierto_de_cierre",
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases._periodo_abierto_de_cierre",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases._periodo_abierto_de_cierre",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.analytics.use_cases.consultar_parametros_de_calculo",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.use_cases.consultar_parametros_de_calculo",
     "src.analytics.entities.ports.parametros_de_calculo_repository_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.consultar_parametros_de_calculo",
     "src.analytics.use_cases._acceso_a_comision",
     "usa"
    ],
    [
     "src.analytics.use_cases.generar_reporte_de_cierre",
     "src.analytics.entities.ports.reporte_de_cierre_pdf_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.generar_reporte_de_cierre",
     "src.analytics.use_cases.obtener_resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases.generar_reporte_de_cierre",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.analytics.use_cases.guardar_parametros_de_calculo",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.use_cases.guardar_parametros_de_calculo",
     "src.analytics.entities.ports.parametros_de_calculo_repository_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.guardar_parametros_de_calculo",
     "src.analytics.use_cases._acceso_a_comision",
     "usa"
    ],
    [
     "src.analytics.use_cases.guardar_parametros_de_calculo",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_completitud_por_actividad",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_completitud_por_actividad",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_completitud_por_actividad",
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_desempeno_estudiante",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_desempeno_estudiante",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_desempeno_estudiante",
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_desempeno_estudiante",
     "src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_desempeno_por_comision",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_desempeno_por_comision",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_desempeno_por_comision",
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_evolucion_temporal_comision",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_evolucion_temporal_comision",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_evolucion_temporal_comision",
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_evolucion_temporal_estudiante",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_evolucion_temporal_estudiante",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_evolucion_temporal_estudiante",
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_ranking_preguntas_falladas",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_ranking_preguntas_falladas",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_ranking_preguntas_falladas",
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_ranking_preguntas_falladas",
     "src.analytics.entities.ports.pregunta_metadato_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_resultado_de_cierre",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_resultado_de_cierre",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_resultado_de_cierre",
     "src.analytics.entities.ports.resultado_de_cierre_repository_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_resultado_de_cierre",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_resultado_de_cierre",
     "src.analytics.use_cases._foto_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_tasa_error_por_tema",
     "src.analytics.entities.errors",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_tasa_error_por_tema",
     "src.analytics.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_tasa_error_por_tema",
     "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.obtener_tasa_error_por_tema",
     "src.analytics.entities.ports.pregunta_metadato_consulta_port",
     "usa"
    ],
    [
     "src.analytics.use_cases.prever_resultado_de_cierre",
     "src.analytics.entities.calculo.parametros",
     "usa"
    ],
    [
     "src.analytics.use_cases.prever_resultado_de_cierre",
     "src.analytics.entities.calculo.politica",
     "usa"
    ],
    [
     "src.analytics.use_cases.prever_resultado_de_cierre",
     "src.analytics.entities.calculo.resultado",
     "usa"
    ],
    [
     "src.analytics.use_cases.prever_resultado_de_cierre",
     "src.analytics.entities.resultado_de_cierre",
     "usa"
    ],
    [
     "src.analytics.use_cases.prever_resultado_de_cierre",
     "src.analytics.use_cases._acceso_a_comision",
     "usa"
    ],
    [
     "src.analytics.use_cases.prever_resultado_de_cierre",
     "src.analytics.use_cases._datos_de_cierre",
     "usa"
    ],
    [
     "src.shared.entities.ports.reloj",
     "src.shared.frameworks.reloj",
     "implementa"
    ]
   ],
   "cadenas": [
    {
     "pasos": [
      {
       "capa": "fw",
       "t": "Router"
      },
      {
       "capa": "ia",
       "t": "Controller"
      },
      {
       "capa": "uc",
       "t": "Caso de uso"
      },
      {
       "capa": "ent",
       "t": "Puerto de lectura"
      },
      {
       "capa": "fw",
       "t": "Adaptador"
      },
      {
       "capa": "ext",
       "t": "Datos de otro BC"
      }
     ],
     "rotulo": "Consulta"
    }
   ],
   "desviaciones": [],
   "grupos": {
    "dominio": [
     "Errores"
    ],
    "puertos": [
     "Lectura",
     "De shared/"
    ],
    "uc": [
     "Consultas"
    ]
   },
   "identificada": "Clean Architecture sin modelo de dominio (solo consultas)",
   "nodos": [
    {
     "col": "actores",
     "d": "La aplicación web que consume la API del BC.",
     "grupo": "Usuarios",
     "id": "actor:web",
     "items": [],
     "s": "HTTP con JWT",
     "t": "Frontend React"
    },
    {
     "col": "dominio",
     "d": "Foto del resultado final de una comisión al cerrarse (`US-MF-04b`, `ADR-038`).",
     "file": "src/analytics/entities/resultado_de_cierre.py",
     "grupo": "Errores",
     "id": "src.analytics.entities.resultado_de_cierre",
     "items": [
      "FilaDeResultado",
      "ActividadConsiderada",
      "SesionConsiderada",
      "EncabezadoDeCierre",
      "ResultadoDeCierre"
     ],
     "t": "ResultadoDeCierre"
    },
    {
     "col": "dominio",
     "d": "Calculadores de componente: evaluaciones y sesiones en vivo (`ADR-038`).",
     "file": "src/analytics/entities/calculo/componentes.py",
     "grupo": "Errores",
     "id": "src.analytics.entities.calculo.componentes",
     "items": [
      "EvaluacionRealizada"
     ],
     "t": "componentes"
    },
    {
     "col": "dominio",
     "d": "Errores de dominio propios del BC Analytics.",
     "file": "src/analytics/entities/errors.py",
     "grupo": "Errores",
     "id": "src.analytics.entities.errors",
     "items": [
      "ComisionNoPerteneceAMateria",
      "ActividadNoExiste",
      "EstudianteNoExiste",
      "MateriaNoAutorizada",
      "ComisionNoAutorizada",
      "ComisionNoCerrada",
      "ComisionSinEstudiantes",
      "PoliticaDeCalculoDesconocida",
      "ParametrosDeCalculoInvalidos",
      "ComisionNoExiste",
      "ComisionYaCerrada"
     ],
     "t": "errors"
    },
    {
     "col": "dominio",
     "d": "Parámetros del cálculo del resultado final: datos, no código (`ADR-038`).",
     "file": "src/analytics/entities/calculo/parametros.py",
     "grupo": "Errores",
     "id": "src.analytics.entities.calculo.parametros",
     "items": [
      "DatosDeParametros",
      "ParametrosDeCalculo"
     ],
     "t": "parametros"
    },
    {
     "col": "dominio",
     "d": "Política de combinación y registro de políticas versionadas (`ADR-038`).",
     "file": "src/analytics/entities/calculo/politica.py",
     "grupo": "Errores",
     "id": "src.analytics.entities.calculo.politica",
     "items": [
      "Componentes",
      "PoliticaDeCalculo",
      "PoliticaPonderadaV1"
     ],
     "t": "politica"
    },
    {
     "col": "dominio",
     "d": "Arma las filas del resultado final a partir de lo leído (`ADR-038`). Función pura.",
     "file": "src/analytics/entities/calculo/resultado.py",
     "grupo": "Errores",
     "id": "src.analytics.entities.calculo.resultado",
     "items": [
      "DatosDeCierre"
     ],
     "t": "resultado"
    },
    {
     "col": "entrada",
     "d": "Router base del BC Analytics: consulta de desempeño (`US-4.1.2`, `US-4.2.1`, `US-4.2.4`).",
     "file": "src/analytics/frameworks/api/analytics_router.py",
     "grupo": "Routers",
     "id": "src.analytics.frameworks.api.analytics_router",
     "items": [
      "GET /analytics/materias/{materia_id}/mi-desempeno",
      "GET /analytics/materias/{materia_id}/estudiantes/{estudiante_id}/desempeno",
      "GET /analytics/materias/{materia_id}/tasa-error-por-tema",
      "GET /analytics/materias/{materia_id}/comisiones/{comision_id}/desempeno",
      "GET /analytics/materias/{materia_id}/estudiantes/{estudiante_id}/evolucion-temporal",
      "GET /analytics/materias/{materia_id}/comisiones/{comision_id}/evolucion-temporal",
      "GET /analytics/materias/{materia_id}/ranking-preguntas-falladas",
      "GET /analytics/actividades/{actividad_id}/completitud",
      "GET /analytics/comisiones/{comision_id}/resultado-final",
      "GET /analytics/comisiones/{comision_id}/resultado-final/reporte.pdf",
      "GET /analytics/comisiones/{comision_id}/parametros-de-calculo",
      "PUT /analytics/comisiones/{comision_id}/parametros-de-calculo",
      "POST /analytics/comisiones/{comision_id}/resultado-final/vista-previa"
     ],
     "t": "analytics_router"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:actividad_evaluativa:codigo",
     "items": [
      "ActividadEvaluativaEnVivo",
      "ActividadEvaluativaPeriodoAbierto",
      "EstadoEvaluacion",
      "EstadoSesionEnVivo",
      "Evaluacion",
      "EventoAlmacenado",
      "ParticipacionEnVivo",
      "es_de_comision",
      "esta_terminada",
      "historia"
     ],
     "s": "código interno",
     "t": "BC Actividad Evaluativa"
    },
    {
     "col": "externos",
     "d": "Lectura directa de modelos ORM ajenos: excepción que ADR-026 concede a Analytics.",
     "grupo": "Otros BC",
     "id": "externo:actividad_evaluativa:orm",
     "items": [
      "EventoModel",
      "RankingPorSesionModel"
     ],
     "s": "modelos ORM (ADR-026)",
     "t": "BC Actividad Evaluativa"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:banco_preguntas:codigo",
     "items": [
      "MateriasDeBanco"
     ],
     "s": "código interno",
     "t": "BC Banco de Preguntas"
    },
    {
     "col": "externos",
     "d": "Lectura directa de modelos ORM ajenos: excepción que ADR-026 concede a Analytics.",
     "grupo": "Otros BC",
     "id": "externo:banco_preguntas:orm",
     "items": [
      "PreguntaPlantillaModel"
     ],
     "s": "modelos ORM (ADR-026)",
     "t": "BC Banco de Preguntas"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:identidad:codigo",
     "items": [
      "ComisionesDeIdentidad",
      "CuentasDeIdentidad"
     ],
     "s": "código interno",
     "t": "BC Identidad"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/analytics/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:parametros_de_calculo",
     "items": [],
     "s": "ParametrosDeCalculoModel",
     "t": "parametros_de_calculo"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/analytics/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:resultado_de_cierre",
     "items": [],
     "s": "ResultadoDeCierreModel",
     "t": "resultado_de_cierre"
    },
    {
     "col": "ia",
     "d": "Controller de la API del BC Analytics — completitud de una actividad puntual (`US-ADJ-47`).",
     "file": "src/analytics/interface_adapters/controllers/analytics_completitud_controller.py",
     "grupo": "Controllers",
     "id": "src.analytics.interface_adapters.controllers.analytics_completitud_controller",
     "items": [
      "AnalyticsCompletitudController"
     ],
     "t": "AnalyticsCompletitudController"
    },
    {
     "col": "ia",
     "d": "Controller de la API del BC Analytics — desempeño individual del Estudiante.",
     "file": "src/analytics/interface_adapters/controllers/analytics_controller.py",
     "grupo": "Controllers",
     "id": "src.analytics.interface_adapters.controllers.analytics_controller",
     "items": [
      "AnalyticsController"
     ],
     "t": "AnalyticsController"
    },
    {
     "col": "ia",
     "d": "Controller de la API del BC Analytics — informes agregados de comisión/materia.",
     "file": "src/analytics/interface_adapters/controllers/analytics_informes_controller.py",
     "grupo": "Controllers",
     "id": "src.analytics.interface_adapters.controllers.analytics_informes_controller",
     "items": [
      "AnalyticsInformesController"
     ],
     "t": "AnalyticsInformesController"
    },
    {
     "col": "ia",
     "d": "Controller de la API de Analytics: parámetros del cálculo de una comisión (`US-MF-04c`).",
     "file": "src/analytics/interface_adapters/controllers/analytics_parametros_de_calculo_controller.py",
     "grupo": "Controllers",
     "id": "src.analytics.interface_adapters.controllers.analytics_parametros_de_calculo_controller",
     "items": [
      "AnalyticsParametrosDeCalculoController"
     ],
     "t": "AnalyticsParametrosDeCalculoController"
    },
    {
     "col": "ia",
     "d": "Controller de la API de Analytics: resultado final, reporte y vista previa de una comisión.",
     "file": "src/analytics/interface_adapters/controllers/analytics_resultado_cierre_controller.py",
     "grupo": "Controllers",
     "id": "src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller",
     "items": [
      "AnalyticsResultadoCierreController"
     ],
     "t": "AnalyticsResultadoCierreController"
    },
    {
     "col": "ia",
     "d": "Parámetros del cálculo tal como llegan en un request (`US-MF-04c`).",
     "file": "src/analytics/interface_adapters/controllers/parametros_entrada.py",
     "grupo": "Controllers",
     "id": "src.analytics.interface_adapters.controllers.parametros_entrada",
     "items": [
      "ParametrosEntrada"
     ],
     "t": "ParametrosEntrada"
    },
    {
     "col": "ia",
     "d": "Presenters de Analytics (`ADR-031`): resultado de los casos de uso -> tipos de salida de la API.",
     "file": "src/analytics/interface_adapters/presenters/analytics_presenter.py",
     "grupo": "Presenters",
     "id": "src.analytics.interface_adapters.presenters.analytics_presenter",
     "items": [
      "EvaluacionDetalleSalida",
      "ResumenDesempenoSalida",
      "SesionEnVivoDetalleSalida",
      "DesempenoEstudianteSalida",
      "TasaErrorTemaSalida",
      "DesempenoComisionFilaSalida",
      "EvolucionTemporalPuntoSalida",
      "EvolucionTemporalComisionPuntoSalida",
      "RankingPreguntaFalladaSalida",
      "CompletitudFilaSalida",
      "CompletitudResumenSalida",
      "CompletitudPorActividadSalida",
      "FilaDeResultadoSalida",
      "ActividadConsideradaSalida",
      "SesionConsideradaSalida",
      "ResultadoDeCierreSalida",
      "ParametrosDeCalculoSalida",
      "VistaPreviaSalida"
     ],
     "t": "analytics_presenter"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de las actividades de período abierto que tuvo una comisión (`US-MF-04b`).",
     "file": "src/analytics/entities/ports/actividades_de_comision_consulta_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.actividades_de_comision_consulta_port",
     "items": [
      "ActividadDeComision",
      "ActividadesDeComisionConsultaPort"
     ],
     "t": "ActividadesDeComisionConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de `Comision` y su roster de estudiantes, dueña de BC Identidad.",
     "file": "src/analytics/entities/ports/comision_consulta_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.comision_consulta_port",
     "items": [
      "ComisionResumen",
      "EstudianteResumen",
      "CierreDeComision",
      "ComisionConsultaPort"
     ],
     "t": "ComisionConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de `Usuario` con rol Estudiante, dueño de BC Identidad.",
     "file": "src/analytics/entities/ports/estudiante_consulta_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.estudiante_consulta_port",
     "items": [
      "EstudianteConsultaPort"
     ],
     "t": "EstudianteConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta (CQRS, solo lectura) del desempeño de un estudiante en evaluaciones.",
     "file": "src/analytics/entities/ports/evaluacion_desempeno_consulta_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.evaluacion_desempeno_consulta_port",
     "items": [
      "NombreDeActividad",
      "EvaluacionDesempenoResumen",
      "ActividadResumen",
      "RespuestaVigente",
      "EvaluacionDesempenoConsultaPort"
     ],
     "t": "EvaluacionDesempenoConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta del nombre de una materia, dueña de BC Banco de Preguntas (`US-MF-04b`).",
     "file": "src/analytics/entities/ports/materia_consulta_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.materia_consulta_port",
     "items": [
      "MateriaConsultaPort"
     ],
     "t": "MateriaConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto del repositorio de parámetros de cálculo por comisión (`US-MF-04c`, `ADR-038`).",
     "file": "src/analytics/entities/ports/parametros_de_calculo_repository_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.parametros_de_calculo_repository_port",
     "items": [
      "ParametrosGuardados",
      "ParametrosDeCalculoRepositoryPort"
     ],
     "t": "ParametrosDeCalculoRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de metadatos de `PreguntaPlantilla`, dueña de BC Banco de Preguntas.",
     "file": "src/analytics/entities/ports/pregunta_metadato_consulta_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.pregunta_metadato_consulta_port",
     "items": [
      "MetadatoPreguntaResumen",
      "PreguntaMetadatoConsultaPort"
     ],
     "t": "PreguntaMetadatoConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto del reloj: la hora de un hecho se toma una sola vez y se pasa al dominio (`ADR-002`).",
     "file": "src/shared/entities/ports/reloj.py",
     "grupo": "De shared/",
     "id": "src.shared.entities.ports.reloj",
     "items": [
      "Reloj"
     ],
     "t": "Reloj"
    },
    {
     "col": "puertos",
     "d": "Puerto de generación del reporte PDF de cierre de una comisión (`US-MF-04b`, `ADR-037`).",
     "file": "src/analytics/entities/ports/reporte_de_cierre_pdf_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.reporte_de_cierre_pdf_port",
     "items": [
      "ReporteDeCierrePdfPort"
     ],
     "t": "ReporteDeCierrePdfPort"
    },
    {
     "col": "puertos",
     "d": "Puerto del repositorio de fotos del resultado final (`US-MF-04b`, `ADR-038`).",
     "file": "src/analytics/entities/ports/resultado_de_cierre_repository_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.resultado_de_cierre_repository_port",
     "items": [
      "ResultadoDeCierreRepositoryPort"
     ],
     "t": "ResultadoDeCierreRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta (CQRS, solo lectura) de la participación del Estudiante en el modo en vivo.",
     "file": "src/analytics/entities/ports/sesion_en_vivo_desempeno_consulta_port.py",
     "grupo": "Lectura",
     "id": "src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port",
     "items": [
      "SesionEnVivoDesempenoResumen",
      "SesionDeComision",
      "SesionEnVivoDesempenoConsultaPort"
     ],
     "t": "SesionEnVivoDesempenoConsultaPort"
    },
    {
     "col": "salida",
     "d": "Adapter de `ActividadesDeComisionConsultaPort` sobre el event store de Actividad Evaluativa.",
     "file": "src/analytics/frameworks/adapters/actividades_de_comision_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.analytics.frameworks.adapters.actividades_de_comision_consulta_port_in_process",
     "items": [
      "ActividadesDeComisionConsultaPortInProcess"
     ],
     "t": "ActividadesDeComisionConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `ComisionConsultaPort` — llamada in-process a BC Identidad (`US-4.2.2`).",
     "file": "src/analytics/frameworks/adapters/comision_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.analytics.frameworks.adapters.comision_consulta_port_in_process",
     "items": [
      "ComisionConsultaPortInProcess"
     ],
     "t": "ComisionConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `EstudianteConsultaPort` — llamada in-process a BC Identidad (`US-4.2.1`).",
     "file": "src/analytics/frameworks/adapters/estudiante_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.analytics.frameworks.adapters.estudiante_consulta_port_in_process",
     "items": [
      "EstudianteConsultaPortInProcess"
     ],
     "t": "EstudianteConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adapter que implementa `EvaluacionDesempenoConsultaPort` leyendo el event store ajeno.",
     "file": "src/analytics/frameworks/adapters/evaluacion_desempeno_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process",
     "items": [
      "EvaluacionDesempenoConsultaPortInProcess"
     ],
     "t": "EvaluacionDesempenoConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `MateriaConsultaPort`: llamada in-process a Banco de Preguntas (`US-MF-04b`).",
     "file": "src/analytics/frameworks/adapters/materia_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.analytics.frameworks.adapters.materia_consulta_port_in_process",
     "items": [
      "MateriaConsultaPortInProcess"
     ],
     "t": "MateriaConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `PreguntaMetadatoConsultaPort` — llamada in-process a Banco de Preguntas.",
     "file": "src/analytics/frameworks/adapters/pregunta_metadato_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.analytics.frameworks.adapters.pregunta_metadato_consulta_port_in_process",
     "items": [
      "PreguntaMetadatoConsultaPortInProcess"
     ],
     "t": "PreguntaMetadatoConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Implementación del puerto `Reloj` sobre el reloj del sistema.",
     "file": "src/shared/frameworks/reloj.py",
     "grupo": "De shared/",
     "id": "src.shared.frameworks.reloj",
     "items": [
      "RelojDelSistema"
     ],
     "t": "RelojDelSistema"
    },
    {
     "col": "salida",
     "d": "Adaptador de `ReporteDeCierrePdfPort` con `fpdf2` (`US-MF-04b`, `ADR-037`).",
     "file": "src/analytics/frameworks/adapters/reporte_de_cierre_pdf_port_fpdf.py",
     "grupo": "Infraestructura",
     "id": "src.analytics.frameworks.adapters.reporte_de_cierre_pdf_port_fpdf",
     "items": [
      "ReporteDeCierrePdfPortFpdf"
     ],
     "t": "ReporteDeCierrePdfPortFpdf"
    },
    {
     "col": "salida",
     "d": "Repositorio SQL de los parámetros de cálculo por comisión (`US-MF-04c`).",
     "file": "src/analytics/frameworks/repositories/parametros_de_calculo_repository.py",
     "grupo": "Repositorios",
     "id": "src.analytics.frameworks.repositories.parametros_de_calculo_repository",
     "items": [
      "SQLAlchemyParametrosDeCalculoRepository"
     ],
     "t": "SQLAlchemyParametrosDeCalculoRepository"
    },
    {
     "col": "salida",
     "d": "Repositorio SQL de las fotos del resultado final (`US-MF-04b`, `ADR-038`).",
     "file": "src/analytics/frameworks/repositories/resultado_de_cierre_repository.py",
     "grupo": "Repositorios",
     "id": "src.analytics.frameworks.repositories.resultado_de_cierre_repository",
     "items": [
      "SQLAlchemyResultadoDeCierreRepository"
     ],
     "t": "SQLAlchemyResultadoDeCierreRepository"
    },
    {
     "col": "salida",
     "d": "Adapter que implementa `SesionEnVivoDesempenoConsultaPort` leyendo el event store ajeno.",
     "file": "src/analytics/frameworks/adapters/sesion_en_vivo_desempeno_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process",
     "items": [
      "SesionEnVivoDesempenoConsultaPortInProcess"
     ],
     "t": "SesionEnVivoDesempenoConsultaPortInProcess"
    },
    {
     "col": "uc",
     "d": "Acceso de un docente a una comisión para configurar su cálculo (`US-MF-04c`).",
     "file": "src/analytics/use_cases/_acceso_a_comision.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases._acceso_a_comision",
     "items": [
      "AccesoAComision"
     ],
     "t": "_acceso_a_comision"
    },
    {
     "col": "uc",
     "d": "Lectura de lo que el resultado final necesita de una comisión cerrada (`US-MF-04b`, `ADR-038`).",
     "file": "src/analytics/use_cases/_datos_de_cierre.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases._datos_de_cierre",
     "items": [
      "LecturaDeCierre",
      "LectorDeDatosDeCierre"
     ],
     "t": "_datos_de_cierre"
    },
    {
     "col": "uc",
     "d": "Toma de la foto del resultado final: lee, calcula con la política vigente y la arma.",
     "file": "src/analytics/use_cases/_foto_de_cierre.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases._foto_de_cierre",
     "items": [
      "TomadorDeFoto"
     ],
     "t": "_foto_de_cierre"
    },
    {
     "col": "uc",
     "d": "Lectura del componente de período abierto de una comisión cerrada (`US-MF-04b`).",
     "file": "src/analytics/use_cases/_periodo_abierto_de_cierre.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases._periodo_abierto_de_cierre",
     "items": [
      "PeriodoAbiertoDeCierre",
      "LectorDePeriodoAbierto"
     ],
     "t": "_periodo_abierto_de_cierre"
    },
    {
     "col": "uc",
     "d": "Caso de uso: parámetros de cálculo vigentes de una comisión (`US-MF-04c`).",
     "file": "src/analytics/use_cases/consultar_parametros_de_calculo.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.consultar_parametros_de_calculo",
     "items": [
      "ConsultarParametrosDeCalculoUseCase"
     ],
     "t": "consultar_parametros_de_calculo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: reporte PDF del resultado final de una comisión cerrada (`US-MF-04b`, `ADR-037`).",
     "file": "src/analytics/use_cases/generar_reporte_de_cierre.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.generar_reporte_de_cierre",
     "items": [
      "ReporteDeCierre",
      "GenerarReporteDeCierreUseCase"
     ],
     "t": "generar_reporte_de_cierre"
    },
    {
     "col": "uc",
     "d": "Caso de uso: guardar los parámetros de cálculo de una comisión abierta (`US-MF-04c`).",
     "file": "src/analytics/use_cases/guardar_parametros_de_calculo.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.guardar_parametros_de_calculo",
     "items": [
      "GuardarParametrosDeCalculoUseCase"
     ],
     "t": "guardar_parametros_de_calculo"
    },
    {
     "col": "uc",
     "d": "Use Case de `ObtenerCompletitudPorActividadUseCase` (US-ADJ-47, RF-23).",
     "file": "src/analytics/use_cases/obtener_completitud_por_actividad.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.obtener_completitud_por_actividad",
     "items": [
      "CompletitudFila",
      "CompletitudResumen",
      "CompletitudPorActividad",
      "ObtenerCompletitudPorActividadUseCase"
     ],
     "t": "obtener_completitud_por_actividad"
    },
    {
     "col": "uc",
     "d": "Caso de uso: desempeño del Estudiante en una materia, detalle y acumulado (`US-4.1.2`).",
     "file": "src/analytics/use_cases/obtener_desempeno_estudiante.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.obtener_desempeno_estudiante",
     "items": [
      "EvaluacionDetalle",
      "ResumenDesempeno",
      "SesionEnVivoDetalle",
      "DesempenoEstudiante",
      "ObtenerDesempenoEstudianteUseCase"
     ],
     "t": "obtener_desempeno_estudiante"
    },
    {
     "col": "uc",
     "d": "Caso de uso: desempeño de todos los estudiantes de una Comisión (`US-ADJ-44`, RF-20).",
     "file": "src/analytics/use_cases/obtener_desempeno_por_comision.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.obtener_desempeno_por_comision",
     "items": [
      "DesempenoComisionFila",
      "ObtenerDesempenoPorComisionUseCase"
     ],
     "t": "obtener_desempeno_por_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: evolución temporal del % de aciertos promedio de una Comisión.",
     "file": "src/analytics/use_cases/obtener_evolucion_temporal_comision.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.obtener_evolucion_temporal_comision",
     "items": [
      "EvolucionTemporalComisionPunto",
      "ObtenerEvolucionTemporalComisionUseCase"
     ],
     "t": "obtener_evolucion_temporal_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: evolución temporal del % de aciertos de un estudiante (`US-ADJ-45`, RF-21).",
     "file": "src/analytics/use_cases/obtener_evolucion_temporal_estudiante.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.obtener_evolucion_temporal_estudiante",
     "items": [
      "EvolucionTemporalPunto",
      "ObtenerEvolucionTemporalEstudianteUseCase"
     ],
     "t": "obtener_evolucion_temporal_estudiante"
    },
    {
     "col": "uc",
     "d": "Caso de uso: ranking de preguntas más falladas de una materia (`US-ADJ-46`, RF-22).",
     "file": "src/analytics/use_cases/obtener_ranking_preguntas_falladas.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.obtener_ranking_preguntas_falladas",
     "items": [
      "RankingPreguntaFallada",
      "ObtenerRankingPreguntasFalladasUseCase"
     ],
     "t": "obtener_ranking_preguntas_falladas"
    },
    {
     "col": "uc",
     "d": "Caso de uso: resultado final de una comisión cerrada (`US-MF-04b`, `ADR-038`).",
     "file": "src/analytics/use_cases/obtener_resultado_de_cierre.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.obtener_resultado_de_cierre",
     "items": [
      "ObtenerResultadoDeCierreUseCase"
     ],
     "t": "obtener_resultado_de_cierre"
    },
    {
     "col": "uc",
     "d": "Caso de uso: tasa de error por unidad/tema de una materia, o de una comisión (`US-4.2.4`).",
     "file": "src/analytics/use_cases/obtener_tasa_error_por_tema.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.obtener_tasa_error_por_tema",
     "items": [
      "TasaErrorTema",
      "ObtenerTasaErrorPorTemaUseCase"
     ],
     "t": "obtener_tasa_error_por_tema"
    },
    {
     "col": "uc",
     "d": "Caso de uso: vista previa del resultado final de una comisión abierta (`US-MF-04c`).",
     "file": "src/analytics/use_cases/prever_resultado_de_cierre.py",
     "grupo": "Consultas",
     "id": "src.analytics.use_cases.prever_resultado_de_cierre",
     "items": [
      "PreverResultadoDeCierreUseCase"
     ],
     "t": "prever_resultado_de_cierre"
    }
   ],
   "nombre": "Analytics",
   "patron": "Solo lectura (lado de consulta de CQRS)",
   "resumen": "Desempeño, evolución, tasa de error y completitud, calculados al consultar.",
   "sin_dominio": true,
   "tipo": "Supporting",
   "veredictos": [
    [
     "Parcial",
     "Tiene los cuatro anillos y la dependencia apunta hacia adentro, pero el centro está vacío: entities solo tiene puertos y errores, y los cálculos viven en los casos de uso."
    ],
    [
     "No",
     "Se recorre como una pila de consulta, pero los casos de uso dependen de puertos y no de la capa de datos."
    ],
    [
     "No",
     "Lee los eventos de Actividad Evaluativa cuando se le consulta; no reacciona."
    ]
   ],
   "vista_doc": "13-componentes-analytics.md"
  },
  "banco_preguntas": {
   "adr": "ADR-001 (Clean Architecture por BC) · ADR-028 · ADR-030",
   "aristas": [
    [
     "actor:operador",
     "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "usa"
    ],
    [
     "actor:web",
     "src.banco_preguntas.frameworks.api.bancos_router",
     "usa"
    ],
    [
     "actor:web",
     "src.banco_preguntas.frameworks.api.importacion_router",
     "usa"
    ],
    [
     "actor:web",
     "src.banco_preguntas.frameworks.api.materias_router",
     "usa"
    ],
    [
     "actor:web",
     "src.banco_preguntas.frameworks.api.preguntas_router",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.importacion_preguntas",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.importacion_preguntas",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.importacion_preguntas",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.importacion_preguntas",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.metadatos_pregunta",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.metadatos_pregunta",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.ports.banco_repository_port",
     "src.banco_preguntas.entities.banco",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.ports.banco_repository_port",
     "src.banco_preguntas.frameworks.repositories.banco_repository",
     "implementa"
    ],
    [
     "src.banco_preguntas.entities.ports.comision_consulta_port",
     "src.banco_preguntas.frameworks.adapters.comision_consulta_port_in_process",
     "implementa"
    ],
    [
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "src.banco_preguntas.entities.materia",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "src.banco_preguntas.frameworks.repositories.materia_repository",
     "implementa"
    ],
    [
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "src.banco_preguntas.entities.resultado_paginado_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "implementa"
    ],
    [
     "src.banco_preguntas.entities.pregunta_plantilla",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.pregunta_plantilla",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.pregunta_plantilla",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.pregunta_plantilla",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.pregunta_plantilla",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.pregunta_plantilla",
     "src.banco_preguntas.entities.regla_de_respuesta",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.regla_de_respuesta",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.regla_de_respuesta",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.entities.resultado_paginado_preguntas",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.adapters.comision_consulta_port_in_process",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.bancos_router",
     "src.banco_preguntas.interface_adapters.controllers.bancos_controller",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.bancos_router",
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.importacion_router",
     "src.banco_preguntas.interface_adapters.controllers.importacion_controller",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.importacion_router",
     "src.banco_preguntas.interface_adapters.controllers.vista_previa_importacion_controller",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.importacion_router",
     "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.materias_router",
     "src.banco_preguntas.interface_adapters.controllers.materias_controller",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.materias_router",
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.preguntas_router",
     "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.preguntas_router",
     "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.api.preguntas_router",
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "src.banco_preguntas.frameworks.repositories.banco_repository",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "src.banco_preguntas.frameworks.repositories.materia_repository",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "src.banco_preguntas.interface_adapters.importadores.json_importador",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "src.banco_preguntas.interface_adapters.importadores.markdown_importador",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "src.banco_preguntas.use_cases.crear_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.banco_repository",
     "src.banco_preguntas.entities.banco",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.banco_repository",
     "tabla:banco",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.materia_repository",
     "src.banco_preguntas.entities.materia",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.materia_repository",
     "tabla:banco",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.materia_repository",
     "tabla:materia",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "src.banco_preguntas.entities.resultado_paginado_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "tabla:pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.bancos_controller",
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.bancos_controller",
     "src.banco_preguntas.use_cases.filtrar_banco",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.importacion_controller",
     "src.banco_preguntas.interface_adapters.controllers.lectura_importada",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.importacion_controller",
     "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.importacion_controller",
     "src.banco_preguntas.use_cases.importar_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.lectura_importada",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.lectura_importada",
     "src.banco_preguntas.entities.importacion_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.lectura_importada",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.lectura_importada",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.lectura_importada",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.materias_controller",
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.materias_controller",
     "src.banco_preguntas.use_cases.activar_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.materias_controller",
     "src.banco_preguntas.use_cases.crear_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.materias_controller",
     "src.banco_preguntas.use_cases.editar_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.materias_controller",
     "src.banco_preguntas.use_cases.eliminar_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.materias_controller",
     "src.banco_preguntas.use_cases.listar_materias",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "src.banco_preguntas.use_cases.editar_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "src.banco_preguntas.use_cases.eliminar_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.vista_previa_importacion_controller",
     "src.banco_preguntas.interface_adapters.controllers.lectura_importada",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.vista_previa_importacion_controller",
     "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.controllers.vista_previa_importacion_controller",
     "src.banco_preguntas.use_cases.previsualizar_importacion",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.json_importador",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.json_importador",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.json_importador",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.json_importador",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.json_importador",
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.markdown_importador",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.markdown_importador",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.markdown_importador",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.markdown_importador",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.importadores.markdown_importador",
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "src.banco_preguntas.entities.banco",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "src.banco_preguntas.entities.materia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "src.banco_preguntas.entities.resultado_paginado_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "src.banco_preguntas.entities.dificultad",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "src.banco_preguntas.entities.importacion_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "src.banco_preguntas.entities.importancia",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "usa"
    ],
    [
     "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "src.banco_preguntas.use_cases.importar_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.activar_materia",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.activar_materia",
     "src.banco_preguntas.entities.materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.activar_materia",
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "src.banco_preguntas.entities.ports.banco_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "src.banco_preguntas.use_cases.crear_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple",
     "src.banco_preguntas.entities.eventos",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple",
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso",
     "src.banco_preguntas.entities.eventos",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso",
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.crear_materia",
     "src.banco_preguntas.entities.banco",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.crear_materia",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.crear_materia",
     "src.banco_preguntas.entities.eventos",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.crear_materia",
     "src.banco_preguntas.entities.materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.crear_materia",
     "src.banco_preguntas.entities.ports.banco_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.crear_materia",
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_materia",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_materia",
     "src.banco_preguntas.entities.materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_materia",
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_pregunta",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_pregunta",
     "src.banco_preguntas.entities.eventos",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_pregunta",
     "src.banco_preguntas.entities.metadatos_pregunta",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_pregunta",
     "src.banco_preguntas.entities.opcion",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_pregunta",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_pregunta",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_pregunta",
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.editar_pregunta",
     "src.banco_preguntas.use_cases.verificar_pregunta_en_uso",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_materia",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_materia",
     "src.banco_preguntas.entities.materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_materia",
     "src.banco_preguntas.entities.ports.banco_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_materia",
     "src.banco_preguntas.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_materia",
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_materia",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_materia",
     "src.banco_preguntas.entities.ports.uso_de_materia_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_pregunta",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_pregunta",
     "src.banco_preguntas.entities.eventos",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_pregunta",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_pregunta",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_pregunta",
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.eliminar_pregunta",
     "src.banco_preguntas.use_cases.verificar_pregunta_en_uso",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.filtrar_banco",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.filtrar_banco",
     "src.banco_preguntas.entities.resultado_paginado_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.filtrar_banco",
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.importar_preguntas",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.importar_preguntas",
     "src.banco_preguntas.entities.importacion_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.importar_preguntas",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.importar_preguntas",
     "src.banco_preguntas.use_cases.previsualizar_importacion",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.importar_preguntas",
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.listar_materias",
     "src.banco_preguntas.entities.banco",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.listar_materias",
     "src.banco_preguntas.entities.materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.listar_materias",
     "src.banco_preguntas.entities.ports.banco_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.listar_materias",
     "src.banco_preguntas.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.listar_materias",
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.listar_materias",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.previsualizar_importacion",
     "src.banco_preguntas.entities.importacion_preguntas",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.previsualizar_importacion",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.previsualizar_importacion",
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "src.banco_preguntas.entities.banco",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "src.banco_preguntas.entities.ports.banco_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "src.banco_preguntas.entities.ports.comision_consulta_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "src.banco_preguntas.entities.ports.materia_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_pregunta_en_uso",
     "src.banco_preguntas.entities.errors",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_pregunta_en_uso",
     "src.banco_preguntas.entities.ports.banco_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_pregunta_en_uso",
     "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_pregunta_en_uso",
     "src.banco_preguntas.entities.ports.uso_de_preguntas_port",
     "usa"
    ],
    [
     "src.banco_preguntas.use_cases.verificar_pregunta_en_uso",
     "src.banco_preguntas.entities.pregunta_plantilla",
     "usa"
    ]
   ],
   "cadenas": [
    {
     "pasos": [
      {
       "capa": "fw",
       "t": "Router"
      },
      {
       "capa": "ia",
       "t": "Controller"
      },
      {
       "capa": "uc",
       "t": "Caso de uso"
      },
      {
       "capa": "ent",
       "t": "Entidad"
      },
      {
       "capa": "ent",
       "t": "Puerto"
      },
      {
       "capa": "fw",
       "t": "Repositorio"
      },
      {
       "capa": "ext",
       "t": "Tablas"
      }
     ],
     "rotulo": "Pedido"
    },
    {
     "pasos": [
      {
       "capa": "fw",
       "t": "CLI"
      },
      {
       "capa": "ia",
       "t": "Importador"
      },
      {
       "capa": "uc",
       "t": "cargar_datos_iniciales"
      },
      {
       "capa": "ent",
       "t": "Puerto"
      },
      {
       "capa": "fw",
       "t": "Repositorio"
      },
      {
       "capa": "ext",
       "t": "Tablas"
      }
     ],
     "rotulo": "Carga inicial"
    }
   ],
   "desviaciones": [],
   "grupos": {
    "dominio": [
     "Errores y eventos",
     "Entidades",
     "Reglas y valores"
    ],
    "puertos": [
     "Repositorios",
     "Hacia otros BC",
     "De shared/"
    ],
    "uc": [
     "Consultas",
     "Autorización",
     "Comandos"
    ]
   },
   "identificada": "Clean Architecture",
   "nodos": [
    {
     "col": "actores",
     "d": "La aplicación web que consume la API del BC.",
     "grupo": "Usuarios",
     "id": "actor:web",
     "items": [],
     "s": "HTTP con JWT",
     "t": "Frontend React"
    },
    {
     "col": "actores",
     "d": "Quien instala y opera el sistema.",
     "grupo": "Usuarios",
     "id": "actor:operador",
     "items": [],
     "s": "terminal",
     "t": "Operador"
    },
    {
     "col": "dominio",
     "d": "Banco de preguntas de una materia — 1:1 con `Materia` (INV-BP-01).",
     "file": "src/banco_preguntas/entities/banco.py",
     "grupo": "Entidades",
     "id": "src.banco_preguntas.entities.banco",
     "items": [
      "Banco"
     ],
     "t": "Banco"
    },
    {
     "col": "dominio",
     "d": "Nivel de dificultad de una pregunta — metadato de clasificación (RF-06).",
     "file": "src/banco_preguntas/entities/dificultad.py",
     "grupo": "Reglas y valores",
     "id": "src.banco_preguntas.entities.dificultad",
     "items": [
      "Dificultad"
     ],
     "t": "Dificultad"
    },
    {
     "col": "dominio",
     "d": "Nivel de importancia de una pregunta — metadato de clasificación (RF-06).",
     "file": "src/banco_preguntas/entities/importancia.py",
     "grupo": "Reglas y valores",
     "id": "src.banco_preguntas.entities.importancia",
     "items": [
      "Importancia"
     ],
     "t": "Importancia"
    },
    {
     "col": "dominio",
     "d": "Materia de la que se cargan preguntas — precondición del resto del BC (US-2.1.1).",
     "file": "src/banco_preguntas/entities/materia.py",
     "grupo": "Entidades",
     "id": "src.banco_preguntas.entities.materia",
     "items": [
      "Materia"
     ],
     "t": "Materia"
    },
    {
     "col": "dominio",
     "d": "Value Object que agrupa los metadatos de clasificación de una pregunta (RF-06).",
     "file": "src/banco_preguntas/entities/metadatos_pregunta.py",
     "grupo": "Reglas y valores",
     "id": "src.banco_preguntas.entities.metadatos_pregunta",
     "items": [
      "MetadatosPregunta"
     ],
     "t": "MetadatosPregunta"
    },
    {
     "col": "dominio",
     "d": "Opción de una pregunta de opción múltiple.",
     "file": "src/banco_preguntas/entities/opcion.py",
     "grupo": "Reglas y valores",
     "id": "src.banco_preguntas.entities.opcion",
     "items": [
      "Opcion"
     ],
     "t": "Opcion"
    },
    {
     "col": "dominio",
     "d": "Resultado de una consulta de preguntas, paginada o no (US-ADJ-03).",
     "file": "src/banco_preguntas/entities/resultado_paginado_preguntas.py",
     "grupo": "Reglas y valores",
     "id": "src.banco_preguntas.entities.resultado_paginado_preguntas",
     "items": [
      "ResultadoPaginadoPreguntas"
     ],
     "t": "ResultadoPaginadoPreguntas"
    },
    {
     "col": "dominio",
     "d": "Errores de dominio del BC Banco de Preguntas.",
     "file": "src/banco_preguntas/entities/errors.py",
     "grupo": "Errores y eventos",
     "id": "src.banco_preguntas.entities.errors",
     "items": [
      "MateriaYaExiste",
      "MateriaNoExiste",
      "BancoNoExiste",
      "MateriaNoAutorizada",
      "OpcionesInvalidas",
      "RespuestaCorrectaFaltante",
      "PreguntaNoExiste",
      "PreguntaInactiva",
      "PreguntaEnUso",
      "PreguntaYaEliminada",
      "FormaDeRespuestaInvalida",
      "ImportacionInvalida",
      "MateriaDeshabilitada"
     ],
     "t": "errors"
    },
    {
     "col": "dominio",
     "d": "Eventos de dominio emitidos por el BC Banco de Preguntas.",
     "file": "src/banco_preguntas/entities/eventos.py",
     "grupo": "Errores y eventos",
     "id": "src.banco_preguntas.entities.eventos",
     "items": [
      "MateriaCreada",
      "BancoCreado",
      "PreguntaCargada",
      "PreguntaEditada",
      "PreguntaEliminada"
     ],
     "t": "eventos"
    },
    {
     "col": "dominio",
     "d": "Análisis de un archivo de preguntas a importar (`US-MF-01`, `ADR-036`).",
     "file": "src/banco_preguntas/entities/importacion_preguntas.py",
     "grupo": "Reglas y valores",
     "id": "src.banco_preguntas.entities.importacion_preguntas",
     "items": [
      "ErrorDePregunta",
      "PreguntaPorImportar",
      "LecturaDePregunta",
      "Duplicada",
      "AnalisisDeImportacion"
     ],
     "t": "importacion_preguntas"
    },
    {
     "col": "dominio",
     "d": "Plantillas de pregunta del banco — un aggregate distinto por tipo concreto.",
     "file": "src/banco_preguntas/entities/pregunta_plantilla.py",
     "grupo": "Entidades",
     "id": "src.banco_preguntas.entities.pregunta_plantilla",
     "items": [
      "PreguntaPlantillaVerdaderoFalso",
      "PreguntaPlantillaOpcionMultiple"
     ],
     "t": "pregunta_plantilla"
    },
    {
     "col": "dominio",
     "d": "Cómo se responde cada tipo de pregunta (`US-12.3.3`, `DM-05`).",
     "file": "src/banco_preguntas/entities/regla_de_respuesta.py",
     "grupo": "Reglas y valores",
     "id": "src.banco_preguntas.entities.regla_de_respuesta",
     "items": [
      "ReglaVerdaderoFalso",
      "ReglaOpcionMultiple"
     ],
     "t": "regla_de_respuesta"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de operaciones de consulta sobre bancos.",
     "file": "src/banco_preguntas/frameworks/api/bancos_router.py",
     "grupo": "Routers",
     "id": "src.banco_preguntas.frameworks.api.bancos_router",
     "items": [
      "GET /bancos/{banco_id}/preguntas"
     ],
     "t": "bancos_router"
    },
    {
     "col": "entrada",
     "d": "Comando operativo: carga materias y preguntas desde archivos JSON o Markdown (`US-8.7.1`).",
     "file": "src/banco_preguntas/frameworks/cli/cargar_datos_iniciales.py",
     "grupo": "Línea de comandos",
     "id": "src.banco_preguntas.frameworks.cli.cargar_datos_iniciales",
     "items": [],
     "t": "cargar_datos_iniciales"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de la importación de preguntas desde JSON (`US-MF-01`).",
     "file": "src/banco_preguntas/frameworks/api/importacion_router.py",
     "grupo": "Routers",
     "id": "src.banco_preguntas.frameworks.api.importacion_router",
     "items": [
      "POST /preguntas/importacion/vista-previa",
      "POST /preguntas/importacion"
     ],
     "t": "importacion_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de operaciones sobre materias.",
     "file": "src/banco_preguntas/frameworks/api/materias_router.py",
     "grupo": "Routers",
     "id": "src.banco_preguntas.frameworks.api.materias_router",
     "items": [
      "POST /materias",
      "PATCH /materias/{materia_id}",
      "DELETE /materias/{materia_id}",
      "GET /materias",
      "POST /materias/{materia_id}/activar"
     ],
     "t": "materias_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de operaciones sobre preguntas.",
     "file": "src/banco_preguntas/frameworks/api/preguntas_router.py",
     "grupo": "Routers",
     "id": "src.banco_preguntas.frameworks.api.preguntas_router",
     "items": [
      "POST /preguntas/opcion-multiple",
      "POST /preguntas/verdadero-falso",
      "PUT /preguntas/{pregunta_id}",
      "DELETE /preguntas/{pregunta_id}"
     ],
     "t": "preguntas_router"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:identidad:codigo",
     "items": [
      "ComisionesDeIdentidad"
     ],
     "s": "código interno",
     "t": "BC Identidad"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/banco_preguntas/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:banco",
     "items": [],
     "s": "BancoModel",
     "t": "banco"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/banco_preguntas/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:materia",
     "items": [],
     "s": "MateriaModel",
     "t": "materia"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/banco_preguntas/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:pregunta_plantilla",
     "items": [],
     "s": "PreguntaPlantillaModel",
     "t": "pregunta_plantilla"
    },
    {
     "col": "ia",
     "d": "Controller de la API para operaciones de consulta sobre bancos.",
     "file": "src/banco_preguntas/interface_adapters/controllers/bancos_controller.py",
     "grupo": "Controllers",
     "id": "src.banco_preguntas.interface_adapters.controllers.bancos_controller",
     "items": [
      "BancosController"
     ],
     "t": "BancosController"
    },
    {
     "col": "ia",
     "d": "Controller del comando: importar preguntas desde un archivo (`US-MF-01`).",
     "file": "src/banco_preguntas/interface_adapters/controllers/importacion_controller.py",
     "grupo": "Controllers",
     "id": "src.banco_preguntas.interface_adapters.controllers.importacion_controller",
     "items": [
      "ImportacionController"
     ],
     "t": "ImportacionController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para operaciones sobre materias.",
     "file": "src/banco_preguntas/interface_adapters/controllers/materias_controller.py",
     "grupo": "Controllers",
     "id": "src.banco_preguntas.interface_adapters.controllers.materias_controller",
     "items": [
      "MateriasController"
     ],
     "t": "MateriasController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para cargar preguntas (editar y dar de baja: otro controller).",
     "file": "src/banco_preguntas/interface_adapters/controllers/preguntas_controller.py",
     "grupo": "Controllers",
     "id": "src.banco_preguntas.interface_adapters.controllers.preguntas_controller",
     "items": [
      "PreguntasController"
     ],
     "t": "PreguntasController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para la edición y la baja de preguntas.",
     "file": "src/banco_preguntas/interface_adapters/controllers/preguntas_edicion_controller.py",
     "grupo": "Controllers",
     "id": "src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller",
     "items": [
      "PreguntasEdicionController"
     ],
     "t": "PreguntasEdicionController"
    },
    {
     "col": "ia",
     "d": "Controller de la consulta: vista previa de una importación (`US-MF-01`).",
     "file": "src/banco_preguntas/interface_adapters/controllers/vista_previa_importacion_controller.py",
     "grupo": "Controllers",
     "id": "src.banco_preguntas.interface_adapters.controllers.vista_previa_importacion_controller",
     "items": [
      "VistaPreviaImportacionController"
     ],
     "t": "VistaPreviaImportacionController"
    },
    {
     "col": "ia",
     "d": "Presenters de Banco de Preguntas (`ADR-031`): entidades -> tipos de salida de la API.",
     "file": "src/banco_preguntas/interface_adapters/presenters/banco_presenter.py",
     "grupo": "Presenters",
     "id": "src.banco_preguntas.interface_adapters.presenters.banco_presenter",
     "items": [
      "MateriaSalida",
      "MateriaBasicaSalida",
      "MateriaListItemSalida",
      "OpcionSalida",
      "PreguntaOpcionMultipleSalida",
      "PreguntaVerdaderoFalsoSalida",
      "PreguntasPaginadasSalida"
     ],
     "t": "banco_presenter"
    },
    {
     "col": "ia",
     "d": "Presenter de la importación de preguntas (`US-MF-01`, `ADR-031`).",
     "file": "src/banco_preguntas/interface_adapters/presenters/importacion_presenter.py",
     "grupo": "Presenters",
     "id": "src.banco_preguntas.interface_adapters.presenters.importacion_presenter",
     "items": [
      "RechazoSalida",
      "ErrorImportacionSalida",
      "PreguntaPrevisualizadaSalida",
      "DuplicadaSalida",
      "ParNuevoSalida",
      "VistaPreviaSalida",
      "ImportacionSalida"
     ],
     "t": "importacion_presenter"
    },
    {
     "col": "ia",
     "d": "Lee un archivo JSON de materia y preguntas (`US-8.7.1`).",
     "file": "src/banco_preguntas/interface_adapters/importadores/json_importador.py",
     "grupo": "Importadores",
     "id": "src.banco_preguntas.interface_adapters.importadores.json_importador",
     "items": [],
     "t": "json_importador"
    },
    {
     "col": "ia",
     "d": "Datos de entrada de la importación, en primitivos, y su paso al dominio (`US-MF-01`).",
     "file": "src/banco_preguntas/interface_adapters/controllers/lectura_importada.py",
     "grupo": "Controllers",
     "id": "src.banco_preguntas.interface_adapters.controllers.lectura_importada",
     "items": [
      "DatosLeidos",
      "PreguntaLeida",
      "ArchivoLeido"
     ],
     "t": "lectura_importada"
    },
    {
     "col": "ia",
     "d": "Lee un cuestionario Markdown de opción múltiple (`US-8.7.1`).",
     "file": "src/banco_preguntas/interface_adapters/importadores/markdown_importador.py",
     "grupo": "Importadores",
     "id": "src.banco_preguntas.interface_adapters.importadores.markdown_importador",
     "items": [],
     "t": "markdown_importador"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia de `Banco`, implementado en interface_adapters/frameworks.",
     "file": "src/banco_preguntas/entities/ports/banco_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.banco_preguntas.entities.ports.banco_repository_port",
     "items": [
      "BancoRepositoryPort"
     ],
     "t": "BancoRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de `Comision`, dueña de BC Identidad.",
     "file": "src/banco_preguntas/entities/ports/comision_consulta_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.banco_preguntas.entities.ports.comision_consulta_port",
     "items": [
      "ComisionConsultaPort"
     ],
     "t": "ComisionConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia de `Materia`, implementado en interface_adapters/frameworks.",
     "file": "src/banco_preguntas/entities/ports/materia_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.banco_preguntas.entities.ports.materia_repository_port",
     "items": [
      "MateriaRepositoryPort"
     ],
     "t": "MateriaRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia de plantillas de pregunta, implementado en frameworks.",
     "file": "src/banco_preguntas/entities/ports/pregunta_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.banco_preguntas.entities.ports.pregunta_repository_port",
     "items": [
      "PreguntaRepositoryPort"
     ],
     "t": "PreguntaRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto con el que Banco averigua si una materia tiene trabajos prácticos (`ADR-044` §6).",
     "file": "src/banco_preguntas/entities/ports/uso_de_materia_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.banco_preguntas.entities.ports.uso_de_materia_port",
     "items": [
      "UsoDeMateriaPort"
     ],
     "t": "UsoDeMateriaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto con el que Banco de Preguntas averigua qué usa sus preguntas (`US-RT-01`).",
     "file": "src/banco_preguntas/entities/ports/uso_de_preguntas_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.banco_preguntas.entities.ports.uso_de_preguntas_port",
     "items": [
      "ActividadQueSortea",
      "SesionEnVivoSinTerminar",
      "UsoDePreguntasPort"
     ],
     "t": "UsoDePreguntasPort"
    },
    {
     "col": "salida",
     "d": "Adaptador de `ComisionConsultaPort` — llamada in-process a BC Identidad.",
     "file": "src/banco_preguntas/frameworks/adapters/comision_consulta_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.banco_preguntas.frameworks.adapters.comision_consulta_port_in_process",
     "items": [
      "ComisionConsultaPortInProcess"
     ],
     "t": "ComisionConsultaPortInProcess"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `BancoRepositoryPort`.",
     "file": "src/banco_preguntas/frameworks/repositories/banco_repository.py",
     "grupo": "Repositorios",
     "id": "src.banco_preguntas.frameworks.repositories.banco_repository",
     "items": [
      "SQLAlchemyBancoRepository"
     ],
     "t": "SQLAlchemyBancoRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `MateriaRepositoryPort`.",
     "file": "src/banco_preguntas/frameworks/repositories/materia_repository.py",
     "grupo": "Repositorios",
     "id": "src.banco_preguntas.frameworks.repositories.materia_repository",
     "items": [
      "SQLAlchemyMateriaRepository"
     ],
     "t": "SQLAlchemyMateriaRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `PreguntaRepositoryPort`.",
     "file": "src/banco_preguntas/frameworks/repositories/pregunta_repository.py",
     "grupo": "Repositorios",
     "id": "src.banco_preguntas.frameworks.repositories.pregunta_repository",
     "items": [
      "SQLAlchemyPreguntaRepository"
     ],
     "t": "SQLAlchemyPreguntaRepository"
    },
    {
     "col": "uc",
     "d": "Caso de uso: reactivar una materia previamente deshabilitada.",
     "file": "src/banco_preguntas/use_cases/activar_materia.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.activar_materia",
     "items": [
      "ActivarMateriaUseCase"
     ],
     "t": "activar_materia"
    },
    {
     "col": "uc",
     "d": "Caso de uso: carga de una materia y sus preguntas desde un archivo ya leído (`US-8.7.1`).",
     "file": "src/banco_preguntas/use_cases/cargar_datos_iniciales.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.cargar_datos_iniciales",
     "items": [
      "ArchivoInvalido",
      "PreguntaACargar",
      "ArchivoDeDatos",
      "ResultadoCarga",
      "CargarDatosInicialesUseCase"
     ],
     "t": "cargar_datos_iniciales"
    },
    {
     "col": "uc",
     "d": "Caso de uso: carga de una pregunta de opción múltiple en el banco de una materia.",
     "file": "src/banco_preguntas/use_cases/cargar_pregunta_opcion_multiple.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple",
     "items": [
      "CargarPreguntaOpcionMultipleUseCase"
     ],
     "t": "cargar_pregunta_opcion_multiple"
    },
    {
     "col": "uc",
     "d": "Caso de uso: carga de una pregunta Verdadero/Falso en el banco de una materia.",
     "file": "src/banco_preguntas/use_cases/cargar_pregunta_verdadero_falso.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso",
     "items": [
      "CargarPreguntaVerdaderoFalsoUseCase"
     ],
     "t": "cargar_pregunta_verdadero_falso"
    },
    {
     "col": "uc",
     "d": "Caso de uso: alta de una materia y su banco de preguntas asociado.",
     "file": "src/banco_preguntas/use_cases/crear_materia.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.crear_materia",
     "items": [
      "CrearMateriaUseCase"
     ],
     "t": "crear_materia"
    },
    {
     "col": "uc",
     "d": "Caso de uso: corrección del nombre de una materia existente.",
     "file": "src/banco_preguntas/use_cases/editar_materia.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.editar_materia",
     "items": [
      "EditarMateriaUseCase"
     ],
     "t": "editar_materia"
    },
    {
     "col": "uc",
     "d": "Caso de uso: edición de una pregunta existente del banco.",
     "file": "src/banco_preguntas/use_cases/editar_pregunta.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.editar_pregunta",
     "items": [
      "EditarPreguntaUseCase"
     ],
     "t": "editar_pregunta"
    },
    {
     "col": "uc",
     "d": "Caso de uso: baja de una materia — física si no tiene datos asociados, lógica si tiene.",
     "file": "src/banco_preguntas/use_cases/eliminar_materia.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.eliminar_materia",
     "items": [
      "EliminarMateriaUseCase"
     ],
     "t": "eliminar_materia"
    },
    {
     "col": "uc",
     "d": "Caso de uso: eliminación (baja lógica) de una pregunta existente del banco.",
     "file": "src/banco_preguntas/use_cases/eliminar_pregunta.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.eliminar_pregunta",
     "items": [
      "EliminarPreguntaUseCase"
     ],
     "t": "eliminar_pregunta"
    },
    {
     "col": "uc",
     "d": "Caso de uso: filtrado del banco de preguntas de una materia por metadatos.",
     "file": "src/banco_preguntas/use_cases/filtrar_banco.py",
     "grupo": "Consultas",
     "id": "src.banco_preguntas.use_cases.filtrar_banco",
     "items": [
      "FiltrarBancoUseCase"
     ],
     "t": "filtrar_banco"
    },
    {
     "col": "uc",
     "d": "Caso de uso: importación de preguntas al banco (`US-MF-01`).",
     "file": "src/banco_preguntas/use_cases/importar_preguntas.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.importar_preguntas",
     "items": [
      "ResultadoImportacion",
      "ImportarPreguntasUseCase"
     ],
     "t": "importar_preguntas"
    },
    {
     "col": "uc",
     "d": "Caso de uso: listado de materias con la cantidad de preguntas activas de cada una.",
     "file": "src/banco_preguntas/use_cases/listar_materias.py",
     "grupo": "Consultas",
     "id": "src.banco_preguntas.use_cases.listar_materias",
     "items": [
      "ListarMateriasUseCase"
     ],
     "t": "listar_materias"
    },
    {
     "col": "uc",
     "d": "Caso de uso: vista previa de una importación de preguntas (`US-MF-01`).",
     "file": "src/banco_preguntas/use_cases/previsualizar_importacion.py",
     "grupo": "Comandos",
     "id": "src.banco_preguntas.use_cases.previsualizar_importacion",
     "items": [
      "PrevisualizarImportacionUseCase"
     ],
     "t": "previsualizar_importacion"
    },
    {
     "col": "uc",
     "d": "Servicio compartido de autorización por materia (`US-ADJ-57`, `US-RT-10`).",
     "file": "src/banco_preguntas/use_cases/verificar_autorizacion_materia.py",
     "grupo": "Autorización",
     "id": "src.banco_preguntas.use_cases.verificar_autorizacion_materia",
     "items": [
      "VerificarAutorizacionMateriaService"
     ],
     "t": "verificar_autorizacion_materia"
    },
    {
     "col": "uc",
     "d": "Servicio: una pregunta que una actividad o sesión necesita no sale de su conjunto (`US-RT-01`).",
     "file": "src/banco_preguntas/use_cases/verificar_pregunta_en_uso.py",
     "grupo": "Autorización",
     "id": "src.banco_preguntas.use_cases.verificar_pregunta_en_uso",
     "items": [
      "VerificarPreguntaEnUsoService"
     ],
     "t": "verificar_pregunta_en_uso"
    }
   ],
   "nombre": "Banco de Preguntas",
   "patron": "Estado + repositorios",
   "resumen": "Materias, un banco por materia y preguntas tipificadas con sus metadatos.",
   "tipo": "Supporting",
   "veredictos": [
    [
     "Sí",
     "Cuatro capas completas, con dos entradas: HTTP y línea de comandos."
    ],
    [
     "No",
     "Hay capas, pero la persistencia no está debajo del dominio: el dominio define puertos y frameworks los implementa (inversión de dependencia)."
    ],
    [
     "No",
     "Define eventos de dominio, pero no se guardan ni se consumen."
    ]
   ],
   "vista_doc": "11-componentes-banco-preguntas.md"
  },
  "identidad": {
   "adr": "ADR-001 (Clean Architecture por BC) · ADR-019 · ADR-028 · ADR-030",
   "aristas": [
    [
     "actor:operador",
     "src.identidad.frameworks.cli.bootstrap_administrador",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.auth_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.autoregistro_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.baja_de_estudiante_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.cambio_de_inscripcion_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.comision_cierre_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.comisiones_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.cuentas_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.estudiante_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.inscripcion_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.inscripciones_de_cuenta_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.materias_comisiones_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.perfil_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.recuperacion_password_router",
     "usa"
    ],
    [
     "actor:web",
     "src.identidad.frameworks.api.usuarios_router",
     "usa"
    ],
    [
     "src.identidad.entities.bloqueo_cuenta",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.entities.comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.entities.comision_con_nombres",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.entities.email",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.entities.errors",
     "src.identidad.entities.conflicto_de_apertura",
     "usa"
    ],
    [
     "src.identidad.entities.errors",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.entities.inscripcion",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.entities.ports.canal_recuperacion_port",
     "src.identidad.frameworks.adapters.canal_recuperacion_port_in_process",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.comision_query_port",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.entities.ports.comision_query_port",
     "src.identidad.frameworks.repositories.comision_query_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.comision_repository_port",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.entities.ports.comision_repository_port",
     "src.identidad.frameworks.repositories.comision_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.comisiones_abiertas_port",
     "src.identidad.frameworks.repositories.comisiones_abiertas_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.conflicto_de_apertura_port",
     "src.identidad.entities.conflicto_de_apertura",
     "usa"
    ],
    [
     "src.identidad.entities.ports.conflicto_de_apertura_port",
     "src.identidad.frameworks.repositories.conflicto_de_apertura_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.cuenta_query_port",
     "src.identidad.entities.resultado_paginado_cuentas",
     "usa"
    ],
    [
     "src.identidad.entities.ports.cuenta_query_port",
     "src.identidad.frameworks.repositories.cuenta_query_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.cursadas_anteriores_port",
     "src.identidad.frameworks.repositories.cursadas_anteriores_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.inscripcion_repository_port",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.entities.ports.inscripcion_repository_port",
     "src.identidad.frameworks.repositories.inscripcion_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.nombre_usuario_query_port",
     "src.identidad.frameworks.repositories.nombre_usuario_query_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.password_hasher_port",
     "src.identidad.frameworks.security.password_hasher",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.token_recuperacion_password_repository_port",
     "src.identidad.entities.token_recuperacion_password",
     "usa"
    ],
    [
     "src.identidad.entities.ports.token_recuperacion_password_repository_port",
     "src.identidad.frameworks.repositories.token_recuperacion_password_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.ports.usuario_repository_port",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.entities.ports.usuario_repository_port",
     "src.identidad.frameworks.repositories.usuario_repository",
     "implementa"
    ],
    [
     "src.identidad.entities.resultado_paginado_cuentas",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.entities.token_recuperacion_password",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.entities.usuario",
     "src.identidad.entities.email",
     "usa"
    ],
    [
     "src.identidad.entities.usuario",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.frameworks.adapters.canal_recuperacion_port_in_process",
     "externo:notificaciones:codigo",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.auth_router",
     "src.identidad.interface_adapters.controllers.auth_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.auth_router",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.autoregistro_router",
     "src.identidad.interface_adapters.controllers.autoregistro_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.autoregistro_router",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.baja_de_estudiante_router",
     "src.identidad.interface_adapters.controllers.baja_de_estudiante_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.cambio_de_inscripcion_router",
     "src.identidad.interface_adapters.controllers.cambio_de_inscripcion_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.cambio_de_inscripcion_router",
     "src.identidad.interface_adapters.presenters.inscripcion_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.comision_cierre_router",
     "src.identidad.interface_adapters.controllers.comision_cierre_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.comision_cierre_router",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.comisiones_router",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.comisiones_router",
     "src.identidad.interface_adapters.controllers.comisiones_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.comisiones_router",
     "src.identidad.interface_adapters.controllers.comisiones_query_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.comisiones_router",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.cuentas_router",
     "src.identidad.interface_adapters.controllers.cuentas_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.cuentas_router",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.estudiante_router",
     "src.identidad.interface_adapters.controllers.estudiante_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.estudiante_router",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.inscripcion_router",
     "src.identidad.interface_adapters.controllers.inscripcion_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.inscripcion_router",
     "src.identidad.interface_adapters.presenters.inscripcion_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.inscripciones_de_cuenta_router",
     "src.identidad.interface_adapters.controllers.inscripciones_de_cuenta_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.inscripciones_de_cuenta_router",
     "src.identidad.interface_adapters.presenters.inscripcion_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.materias_comisiones_router",
     "src.identidad.interface_adapters.controllers.comisiones_query_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.materias_comisiones_router",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.perfil_router",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.perfil_router",
     "src.identidad.interface_adapters.controllers.perfil_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.recuperacion_password_router",
     "src.identidad.interface_adapters.controllers.recuperacion_password_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.usuarios_router",
     "src.identidad.interface_adapters.controllers.usuarios_controller",
     "usa"
    ],
    [
     "src.identidad.frameworks.api.usuarios_router",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.frameworks.cli.bootstrap_administrador",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.frameworks.cli.bootstrap_administrador",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.frameworks.cli.bootstrap_administrador",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.frameworks.cli.bootstrap_administrador",
     "src.identidad.frameworks.repositories.usuario_repository",
     "usa"
    ],
    [
     "src.identidad.frameworks.cli.bootstrap_administrador",
     "src.identidad.frameworks.security.password_hasher",
     "usa"
    ],
    [
     "src.identidad.frameworks.cli.bootstrap_administrador",
     "src.identidad.use_cases.bootstrap_administrador",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comision_query_repository",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comision_query_repository",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comision_query_repository",
     "tabla:comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comision_query_repository",
     "tabla:inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comision_query_repository",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comision_repository",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comision_repository",
     "tabla:comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comision_repository",
     "tabla:docente",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comisiones_abiertas_repository",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comisiones_abiertas_repository",
     "tabla:comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comisiones_abiertas_repository",
     "tabla:inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.comisiones_abiertas_repository",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.conflicto_de_apertura_repository",
     "src.identidad.entities.conflicto_de_apertura",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.conflicto_de_apertura_repository",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.conflicto_de_apertura_repository",
     "tabla:comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.conflicto_de_apertura_repository",
     "tabla:estudiante",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.conflicto_de_apertura_repository",
     "tabla:inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.conflicto_de_apertura_repository",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cuenta_activa_query_repository",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cuenta_query_repository",
     "src.identidad.entities.resultado_paginado_cuentas",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cuenta_query_repository",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cuenta_query_repository",
     "src.identidad.frameworks.repositories.usuario_repository",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cuenta_query_repository",
     "tabla:administrador",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cuenta_query_repository",
     "tabla:docente",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cuenta_query_repository",
     "tabla:estudiante",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cuenta_query_repository",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cursadas_anteriores_repository",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cursadas_anteriores_repository",
     "tabla:comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cursadas_anteriores_repository",
     "tabla:inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.cursadas_anteriores_repository",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.email_unico",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripcion_repository",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripcion_repository",
     "src.identidad.frameworks.repositories.inscripciones_query",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripcion_repository",
     "tabla:comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripcion_repository",
     "tabla:estudiante",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripcion_repository",
     "tabla:inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripciones_query",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripciones_query",
     "tabla:comision",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripciones_query",
     "tabla:inscripcion",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.inscripciones_query",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.nombre_usuario_query_repository",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.token_recuperacion_password_repository",
     "src.identidad.entities.token_recuperacion_password",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.token_recuperacion_password_repository",
     "tabla:token_recuperacion_password",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.usuario_repository",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.usuario_repository",
     "src.identidad.frameworks.repositories.email_unico",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.usuario_repository",
     "src.identidad.frameworks.repositories.inscripcion_repository",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.usuario_repository",
     "tabla:administrador",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.usuario_repository",
     "tabla:docente",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.usuario_repository",
     "tabla:estudiante",
     "usa"
    ],
    [
     "src.identidad.frameworks.repositories.usuario_repository",
     "tabla:usuario",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.auth_controller",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.auth_controller",
     "src.identidad.use_cases.iniciar_sesion",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.autoregistro_controller",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.autoregistro_controller",
     "src.identidad.use_cases.autoregistrar_docente",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.autoregistro_controller",
     "src.identidad.use_cases.autoregistrar_estudiante",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.baja_de_estudiante_controller",
     "src.identidad.use_cases.dar_de_baja_estudiante",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cambio_de_inscripcion_controller",
     "src.identidad.interface_adapters.presenters.inscripcion_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cambio_de_inscripcion_controller",
     "src.identidad.use_cases.cambiar_de_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cambio_de_inscripcion_controller",
     "src.identidad.use_cases.dejar_la_materia",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comision_cierre_controller",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comision_cierre_controller",
     "src.identidad.use_cases.cerrar_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comision_cierre_controller",
     "src.identidad.use_cases.reabrir_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_controller",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_controller",
     "src.identidad.use_cases.activar_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_controller",
     "src.identidad.use_cases.asignar_docente_a_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_controller",
     "src.identidad.use_cases.crear_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_controller",
     "src.identidad.use_cases.editar_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_controller",
     "src.identidad.use_cases.eliminar_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_query_controller",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_query_controller",
     "src.identidad.use_cases.listar_comisiones_de_materia",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_query_controller",
     "src.identidad.use_cases.listar_estudiantes_de_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.comisiones_query_controller",
     "src.identidad.use_cases.obtener_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cuentas_controller",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cuentas_controller",
     "src.identidad.use_cases.activar_cuenta",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cuentas_controller",
     "src.identidad.use_cases.editar_cuenta",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cuentas_controller",
     "src.identidad.use_cases.eliminar_cuenta",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cuentas_controller",
     "src.identidad.use_cases.listar_cuentas",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cuentas_controller",
     "src.identidad.use_cases.obtener_cuenta",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.cuentas_controller",
     "src.identidad.use_cases.resetear_password",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.estudiante_controller",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.estudiante_controller",
     "src.identidad.use_cases.listar_materias_del_estudiante",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.inscripcion_controller",
     "src.identidad.interface_adapters.presenters.inscripcion_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.inscripcion_controller",
     "src.identidad.use_cases.anotarse_en_comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.inscripcion_controller",
     "src.identidad.use_cases.listar_comisiones_para_estudiante",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.inscripciones_de_cuenta_controller",
     "src.identidad.interface_adapters.presenters.inscripcion_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.inscripciones_de_cuenta_controller",
     "src.identidad.use_cases.cambiar_por_administrador",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.inscripciones_de_cuenta_controller",
     "src.identidad.use_cases.inscribir_por_administrador",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.inscripciones_de_cuenta_controller",
     "src.identidad.use_cases.listar_comisiones_de_cuenta",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.perfil_controller",
     "src.identidad.use_cases.cambiar_password",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.recuperacion_password_controller",
     "src.identidad.use_cases.confirmar_nueva_password",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.recuperacion_password_controller",
     "src.identidad.use_cases.solicitar_recuperacion_password",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.usuarios_controller",
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.controllers.usuarios_controller",
     "src.identidad.use_cases.crear_usuario",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "src.identidad.entities.comision_con_nombres",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "src.identidad.entities.ports.comision_query_port",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "src.identidad.entities.resultado_paginado_cuentas",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.presenters.identidad_presenter",
     "src.identidad.use_cases.listar_materias_del_estudiante",
     "usa"
    ],
    [
     "src.identidad.interface_adapters.presenters.inscripcion_presenter",
     "src.identidad.use_cases.listar_comisiones_para_estudiante",
     "usa"
    ],
    [
     "src.identidad.use_cases._comision_ofrecida",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases._comision_ofrecida",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases._comision_ofrecida",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases._comision_ofrecida",
     "src.identidad.entities.ports.materia_port",
     "usa"
    ],
    [
     "src.identidad.use_cases._conflicto_de_apertura",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases._conflicto_de_apertura",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases._conflicto_de_apertura",
     "src.identidad.entities.ports.conflicto_de_apertura_port",
     "usa"
    ],
    [
     "src.identidad.use_cases._cuenta_de_estudiante",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases._cuenta_de_estudiante",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases._cuenta_de_estudiante",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases._nombres_de_cierre",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases._nombres_de_cierre",
     "src.identidad.entities.comision_con_nombres",
     "usa"
    ],
    [
     "src.identidad.use_cases._nombres_de_cierre",
     "src.identidad.entities.ports.nombre_usuario_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases._reglas_de_baja",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases._reglas_de_baja",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases._reglas_de_baja",
     "src.identidad.entities.ports.evaluacion_consulta_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.activar_comision",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.activar_comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.activar_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.activar_comision",
     "src.identidad.entities.ports.conflicto_de_apertura_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.activar_comision",
     "src.identidad.use_cases._conflicto_de_apertura",
     "usa"
    ],
    [
     "src.identidad.use_cases.activar_cuenta",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.activar_cuenta",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.activar_cuenta",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.anotarse_en_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.anotarse_en_comision",
     "src.identidad.entities.ports.materia_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.anotarse_en_comision",
     "src.identidad.use_cases._comision_ofrecida",
     "usa"
    ],
    [
     "src.identidad.use_cases.anotarse_en_comision",
     "src.identidad.use_cases.inscribir",
     "usa"
    ],
    [
     "src.identidad.use_cases.asignar_docente_a_comision",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.asignar_docente_a_comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.asignar_docente_a_comision",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.asignar_docente_a_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.asignar_docente_a_comision",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.asignar_docente_a_comision",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_docente",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_docente",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_docente",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_docente",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_docente",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_estudiante",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_estudiante",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_estudiante",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_estudiante",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.autoregistrar_estudiante",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.autorizacion_comision",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.autorizacion_comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.autorizacion_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.bootstrap_administrador",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.bootstrap_administrador",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.bootstrap_administrador",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.bootstrap_administrador",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.bootstrap_administrador",
     "src.identidad.use_cases.crear_usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_de_comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_de_comision",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_de_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_de_comision",
     "src.identidad.entities.ports.evaluacion_consulta_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_de_comision",
     "src.identidad.entities.ports.inscripcion_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_de_comision",
     "src.identidad.entities.ports.materia_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_de_comision",
     "src.identidad.use_cases._comision_ofrecida",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_de_comision",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_password",
     "src.identidad.entities.bloqueo_cuenta",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_password",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_password",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_password",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_password",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_password",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_password",
     "src.identidad.use_cases.politica_bloqueo",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_por_administrador",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_por_administrador",
     "src.identidad.use_cases._cuenta_de_estudiante",
     "usa"
    ],
    [
     "src.identidad.use_cases.cambiar_por_administrador",
     "src.identidad.use_cases.cambiar_de_comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.identidad.entities.comision_con_nombres",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.identidad.entities.ports.comision_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.identidad.entities.ports.evaluacion_consulta_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.identidad.entities.ports.nombre_usuario_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.identidad.use_cases._nombres_de_cierre",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.identidad.use_cases.autorizacion_comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.cerrar_comision",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.identidad.use_cases.confirmar_nueva_password",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.confirmar_nueva_password",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.confirmar_nueva_password",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.confirmar_nueva_password",
     "src.identidad.entities.ports.token_recuperacion_password_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.confirmar_nueva_password",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.confirmar_nueva_password",
     "src.identidad.entities.token_recuperacion_password",
     "usa"
    ],
    [
     "src.identidad.use_cases.confirmar_nueva_password",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_comision",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_comision",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_comision",
     "src.identidad.entities.ports.materia_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_usuario",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_usuario",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_usuario",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_usuario",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.crear_usuario",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_estudiante",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_estudiante",
     "src.identidad.entities.ports.evaluacion_consulta_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_estudiante",
     "src.identidad.use_cases._reglas_de_baja",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_estudiante",
     "src.identidad.use_cases.autorizacion_comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_estudiante",
     "src.identidad.use_cases.dar_de_baja_inscripcion",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_inscripcion",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_inscripcion",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_inscripcion",
     "src.identidad.entities.ports.inscripcion_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.dar_de_baja_inscripcion",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.identidad.use_cases.dejar_la_materia",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.dejar_la_materia",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.dejar_la_materia",
     "src.identidad.entities.ports.evaluacion_consulta_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.dejar_la_materia",
     "src.identidad.use_cases._reglas_de_baja",
     "usa"
    ],
    [
     "src.identidad.use_cases.dejar_la_materia",
     "src.identidad.use_cases.dar_de_baja_inscripcion",
     "usa"
    ],
    [
     "src.identidad.use_cases.editar_comision",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.editar_comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.editar_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.editar_cuenta",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.editar_cuenta",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.editar_cuenta",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_comision",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_comision",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_comision",
     "src.identidad.entities.ports.comision_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_comision",
     "src.identidad.entities.ports.evaluacion_consulta_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_comision",
     "src.identidad.entities.ports.uso_en_trabajos_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_cuenta",
     "src.identidad.entities.bloqueo_cuenta",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_cuenta",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_cuenta",
     "src.identidad.entities.ports.comision_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_cuenta",
     "src.identidad.entities.ports.evaluacion_consulta_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_cuenta",
     "src.identidad.entities.ports.token_recuperacion_password_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_cuenta",
     "src.identidad.entities.ports.uso_en_trabajos_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_cuenta",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.eliminar_cuenta",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.iniciar_sesion",
     "src.identidad.entities.bloqueo_cuenta",
     "usa"
    ],
    [
     "src.identidad.use_cases.iniciar_sesion",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.iniciar_sesion",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.iniciar_sesion",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.iniciar_sesion",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.iniciar_sesion",
     "src.identidad.use_cases.politica_bloqueo",
     "usa"
    ],
    [
     "src.identidad.use_cases.iniciar_sesion",
     "src.shared.entities.ports.jwt_issuer_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir",
     "src.identidad.entities.inscripcion",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir",
     "src.identidad.entities.ports.inscripcion_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir_por_administrador",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir_por_administrador",
     "src.identidad.use_cases._cuenta_de_estudiante",
     "usa"
    ],
    [
     "src.identidad.use_cases.inscribir_por_administrador",
     "src.identidad.use_cases.anotarse_en_comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_de_cuenta",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_de_cuenta",
     "src.identidad.use_cases._cuenta_de_estudiante",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_de_cuenta",
     "src.identidad.use_cases.listar_comisiones_para_estudiante",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_de_materia",
     "src.identidad.entities.comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_de_materia",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_de_materia",
     "src.identidad.entities.ports.comision_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_de_materia",
     "src.identidad.entities.ports.materia_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_para_estudiante",
     "src.identidad.entities.ports.comisiones_abiertas_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_para_estudiante",
     "src.identidad.entities.ports.cursadas_anteriores_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_comisiones_para_estudiante",
     "src.identidad.entities.ports.materia_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_cuentas",
     "src.identidad.entities.ports.cuenta_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_cuentas",
     "src.identidad.entities.resultado_paginado_cuentas",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_estudiantes_de_comision",
     "src.identidad.entities.ports.comision_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_estudiantes_de_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_estudiantes_de_comision",
     "src.identidad.use_cases.autorizacion_comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_materias_del_estudiante",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_materias_del_estudiante",
     "src.identidad.entities.ports.inscripcion_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_materias_del_estudiante",
     "src.identidad.entities.ports.materia_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_materias_del_estudiante",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.listar_materias_del_estudiante",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.obtener_comision",
     "src.identidad.entities.comision_con_nombres",
     "usa"
    ],
    [
     "src.identidad.use_cases.obtener_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.obtener_comision",
     "src.identidad.entities.ports.nombre_usuario_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.obtener_comision",
     "src.identidad.use_cases._nombres_de_cierre",
     "usa"
    ],
    [
     "src.identidad.use_cases.obtener_comision",
     "src.identidad.use_cases.autorizacion_comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.obtener_cuenta",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.obtener_cuenta",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.obtener_cuenta",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.politica_bloqueo",
     "src.identidad.entities.bloqueo_cuenta",
     "usa"
    ],
    [
     "src.identidad.use_cases.politica_bloqueo",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.politica_bloqueo",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.politica_bloqueo",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.reabrir_comision",
     "src.identidad.entities.comision_con_nombres",
     "usa"
    ],
    [
     "src.identidad.use_cases.reabrir_comision",
     "src.identidad.entities.ports.comision_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.reabrir_comision",
     "src.identidad.entities.ports.conflicto_de_apertura_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.reabrir_comision",
     "src.identidad.entities.ports.nombre_usuario_query_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.reabrir_comision",
     "src.identidad.use_cases._conflicto_de_apertura",
     "usa"
    ],
    [
     "src.identidad.use_cases.reabrir_comision",
     "src.identidad.use_cases._nombres_de_cierre",
     "usa"
    ],
    [
     "src.identidad.use_cases.reabrir_comision",
     "src.identidad.use_cases.autorizacion_comision",
     "usa"
    ],
    [
     "src.identidad.use_cases.reabrir_comision",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.identidad.use_cases.resetear_password",
     "src.identidad.entities.errors",
     "usa"
    ],
    [
     "src.identidad.use_cases.resetear_password",
     "src.identidad.entities.eventos",
     "usa"
    ],
    [
     "src.identidad.use_cases.resetear_password",
     "src.identidad.entities.ports.password_hasher_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.resetear_password",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.resetear_password",
     "src.identidad.entities.usuario",
     "usa"
    ],
    [
     "src.identidad.use_cases.solicitar_recuperacion_password",
     "src.identidad.entities.ports.canal_recuperacion_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.solicitar_recuperacion_password",
     "src.identidad.entities.ports.limite_de_recuperacion_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.solicitar_recuperacion_password",
     "src.identidad.entities.ports.token_recuperacion_password_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.solicitar_recuperacion_password",
     "src.identidad.entities.ports.usuario_repository_port",
     "usa"
    ],
    [
     "src.identidad.use_cases.solicitar_recuperacion_password",
     "src.identidad.entities.token_recuperacion_password",
     "usa"
    ],
    [
     "src.shared.entities.ports.jwt_issuer_port",
     "src.shared.frameworks.security.jwt_pyjwt",
     "implementa"
    ],
    [
     "src.shared.entities.ports.reloj",
     "src.shared.frameworks.reloj",
     "implementa"
    ]
   ],
   "cadenas": [
    {
     "pasos": [
      {
       "capa": "fw",
       "t": "Router"
      },
      {
       "capa": "ia",
       "t": "Controller"
      },
      {
       "capa": "uc",
       "t": "Caso de uso"
      },
      {
       "capa": "ent",
       "t": "Entidad"
      },
      {
       "capa": "ent",
       "t": "Puerto"
      },
      {
       "capa": "fw",
       "t": "Repositorio"
      },
      {
       "capa": "ext",
       "t": "Tablas"
      }
     ],
     "rotulo": "Pedido"
    }
   ],
   "desviaciones": [],
   "grupos": {
    "dominio": [
     "Errores y eventos",
     "Entidades"
    ],
    "puertos": [
     "Repositorios",
     "Consultas",
     "Hacia otros BC",
     "Servicios técnicos",
     "De shared/"
    ],
    "uc": [
     "Consultas",
     "Políticas",
     "Comandos"
    ]
   },
   "identificada": "Clean Architecture",
   "nodos": [
    {
     "col": "actores",
     "d": "La aplicación web que consume la API del BC.",
     "grupo": "Usuarios",
     "id": "actor:web",
     "items": [],
     "s": "HTTP con JWT",
     "t": "Frontend React"
    },
    {
     "col": "actores",
     "d": "Quien instala y opera el sistema.",
     "grupo": "Usuarios",
     "id": "actor:operador",
     "items": [],
     "s": "terminal",
     "t": "Operador"
    },
    {
     "col": "dominio",
     "d": "Comisión (aula/curso) y sus docentes asignados.",
     "file": "src/identidad/entities/comision.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.comision",
     "items": [
      "Comision"
     ],
     "t": "Comision"
    },
    {
     "col": "dominio",
     "d": "Una comisión junto con los nombres de quien la cerró y la reabrió (`US-MF-04a`).",
     "file": "src/identidad/entities/comision_con_nombres.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.comision_con_nombres",
     "items": [
      "ComisionConNombres"
     ],
     "t": "ComisionConNombres"
    },
    {
     "col": "dominio",
     "d": "Inscripción de un estudiante en una comisión (`US-13.1.1`, `ADR-042`).",
     "file": "src/identidad/entities/inscripcion.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.inscripcion",
     "items": [
      "EstadoInscripcion",
      "Inscripcion"
     ],
     "t": "Inscripcion"
    },
    {
     "col": "dominio",
     "d": "Resultado paginado de una consulta de cuentas (US-ADJ-05).",
     "file": "src/identidad/entities/resultado_paginado_cuentas.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.resultado_paginado_cuentas",
     "items": [
      "ResultadoPaginadoCuentas"
     ],
     "t": "ResultadoPaginadoCuentas"
    },
    {
     "col": "dominio",
     "d": "Token de recuperación de contraseña por autoservicio.",
     "file": "src/identidad/entities/token_recuperacion_password.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.token_recuperacion_password",
     "items": [
      "TokenRecuperacionPassword"
     ],
     "t": "TokenRecuperacionPassword"
    },
    {
     "col": "dominio",
     "d": "Usuario y sus perfiles posibles dentro del BC Identidad.",
     "file": "src/identidad/entities/usuario.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.usuario",
     "items": [
      "Administrador",
      "Docente",
      "Estudiante",
      "Usuario"
     ],
     "t": "Usuario"
    },
    {
     "col": "dominio",
     "d": "Política de bloqueo de cuentas por intentos fallidos (INV-ID-10, INV-ID-20, INV-ID-21).",
     "file": "src/identidad/entities/bloqueo_cuenta.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.bloqueo_cuenta",
     "items": [],
     "t": "bloqueo_cuenta"
    },
    {
     "col": "dominio",
     "d": "Estudiante que impide que una comisión vuelva a estar abierta (`US-13.3.3`).",
     "file": "src/identidad/entities/conflicto_de_apertura.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.conflicto_de_apertura",
     "items": [
      "EstudianteEnOtraComision"
     ],
     "t": "conflicto_de_apertura"
    },
    {
     "col": "dominio",
     "d": "Correo de una cuenta: recortado, en minúsculas y con formato válido (`US-RT-04`, INV-ID-04).",
     "file": "src/identidad/entities/email.py",
     "grupo": "Entidades",
     "id": "src.identidad.entities.email",
     "items": [],
     "t": "email"
    },
    {
     "col": "dominio",
     "d": "Errores de dominio del BC Identidad.",
     "file": "src/identidad/entities/errors.py",
     "grupo": "Errores y eventos",
     "id": "src.identidad.entities.errors",
     "items": [
      "EmailInvalido",
      "EmailYaRegistrado",
      "UsuarioNoEsDocente",
      "ComisionNoExiste",
      "ComisionYaCerrada",
      "ComisionNoCerrada",
      "ComisionDeshabilitada",
      "ComisionCerrada",
      "ComisionSinDocente",
      "YaCursaLaMateria",
      "NoCursaLaMateria",
      "TieneEvaluacionSinTerminar",
      "InscripcionNoActiva",
      "ComisionConTrabajoEnCurso",
      "ComisionConEstudiantesEnOtra",
      "MateriaNoExiste",
      "CredencialesInvalidas",
      "CuentaBloqueadaError",
      "CuentaDeshabilitadaError",
      "CuentaBloqueadaTemporalmenteError",
      "UltimoAdministradorOperativoError",
      "UsuarioNoExiste",
      "PasswordDemasiadoCorta",
      "PasswordDemasiadoLarga",
      "PasswordSinComplejidadSuficiente",
      "PasswordActualIncorrecta",
      "TokenRecuperacionInvalido",
      "TokenRecuperacionVencido",
      "TokenRecuperacionYaUsado",
      "ComisionNoAutorizada",
      "MateriaNoAutorizada",
      "AdministradorYaExiste",
      "CuentaInactiva",
      "MateriaDeshabilitada"
     ],
     "t": "errors"
    },
    {
     "col": "dominio",
     "d": "Eventos de dominio emitidos por el BC Identidad.",
     "file": "src/identidad/entities/eventos.py",
     "grupo": "Errores y eventos",
     "id": "src.identidad.entities.eventos",
     "items": [
      "UsuarioCreado",
      "ComisionCreada",
      "DocenteAsignado",
      "UsuarioAutoregistrado",
      "SesionIniciada",
      "CuentaBloqueada",
      "PasswordReseteada",
      "CuentaDesbloqueada",
      "PasswordCambiada",
      "PasswordRecuperada"
     ],
     "t": "eventos"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de autenticación de Usuarios.",
     "file": "src/identidad/frameworks/api/auth_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.auth_router",
     "items": [
      "POST /identidad/login"
     ],
     "t": "auth_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de autoregistro de cuentas (`US-ADJ-41`, `US-13.2.1`).",
     "file": "src/identidad/frameworks/api/autoregistro_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.autoregistro_router",
     "items": [
      "POST /identidad/autoregistro/docente",
      "POST /identidad/autoregistro/estudiante"
     ],
     "t": "autoregistro_router"
    },
    {
     "col": "entrada",
     "d": "Router de la baja de un inscripto por el docente o el administrador (`US-13.3.1`).",
     "file": "src/identidad/frameworks/api/baja_de_estudiante_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.baja_de_estudiante_router",
     "items": [
      "DELETE /comisiones/{comision_id}/estudiantes/{estudiante_id}"
     ],
     "t": "baja_de_estudiante_router"
    },
    {
     "col": "entrada",
     "d": "Comando operativo: crea el primer Administrador (`ADR-016`, `US-8.1.5`).",
     "file": "src/identidad/frameworks/cli/bootstrap_administrador.py",
     "grupo": "Línea de comandos",
     "id": "src.identidad.frameworks.cli.bootstrap_administrador",
     "items": [
      "ContrasenasNoCoinciden"
     ],
     "t": "bootstrap_administrador"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI para dejar la materia y cambiar de comisión (`US-13.2.3`).",
     "file": "src/identidad/frameworks/api/cambio_de_inscripcion_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.cambio_de_inscripcion_router",
     "items": [
      "POST /identidad/estudiante/inscripciones/cambio",
      "DELETE /identidad/estudiante/inscripciones/{comision_id}"
     ],
     "t": "cambio_de_inscripcion_router"
    },
    {
     "col": "entrada",
     "d": "Rutas para cerrar y reabrir una comisión (`US-MF-04a`).",
     "file": "src/identidad/frameworks/api/comision_cierre_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.comision_cierre_router",
     "items": [
      "POST /comisiones/{comision_id}/cerrar",
      "POST /comisiones/{comision_id}/reabrir"
     ],
     "t": "comision_cierre_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de operaciones sobre comisiones.",
     "file": "src/identidad/frameworks/api/comisiones_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.comisiones_router",
     "items": [
      "POST /comisiones",
      "GET /comisiones/{comision_id}",
      "GET /comisiones/{comision_id}/estudiantes",
      "PATCH /comisiones/{comision_id}",
      "DELETE /comisiones/{comision_id}",
      "POST /comisiones/{comision_id}/activar",
      "POST /comisiones/{comision_id}/docentes"
     ],
     "t": "comisiones_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de administración de cuentas de usuario (RF-03).",
     "file": "src/identidad/frameworks/api/cuentas_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.cuentas_router",
     "items": [
      "GET /usuarios",
      "GET /usuarios/{usuario_id}",
      "POST /usuarios/{usuario_id}/resetear-password",
      "PATCH /usuarios/{usuario_id}",
      "DELETE /usuarios/{usuario_id}",
      "POST /usuarios/{usuario_id}/activar"
     ],
     "t": "cuentas_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de acciones de autoservicio del Estudiante (RF-11).",
     "file": "src/identidad/frameworks/api/estudiante_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.estudiante_router",
     "items": [
      "GET /identidad/estudiante/materias"
     ],
     "t": "estudiante_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de la inscripción por autoservicio del Estudiante (`US-13.2.2`).",
     "file": "src/identidad/frameworks/api/inscripcion_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.inscripcion_router",
     "items": [
      "GET /identidad/estudiante/comisiones",
      "POST /identidad/estudiante/inscripciones"
     ],
     "t": "inscripcion_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de las inscripciones de una cuenta, para el administrador (`US-13.3.2`).",
     "file": "src/identidad/frameworks/api/inscripciones_de_cuenta_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.inscripciones_de_cuenta_router",
     "items": [
      "GET /cuentas/{usuario_id}/comisiones",
      "POST /cuentas/{usuario_id}/inscripciones",
      "POST /cuentas/{usuario_id}/inscripciones/cambio"
     ],
     "t": "inscripciones_de_cuenta_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de consultas de comisiones de una materia (`US-4.2.2`).",
     "file": "src/identidad/frameworks/api/materias_comisiones_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.materias_comisiones_router",
     "items": [
      "GET /materias/{materia_id}/comisiones"
     ],
     "t": "materias_comisiones_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de acciones self-service sobre la propia cuenta (RF-19).",
     "file": "src/identidad/frameworks/api/perfil_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.perfil_router",
     "items": [
      "PUT /usuarios/me/password"
     ],
     "t": "perfil_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de recuperación de contraseña por autoservicio (`US-ADJ-38`, `US-ADJ-39`).",
     "file": "src/identidad/frameworks/api/recuperacion_password_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.recuperacion_password_router",
     "items": [
      "POST /identidad/recuperar-password/solicitar",
      "POST /identidad/recuperar-password/confirmar"
     ],
     "t": "recuperacion_password_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de operaciones sobre usuarios.",
     "file": "src/identidad/frameworks/api/usuarios_router.py",
     "grupo": "Routers",
     "id": "src.identidad.frameworks.api.usuarios_router",
     "items": [
      "POST /usuarios"
     ],
     "t": "usuarios_router"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:notificaciones:codigo",
     "items": [
      "EmailsDeNotificaciones"
     ],
     "s": "código interno",
     "t": "BC Notificaciones"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/identidad/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:administrador",
     "items": [],
     "s": "AdministradorModel",
     "t": "administrador"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/identidad/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:comision",
     "items": [],
     "s": "ComisionModel",
     "t": "comision"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/identidad/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:docente",
     "items": [],
     "s": "DocenteModel",
     "t": "docente"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/identidad/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:estudiante",
     "items": [],
     "s": "EstudianteModel",
     "t": "estudiante"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/identidad/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:inscripcion",
     "items": [],
     "s": "InscripcionModel",
     "t": "inscripcion"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/identidad/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:token_recuperacion_password",
     "items": [],
     "s": "TokenRecuperacionPasswordModel",
     "t": "token_recuperacion_password"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/identidad/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:usuario",
     "items": [],
     "s": "UsuarioModel",
     "t": "usuario"
    },
    {
     "col": "ia",
     "d": "Controller de la API para la autenticación de Usuarios.",
     "file": "src/identidad/interface_adapters/controllers/auth_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.auth_controller",
     "items": [
      "AuthController"
     ],
     "t": "AuthController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para el autoregistro de cuentas (`US-13.2.1`).",
     "file": "src/identidad/interface_adapters/controllers/autoregistro_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.autoregistro_controller",
     "items": [
      "AutoregistroController"
     ],
     "t": "AutoregistroController"
    },
    {
     "col": "ia",
     "d": "Controller de la baja de un inscripto por el docente o el administrador (`US-13.3.1`).",
     "file": "src/identidad/interface_adapters/controllers/baja_de_estudiante_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.baja_de_estudiante_controller",
     "items": [
      "BajaDeEstudianteController"
     ],
     "t": "BajaDeEstudianteController"
    },
    {
     "col": "ia",
     "d": "Controller de dejar la materia y cambiar de comisión (`US-13.2.3`).",
     "file": "src/identidad/interface_adapters/controllers/cambio_de_inscripcion_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.cambio_de_inscripcion_controller",
     "items": [
      "CambioDeInscripcionController"
     ],
     "t": "CambioDeInscripcionController"
    },
    {
     "col": "ia",
     "d": "Controller del cierre y la reapertura de una comisión (`US-MF-04a`).",
     "file": "src/identidad/interface_adapters/controllers/comision_cierre_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.comision_cierre_controller",
     "items": [
      "ComisionCierreController"
     ],
     "t": "ComisionCierreController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para operaciones sobre comisiones.",
     "file": "src/identidad/interface_adapters/controllers/comisiones_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.comisiones_controller",
     "items": [
      "ComisionesController"
     ],
     "t": "ComisionesController"
    },
    {
     "col": "ia",
     "d": "Controller de consultas de solo lectura sobre comisiones (`US-4.2.2`).",
     "file": "src/identidad/interface_adapters/controllers/comisiones_query_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.comisiones_query_controller",
     "items": [
      "ComisionesQueryController"
     ],
     "t": "ComisionesQueryController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para la administración de cuentas de usuario (RF-03).",
     "file": "src/identidad/interface_adapters/controllers/cuentas_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.cuentas_controller",
     "items": [
      "CuentasController"
     ],
     "t": "CuentasController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para operaciones de autoservicio del Estudiante.",
     "file": "src/identidad/interface_adapters/controllers/estudiante_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.estudiante_controller",
     "items": [
      "EstudianteController"
     ],
     "t": "EstudianteController"
    },
    {
     "col": "ia",
     "d": "Controller de la inscripción por autoservicio del Estudiante (`US-13.2.2`).",
     "file": "src/identidad/interface_adapters/controllers/inscripcion_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.inscripcion_controller",
     "items": [
      "InscripcionController"
     ],
     "t": "InscripcionController"
    },
    {
     "col": "ia",
     "d": "Controller de las inscripciones gestionadas por el administrador (`US-13.3.2`).",
     "file": "src/identidad/interface_adapters/controllers/inscripciones_de_cuenta_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.inscripciones_de_cuenta_controller",
     "items": [
      "InscripcionesDeCuentaController"
     ],
     "t": "InscripcionesDeCuentaController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para acciones self-service sobre la propia cuenta (RF-19).",
     "file": "src/identidad/interface_adapters/controllers/perfil_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.perfil_controller",
     "items": [
      "PerfilController"
     ],
     "t": "PerfilController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para la recuperación de contraseña por autoservicio.",
     "file": "src/identidad/interface_adapters/controllers/recuperacion_password_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.recuperacion_password_controller",
     "items": [
      "RecuperacionPasswordController"
     ],
     "t": "RecuperacionPasswordController"
    },
    {
     "col": "ia",
     "d": "Controller de la API para operaciones sobre usuarios.",
     "file": "src/identidad/interface_adapters/controllers/usuarios_controller.py",
     "grupo": "Controllers",
     "id": "src.identidad.interface_adapters.controllers.usuarios_controller",
     "items": [
      "UsuariosController"
     ],
     "t": "UsuariosController"
    },
    {
     "col": "ia",
     "d": "Presenters de Identidad (`ADR-031`): entidades y resultados -> tipos de salida de la API.",
     "file": "src/identidad/interface_adapters/presenters/identidad_presenter.py",
     "grupo": "Presenters",
     "id": "src.identidad.interface_adapters.presenters.identidad_presenter",
     "items": [
      "UsuarioSalida",
      "CuentaSalida",
      "CuentasPaginadasSalida",
      "CuentaDetalleSalida",
      "ComisionSalida",
      "ComisionResumenSalida",
      "EstudianteResumenSalida",
      "AutoregistroSalida",
      "LoginSalida",
      "MateriaEstudianteSalida"
     ],
     "t": "identidad_presenter"
    },
    {
     "col": "ia",
     "d": "Salidas de la inscripción por autoservicio (`US-13.2.2`).",
     "file": "src/identidad/interface_adapters/presenters/inscripcion_presenter.py",
     "grupo": "Presenters",
     "id": "src.identidad.interface_adapters.presenters.inscripcion_presenter",
     "items": [
      "ComisionParaEstudianteSalida",
      "CursadaAnteriorSalida",
      "ComisionesParaEstudianteSalida",
      "InscripcionSalida"
     ],
     "t": "inscripcion_presenter"
    },
    {
     "col": "puertos",
     "d": "Puerto de envío del email de recuperación de contraseña, dueño de BC Identidad (`US-ADJ-38`).",
     "file": "src/identidad/entities/ports/canal_recuperacion_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.identidad.entities.ports.canal_recuperacion_port",
     "items": [
      "CanalRecuperacionPort"
     ],
     "t": "CanalRecuperacionPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consultas de solo lectura sobre comisiones y su roster de estudiantes.",
     "file": "src/identidad/entities/ports/comision_query_port.py",
     "grupo": "Consultas",
     "id": "src.identidad.entities.ports.comision_query_port",
     "items": [
      "EstudianteResumen",
      "EstudianteConEmail",
      "ComisionQueryPort"
     ],
     "t": "ComisionQueryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia de `Comision`, implementado en interface_adapters/frameworks.",
     "file": "src/identidad/entities/ports/comision_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.identidad.entities.ports.comision_repository_port",
     "items": [
      "ComisionRepositoryPort"
     ],
     "t": "ComisionRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de lectura de las comisiones abiertas, vistas por un estudiante (`US-13.2.2`).",
     "file": "src/identidad/entities/ports/comisiones_abiertas_port.py",
     "grupo": "Servicios técnicos",
     "id": "src.identidad.entities.ports.comisiones_abiertas_port",
     "items": [
      "ComisionAbierta",
      "ComisionesAbiertasPort"
     ],
     "t": "ComisionesAbiertasPort"
    },
    {
     "col": "puertos",
     "d": "Puerto para saber si abrir una comisión dejaría a alguien en dos (`US-13.3.3`).",
     "file": "src/identidad/entities/ports/conflicto_de_apertura_port.py",
     "grupo": "Servicios técnicos",
     "id": "src.identidad.entities.ports.conflicto_de_apertura_port",
     "items": [
      "ConflictoDeAperturaPort"
     ],
     "t": "ConflictoDeAperturaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consultas administrativas sobre cuentas.",
     "file": "src/identidad/entities/ports/cuenta_query_port.py",
     "grupo": "Consultas",
     "id": "src.identidad.entities.ports.cuenta_query_port",
     "items": [
      "CuentaQueryPort"
     ],
     "t": "CuentaQueryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de lectura de las cursadas anteriores de un estudiante (`US-13.2.3`).",
     "file": "src/identidad/entities/ports/cursadas_anteriores_port.py",
     "grupo": "Servicios técnicos",
     "id": "src.identidad.entities.ports.cursadas_anteriores_port",
     "items": [
      "MotivoDeCursadaAnterior",
      "CursadaAnterior",
      "CursadasAnterioresPort"
     ],
     "t": "CursadasAnterioresPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de `Evaluacion`, dueña de BC Actividad Evaluativa.",
     "file": "src/identidad/entities/ports/evaluacion_consulta_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.identidad.entities.ports.evaluacion_consulta_port",
     "items": [
      "TrabajoEnCurso",
      "EvaluacionConsultaPort"
     ],
     "t": "EvaluacionConsultaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia de las inscripciones de estudiantes en comisiones.",
     "file": "src/identidad/entities/ports/inscripcion_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.identidad.entities.ports.inscripcion_repository_port",
     "items": [
      "InscripcionRepositoryPort"
     ],
     "t": "InscripcionRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de emisión y verificación de tokens de sesión (JWT).",
     "file": "src/shared/entities/ports/jwt_issuer_port.py",
     "grupo": "De shared/",
     "id": "src.shared.entities.ports.jwt_issuer_port",
     "items": [
      "JWTIssuerPort"
     ],
     "t": "JWTIssuerPort"
    },
    {
     "col": "puertos",
     "d": "Puerto del límite de pedidos de recuperación de contraseña, dueño de Identidad (`US-RT-09`).",
     "file": "src/identidad/entities/ports/limite_de_recuperacion_port.py",
     "grupo": "Servicios técnicos",
     "id": "src.identidad.entities.ports.limite_de_recuperacion_port",
     "items": [
      "LimiteDeRecuperacionPort"
     ],
     "t": "LimiteDeRecuperacionPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de `Materia`, dueña de BC Banco de Preguntas.",
     "file": "src/identidad/entities/ports/materia_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.identidad.entities.ports.materia_port",
     "items": [
      "MateriaDTO",
      "MateriaPort"
     ],
     "t": "MateriaPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de nombres de usuario por lote (`US-9.4.2`, `ADR-026`).",
     "file": "src/identidad/entities/ports/nombre_usuario_query_port.py",
     "grupo": "Consultas",
     "id": "src.identidad.entities.ports.nombre_usuario_query_port",
     "items": [
      "NombreUsuarioQueryPort"
     ],
     "t": "NombreUsuarioQueryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de hashing y verificación de contraseñas.",
     "file": "src/identidad/entities/ports/password_hasher_port.py",
     "grupo": "Servicios técnicos",
     "id": "src.identidad.entities.ports.password_hasher_port",
     "items": [
      "PasswordHasherPort"
     ],
     "t": "PasswordHasherPort"
    },
    {
     "col": "puertos",
     "d": "Puerto del reloj: la hora de un hecho se toma una sola vez y se pasa al dominio (`ADR-002`).",
     "file": "src/shared/entities/ports/reloj.py",
     "grupo": "De shared/",
     "id": "src.shared.entities.ports.reloj",
     "items": [
      "Reloj"
     ],
     "t": "Reloj"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia de `TokenRecuperacionPassword`, implementado en frameworks/.",
     "file": "src/identidad/entities/ports/token_recuperacion_password_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.identidad.entities.ports.token_recuperacion_password_repository_port",
     "items": [
      "TokenRecuperacionPasswordRepositoryPort"
     ],
     "t": "TokenRecuperacionPasswordRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto con el que Identidad averigua qué usan los trabajos prácticos (`ADR-044` §6).",
     "file": "src/identidad/entities/ports/uso_en_trabajos_port.py",
     "grupo": "Servicios técnicos",
     "id": "src.identidad.entities.ports.uso_en_trabajos_port",
     "items": [
      "UsoEnTrabajosPort"
     ],
     "t": "UsoEnTrabajosPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia de `Usuario`, implementado en interface_adapters/frameworks.",
     "file": "src/identidad/entities/ports/usuario_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.identidad.entities.ports.usuario_repository_port",
     "items": [
      "UsuarioRepositoryPort"
     ],
     "t": "UsuarioRepositoryPort"
    },
    {
     "col": "salida",
     "d": "Implementación de `PasswordHasherPort` con bcrypt (ADR-014, US-ADJ-63).",
     "file": "src/identidad/frameworks/security/password_hasher.py",
     "grupo": "Seguridad",
     "id": "src.identidad.frameworks.security.password_hasher",
     "items": [
      "BcryptPasswordHasher"
     ],
     "t": "BcryptPasswordHasher"
    },
    {
     "col": "salida",
     "d": "Adaptador de `CanalRecuperacionPort` — llamada in-process a BC Notificaciones (`US-ADJ-38`).",
     "file": "src/identidad/frameworks/adapters/canal_recuperacion_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.identidad.frameworks.adapters.canal_recuperacion_port_in_process",
     "items": [
      "CanalRecuperacionPortInProcess"
     ],
     "t": "CanalRecuperacionPortInProcess"
    },
    {
     "col": "salida",
     "d": "Implementación de `JWTIssuerPort` con PyJWT (ADR-007, ADR-013).",
     "file": "src/shared/frameworks/security/jwt_pyjwt.py",
     "grupo": "De shared/",
     "id": "src.shared.frameworks.security.jwt_pyjwt",
     "items": [
      "PyJWTIssuer"
     ],
     "t": "PyJWTIssuer"
    },
    {
     "col": "salida",
     "d": "Implementación del puerto `Reloj` sobre el reloj del sistema.",
     "file": "src/shared/frameworks/reloj.py",
     "grupo": "De shared/",
     "id": "src.shared.frameworks.reloj",
     "items": [
      "RelojDelSistema"
     ],
     "t": "RelojDelSistema"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `ComisionQueryPort` (`US-4.2.2`).",
     "file": "src/identidad/frameworks/repositories/comision_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.comision_query_repository",
     "items": [
      "SQLAlchemyComisionQueryRepository"
     ],
     "t": "SQLAlchemyComisionQueryRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `ComisionRepositoryPort`.",
     "file": "src/identidad/frameworks/repositories/comision_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.comision_repository",
     "items": [
      "SQLAlchemyComisionRepository"
     ],
     "t": "SQLAlchemyComisionRepository"
    },
    {
     "col": "salida",
     "d": "Lectura SQL de las comisiones abiertas, vistas por un estudiante (`US-13.2.2`).",
     "file": "src/identidad/frameworks/repositories/comisiones_abiertas_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.comisiones_abiertas_repository",
     "items": [
      "SQLAlchemyComisionesAbiertasRepository"
     ],
     "t": "SQLAlchemyComisionesAbiertasRepository"
    },
    {
     "col": "salida",
     "d": "Repositorio SQLAlchemy del control antes de abrir una comisión (`US-13.3.3`).",
     "file": "src/identidad/frameworks/repositories/conflicto_de_apertura_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.conflicto_de_apertura_repository",
     "items": [
      "SQLAlchemyConflictoDeAperturaRepository"
     ],
     "t": "SQLAlchemyConflictoDeAperturaRepository"
    },
    {
     "col": "salida",
     "d": "Consulta mínima de si una cuenta sigue activa, para cada pedido autenticado (`US-RT-08`).",
     "file": "src/identidad/frameworks/repositories/cuenta_activa_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.cuenta_activa_query_repository",
     "items": [
      "SQLAlchemyCuentaActivaQueryRepository"
     ],
     "t": "SQLAlchemyCuentaActivaQueryRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `CuentaQueryPort` (RF-03).",
     "file": "src/identidad/frameworks/repositories/cuenta_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.cuenta_query_repository",
     "items": [
      "SQLAlchemyCuentaQueryRepository"
     ],
     "t": "SQLAlchemyCuentaQueryRepository"
    },
    {
     "col": "salida",
     "d": "Lectura SQL de las cursadas anteriores de un estudiante (`US-13.2.3`).",
     "file": "src/identidad/frameworks/repositories/cursadas_anteriores_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.cursadas_anteriores_repository",
     "items": [
      "SQLAlchemyCursadasAnterioresRepository"
     ],
     "t": "SQLAlchemyCursadasAnterioresRepository"
    },
    {
     "col": "salida",
     "d": "Repositorio SQLAlchemy de inscripciones (`US-13.1.1`).",
     "file": "src/identidad/frameworks/repositories/inscripcion_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.inscripcion_repository",
     "items": [
      "SQLAlchemyInscripcionRepository"
     ],
     "t": "SQLAlchemyInscripcionRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `NombreUsuarioQueryPort` (`US-9.4.2`).",
     "file": "src/identidad/frameworks/repositories/nombre_usuario_query_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.nombre_usuario_query_repository",
     "items": [
      "SQLAlchemyNombreUsuarioQueryRepository"
     ],
     "t": "SQLAlchemyNombreUsuarioQueryRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `TokenRecuperacionPasswordRepositoryPort`.",
     "file": "src/identidad/frameworks/repositories/token_recuperacion_password_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.token_recuperacion_password_repository",
     "items": [
      "SQLAlchemyTokenRecuperacionPasswordRepository"
     ],
     "t": "SQLAlchemyTokenRecuperacionPasswordRepository"
    },
    {
     "col": "salida",
     "d": "Gateway SQLAlchemy que implementa `UsuarioRepositoryPort`.",
     "file": "src/identidad/frameworks/repositories/usuario_repository.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.usuario_repository",
     "items": [
      "SQLAlchemyUsuarioRepository"
     ],
     "t": "SQLAlchemyUsuarioRepository"
    },
    {
     "col": "salida",
     "d": "Traduce la violación de la restricción única del email a `EmailYaRegistrado` (`US-ADJ-67`).",
     "file": "src/identidad/frameworks/repositories/email_unico.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.email_unico",
     "items": [],
     "t": "email_unico"
    },
    {
     "col": "salida",
     "d": "Lecturas de inscripciones para la interfaz pública de Identidad (`US-13.1.2`).",
     "file": "src/identidad/frameworks/repositories/inscripciones_query.py",
     "grupo": "Repositorios",
     "id": "src.identidad.frameworks.repositories.inscripciones_query",
     "items": [],
     "t": "inscripciones_query"
    },
    {
     "col": "uc",
     "d": "Qué comisión se le puede ofrecer a un estudiante por autoservicio (`US-13.2.2`, `US-13.2.3`).",
     "file": "src/identidad/use_cases/_comision_ofrecida.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases._comision_ofrecida",
     "items": [],
     "t": "_comision_ofrecida"
    },
    {
     "col": "uc",
     "d": "Control previo a abrir una comisión, que comparten reabrir y reactivar (`US-13.3.3`).",
     "file": "src/identidad/use_cases/_conflicto_de_apertura.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases._conflicto_de_apertura",
     "items": [],
     "t": "_conflicto_de_apertura"
    },
    {
     "col": "uc",
     "d": "La cuenta sobre la que el administrador gestiona inscripciones (`US-13.3.2`).",
     "file": "src/identidad/use_cases/_cuenta_de_estudiante.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases._cuenta_de_estudiante",
     "items": [],
     "t": "_cuenta_de_estudiante"
    },
    {
     "col": "uc",
     "d": "Resuelve los nombres de quien cerró y reabrió una comisión (`US-MF-04a`).",
     "file": "src/identidad/use_cases/_nombres_de_cierre.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases._nombres_de_cierre",
     "items": [],
     "t": "_nombres_de_cierre"
    },
    {
     "col": "uc",
     "d": "Reglas comunes a toda baja de una inscripción (`US-13.2.3`, `US-13.3.1`).",
     "file": "src/identidad/use_cases/_reglas_de_baja.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases._reglas_de_baja",
     "items": [],
     "t": "_reglas_de_baja"
    },
    {
     "col": "uc",
     "d": "Caso de uso: reactivar una comisión previamente deshabilitada.",
     "file": "src/identidad/use_cases/activar_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.activar_comision",
     "items": [
      "ActivarComisionUseCase"
     ],
     "t": "activar_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: reactivar una cuenta previamente deshabilitada.",
     "file": "src/identidad/use_cases/activar_cuenta.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.activar_cuenta",
     "items": [
      "ActivarCuentaUseCase"
     ],
     "t": "activar_cuenta"
    },
    {
     "col": "uc",
     "d": "Caso de uso: un estudiante se anota por su cuenta en una comisión (`US-13.2.2`).",
     "file": "src/identidad/use_cases/anotarse_en_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.anotarse_en_comision",
     "items": [
      "AnotarseEnComisionUseCase"
     ],
     "t": "anotarse_en_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: asignación de un docente a una comisión.",
     "file": "src/identidad/use_cases/asignar_docente_a_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.asignar_docente_a_comision",
     "items": [
      "AsignarDocenteAComisionUseCase"
     ],
     "t": "asignar_docente_a_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: autoregistro de un Docente, sin intervención del Administrador.",
     "file": "src/identidad/use_cases/autoregistrar_docente.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.autoregistrar_docente",
     "items": [
      "AutoregistrarDocenteUseCase"
     ],
     "t": "autoregistrar_docente"
    },
    {
     "col": "uc",
     "d": "Caso de uso: autoregistro de un Estudiante, sin comisión (`US-13.2.1`).",
     "file": "src/identidad/use_cases/autoregistrar_estudiante.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.autoregistrar_estudiante",
     "items": [
      "AutoregistrarEstudianteUseCase"
     ],
     "t": "autoregistrar_estudiante"
    },
    {
     "col": "uc",
     "d": "Autorización común de los casos de uso que operan sobre una comisión (`US-ADJ-67`).",
     "file": "src/identidad/use_cases/autorizacion_comision.py",
     "grupo": "Políticas",
     "id": "src.identidad.use_cases.autorizacion_comision",
     "items": [],
     "t": "autorizacion_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: alta del primer Administrador de una instalación limpia (`ADR-016`, `US-8.1.5`).",
     "file": "src/identidad/use_cases/bootstrap_administrador.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.bootstrap_administrador",
     "items": [
      "BootstrapAdministradorUseCase"
     ],
     "t": "bootstrap_administrador"
    },
    {
     "col": "uc",
     "d": "Caso de uso: un estudiante se pasa a otra comisión de una materia que cursa (`US-13.2.3`).",
     "file": "src/identidad/use_cases/cambiar_de_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.cambiar_de_comision",
     "items": [
      "CambiarDeComisionUseCase"
     ],
     "t": "cambiar_de_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: un Usuario autenticado cambia su propia contraseña.",
     "file": "src/identidad/use_cases/cambiar_password.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.cambiar_password",
     "items": [
      "CambiarPasswordUseCase"
     ],
     "t": "cambiar_password"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el administrador cambia de comisión a un estudiante (`US-13.3.2`).",
     "file": "src/identidad/use_cases/cambiar_por_administrador.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.cambiar_por_administrador",
     "items": [
      "CambiarPorAdministradorUseCase"
     ],
     "t": "cambiar_por_administrador"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el docente cierra una comisión cuyos estudiantes terminaron (`US-MF-04a`).",
     "file": "src/identidad/use_cases/cerrar_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.cerrar_comision",
     "items": [
      "CerrarComisionUseCase"
     ],
     "t": "cerrar_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: confirmación de una contraseña nueva con token de recuperación.",
     "file": "src/identidad/use_cases/confirmar_nueva_password.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.confirmar_nueva_password",
     "items": [
      "ConfirmarNuevaPasswordUseCase"
     ],
     "t": "confirmar_nueva_password"
    },
    {
     "col": "uc",
     "d": "Caso de uso: alta de una comisión nueva.",
     "file": "src/identidad/use_cases/crear_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.crear_comision",
     "items": [
      "CrearComisionUseCase"
     ],
     "t": "crear_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: alta de un usuario nuevo.",
     "file": "src/identidad/use_cases/crear_usuario.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.crear_usuario",
     "items": [
      "CrearUsuarioUseCase"
     ],
     "t": "crear_usuario"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el docente o el administrador dan de baja a un inscripto (`US-13.3.1`).",
     "file": "src/identidad/use_cases/dar_de_baja_estudiante.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.dar_de_baja_estudiante",
     "items": [
      "DarDeBajaEstudianteUseCase"
     ],
     "t": "dar_de_baja_estudiante"
    },
    {
     "col": "uc",
     "d": "Caso de uso: dar de baja la inscripción de un estudiante en una comisión (`US-13.1.1`).",
     "file": "src/identidad/use_cases/dar_de_baja_inscripcion.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.dar_de_baja_inscripcion",
     "items": [
      "DarDeBajaInscripcionUseCase"
     ],
     "t": "dar_de_baja_inscripcion"
    },
    {
     "col": "uc",
     "d": "Caso de uso: un estudiante deja por su cuenta una comisión que cursa (`US-13.2.3`).",
     "file": "src/identidad/use_cases/dejar_la_materia.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.dejar_la_materia",
     "items": [
      "DejarLaMateriaUseCase"
     ],
     "t": "dejar_la_materia"
    },
    {
     "col": "uc",
     "d": "Caso de uso: corrección del horario de una comisión existente.",
     "file": "src/identidad/use_cases/editar_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.editar_comision",
     "items": [
      "EditarComisionUseCase"
     ],
     "t": "editar_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: corrección de nombre/email de una cuenta existente.",
     "file": "src/identidad/use_cases/editar_cuenta.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.editar_cuenta",
     "items": [
      "EditarCuentaUseCase"
     ],
     "t": "editar_cuenta"
    },
    {
     "col": "uc",
     "d": "Caso de uso: baja de una comisión — física si nada la usa, lógica si algo la usa.",
     "file": "src/identidad/use_cases/eliminar_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.eliminar_comision",
     "items": [
      "EliminarComisionUseCase"
     ],
     "t": "eliminar_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: baja de una cuenta — física si no tiene datos asociados, lógica si tiene.",
     "file": "src/identidad/use_cases/eliminar_cuenta.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.eliminar_cuenta",
     "items": [
      "EliminarCuentaUseCase"
     ],
     "t": "eliminar_cuenta"
    },
    {
     "col": "uc",
     "d": "Caso de uso: autenticación de un Usuario y emisión de su JWT.",
     "file": "src/identidad/use_cases/iniciar_sesion.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.iniciar_sesion",
     "items": [
      "IniciarSesionUseCase"
     ],
     "t": "iniciar_sesion"
    },
    {
     "col": "uc",
     "d": "Caso de uso: inscribir a un estudiante en una comisión (`US-13.1.1`).",
     "file": "src/identidad/use_cases/inscribir.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.inscribir",
     "items": [
      "InscribirUseCase"
     ],
     "t": "inscribir"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el administrador inscribe a un estudiante en una comisión (`US-13.3.2`).",
     "file": "src/identidad/use_cases/inscribir_por_administrador.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.inscribir_por_administrador",
     "items": [
      "InscribirPorAdministradorUseCase"
     ],
     "t": "inscribir_por_administrador"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el administrador ve las comisiones de un estudiante (`US-13.3.2`).",
     "file": "src/identidad/use_cases/listar_comisiones_de_cuenta.py",
     "grupo": "Consultas",
     "id": "src.identidad.use_cases.listar_comisiones_de_cuenta",
     "items": [
      "ListarComisionesDeCuentaUseCase"
     ],
     "t": "listar_comisiones_de_cuenta"
    },
    {
     "col": "uc",
     "d": "Caso de uso: comisiones de una materia, acotadas a las del Docente que consulta.",
     "file": "src/identidad/use_cases/listar_comisiones_de_materia.py",
     "grupo": "Consultas",
     "id": "src.identidad.use_cases.listar_comisiones_de_materia",
     "items": [
      "ListarComisionesDeMateriaUseCase"
     ],
     "t": "listar_comisiones_de_materia"
    },
    {
     "col": "uc",
     "d": "Caso de uso: qué cursa un estudiante y en qué comisiones se puede anotar (`US-13.2.2`).",
     "file": "src/identidad/use_cases/listar_comisiones_para_estudiante.py",
     "grupo": "Consultas",
     "id": "src.identidad.use_cases.listar_comisiones_para_estudiante",
     "items": [
      "ComisionParaEstudiante",
      "CursadaAnteriorParaEstudiante",
      "ComisionesParaEstudiante",
      "ListarComisionesParaEstudianteUseCase"
     ],
     "t": "listar_comisiones_para_estudiante"
    },
    {
     "col": "uc",
     "d": "Caso de uso: listado de cuentas de usuario filtrable por rol, estado y búsqueda.",
     "file": "src/identidad/use_cases/listar_cuentas.py",
     "grupo": "Consultas",
     "id": "src.identidad.use_cases.listar_cuentas",
     "items": [
      "ListarCuentasUseCase"
     ],
     "t": "listar_cuentas"
    },
    {
     "col": "uc",
     "d": "Caso de uso: estudiantes de una comisión, con la autorización del Docente que consulta.",
     "file": "src/identidad/use_cases/listar_estudiantes_de_comision.py",
     "grupo": "Consultas",
     "id": "src.identidad.use_cases.listar_estudiantes_de_comision",
     "items": [
      "ListarEstudiantesDeComisionUseCase"
     ],
     "t": "listar_estudiantes_de_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: materia de la comisión del Estudiante autenticado.",
     "file": "src/identidad/use_cases/listar_materias_del_estudiante.py",
     "grupo": "Consultas",
     "id": "src.identidad.use_cases.listar_materias_del_estudiante",
     "items": [
      "MateriaEstudianteResumen",
      "ListarMateriasDelEstudianteUseCase"
     ],
     "t": "listar_materias_del_estudiante"
    },
    {
     "col": "uc",
     "d": "Caso de uso: una comisión puntual, con la autorización del Docente que consulta.",
     "file": "src/identidad/use_cases/obtener_comision.py",
     "grupo": "Consultas",
     "id": "src.identidad.use_cases.obtener_comision",
     "items": [
      "ObtenerComisionUseCase"
     ],
     "t": "obtener_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: detalle de una cuenta de usuario puntual.",
     "file": "src/identidad/use_cases/obtener_cuenta.py",
     "grupo": "Consultas",
     "id": "src.identidad.use_cases.obtener_cuenta",
     "items": [
      "ObtenerCuentaUseCase"
     ],
     "t": "obtener_cuenta"
    },
    {
     "col": "uc",
     "d": "Piezas compartidas de la política de bloqueo de cuentas (INV-ID-10, INV-ID-21).",
     "file": "src/identidad/use_cases/politica_bloqueo.py",
     "grupo": "Políticas",
     "id": "src.identidad.use_cases.politica_bloqueo",
     "items": [],
     "t": "politica_bloqueo"
    },
    {
     "col": "uc",
     "d": "Caso de uso: el docente reabre una comisión cerrada (`US-MF-04a`).",
     "file": "src/identidad/use_cases/reabrir_comision.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.reabrir_comision",
     "items": [
      "ReabrirComisionUseCase"
     ],
     "t": "reabrir_comision"
    },
    {
     "col": "uc",
     "d": "Caso de uso: reseteo de contraseña de una cuenta, con desbloqueo si corresponde.",
     "file": "src/identidad/use_cases/resetear_password.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.resetear_password",
     "items": [
      "ResetearPasswordUseCase"
     ],
     "t": "resetear_password"
    },
    {
     "col": "uc",
     "d": "Caso de uso: solicitud de recuperación de contraseña por autoservicio.",
     "file": "src/identidad/use_cases/solicitar_recuperacion_password.py",
     "grupo": "Comandos",
     "id": "src.identidad.use_cases.solicitar_recuperacion_password",
     "items": [
      "SolicitarRecuperacionPasswordUseCase"
     ],
     "t": "solicitar_recuperacion_password"
    }
   ],
   "nombre": "Identidad",
   "patron": "Estado + repositorios",
   "resumen": "Usuarios, roles, comisiones, inscripciones, autenticación y recuperación de contraseña.",
   "tipo": "Generic",
   "veredictos": [
    [
     "Sí",
     "Cuatro capas completas; repositorios, correo y hash detrás de puertos."
    ],
    [
     "No",
     "Hay capas, pero la persistencia no está debajo del dominio: el dominio define puertos y frameworks los implementa (inversión de dependencia)."
    ],
    [
     "No",
     "Define eventos de dominio, pero no hay quien los consuma."
    ]
   ],
   "vista_doc": "10-componentes-identidad.md"
  },
  "notificaciones": {
   "adr": "ADR-001 (Clean Architecture por BC) · ADR-006 · ADR-023",
   "aristas": [
    [
     "src.notificaciones.entities.mensaje_de_aviso",
     "src.notificaciones.entities.aviso_de_actividad",
     "usa"
    ],
    [
     "src.notificaciones.entities.ports.canal_envio_port",
     "src.notificaciones.frameworks.adapters.smtp_canal_envio",
     "implementa"
    ],
    [
     "src.notificaciones.frameworks.adapters.smtp_canal_envio",
     "externo:smtp",
     "usa"
    ],
    [
     "src.notificaciones.use_cases.avisar_actividad",
     "src.notificaciones.entities.aviso_de_actividad",
     "usa"
    ],
    [
     "src.notificaciones.use_cases.avisar_actividad",
     "src.notificaciones.entities.mensaje_de_aviso",
     "usa"
    ],
    [
     "src.notificaciones.use_cases.avisar_actividad",
     "src.notificaciones.entities.ports.canal_envio_port",
     "usa"
    ],
    [
     "src.notificaciones.use_cases.avisar_actividad",
     "src.notificaciones.entities.ports.comision_consulta_port",
     "usa"
    ]
   ],
   "cadenas": [
    {
     "pasos": [
      {
       "capa": "ext",
       "t": "Adaptador del otro BC"
      },
      {
       "capa": "uc",
       "t": "NotificarApertura / Cierre"
      },
      {
       "capa": "ent",
       "t": "CanalEnvioPort"
      },
      {
       "capa": "fw",
       "t": "SmtpCanalEnvio"
      },
      {
       "capa": "ext",
       "t": "Servidor SMTP"
      }
     ],
     "rotulo": "Aviso"
    }
   ],
   "desviaciones": [],
   "estilo_propio": [
    "Hexagonal (puertos y adaptadores)",
    "Sí",
    "Un núcleo de aplicación (dos casos de uso) con dos puertos de salida y sus adaptadores. No declara puerto de entrada: quien llama instancia los casos de uso."
   ],
   "figura": "hexagono",
   "grupos": {
    "dominio": [
     "Entidades"
    ],
    "puertos": [
     "Salida",
     "De shared/"
    ],
    "uc": [
     "Reacciones"
    ]
   },
   "identificada": "Puertos y adaptadores (hexagonal), sin dominio",
   "nodos": [
    {
     "col": "dominio",
     "d": "Aviso de una actividad evaluativa a sus estudiantes (`US-RT-06`).",
     "file": "src/notificaciones/entities/aviso_de_actividad.py",
     "grupo": "Entidades",
     "id": "src.notificaciones.entities.aviso_de_actividad",
     "items": [
      "TipoDeAviso",
      "AvisoDeActividad"
     ],
     "t": "AvisoDeActividad"
    },
    {
     "col": "dominio",
     "d": "Redacción del correo de un aviso de actividad (`US-RT-06`).",
     "file": "src/notificaciones/entities/mensaje_de_aviso.py",
     "grupo": "Entidades",
     "id": "src.notificaciones.entities.mensaje_de_aviso",
     "items": [],
     "t": "mensaje_de_aviso"
    },
    {
     "col": "externos",
     "d": "Envío de correo con smtplib.",
     "grupo": "Servicios",
     "id": "externo:smtp",
     "items": [],
     "s": "vía shared/frameworks/smtp.py",
     "t": "Servidor SMTP"
    },
    {
     "col": "puertos",
     "d": "Puerto de envío de notificaciones, abstracción del canal concreto (RF-14).",
     "file": "src/notificaciones/entities/ports/canal_envio_port.py",
     "grupo": "Salida",
     "id": "src.notificaciones.entities.ports.canal_envio_port",
     "items": [
      "CanalEnvioPort"
     ],
     "t": "CanalEnvioPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de consulta de comisiones y destinatarios con email, dueño de BC Identidad.",
     "file": "src/notificaciones/entities/ports/comision_consulta_port.py",
     "grupo": "Salida",
     "id": "src.notificaciones.entities.ports.comision_consulta_port",
     "items": [
      "DestinatarioNotificacion",
      "ComisionConsultaPort"
     ],
     "t": "ComisionConsultaPort"
    },
    {
     "col": "salida",
     "d": "Adaptador SMTP del BC Notificaciones (`US-5.1.1`, `US-8.1.7`).",
     "file": "src/notificaciones/frameworks/adapters/smtp_canal_envio.py",
     "grupo": "Infraestructura",
     "id": "src.notificaciones.frameworks.adapters.smtp_canal_envio",
     "items": [
      "SmtpCanalEnvio"
     ],
     "t": "SmtpCanalEnvio"
    },
    {
     "col": "uc",
     "d": "Caso de uso: aviso por email de una actividad (apertura, cierre o eliminación), `US-RT-06`.",
     "file": "src/notificaciones/use_cases/avisar_actividad.py",
     "grupo": "Reacciones",
     "id": "src.notificaciones.use_cases.avisar_actividad",
     "items": [
      "AvisarActividadUseCase"
     ],
     "t": "avisar_actividad"
    }
   ],
   "nombre": "Notificaciones",
   "patron": "Invocado en proceso (sin API ni persistencia)",
   "resumen": "Avisos por correo al abrir y cerrar una actividad.",
   "tipo": "Generic",
   "veredictos": [
    [
     "Parcial",
     "Respeta la regla de dependencia, pero el centro está vacío: entities solo tiene contratos y un dato, sin reglas de negocio, y falta interface_adapters."
    ],
    [
     "No",
     "Los casos de uso no dependen de SMTP ni de Identidad: dependen de puertos que implementan los adaptadores."
    ],
    [
     "No",
     "ARQ_v1 la declaraba Event-driven, pero lo llaman directamente y esperan la respuesta: ADR-006 descartó el evento en memoria."
    ]
   ],
   "vista_doc": "14-componentes-notificaciones.md"
  },
  "trabajos_practicos": {
   "adr": "ADR-001 (Clean Architecture por BC) · ADR-028 · ADR-030 · ADR-044",
   "aristas": [
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.aplicaciones_router",
     "usa"
    ],
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.evaluaciones_router",
     "usa"
    ],
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.final_router",
     "usa"
    ],
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.grupos_router",
     "usa"
    ],
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.mis_trabajos_router",
     "usa"
    ],
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.reparto_router",
     "usa"
    ],
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.resumen_router",
     "usa"
    ],
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.revision_router",
     "usa"
    ],
    [
     "actor:web",
     "src.trabajos_practicos.frameworks.api.trabajos_practicos_router",
     "usa"
    ],
    [
     "src.shared.entities.ports.reloj",
     "src.shared.frameworks.reloj",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.calculo_final",
     "src.trabajos_practicos.entities.entregas_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.calculo_final",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.calculo_final",
     "src.trabajos_practicos.entities.evaluacion_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.calculo_final",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.calculo_final",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.docente_de_final",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.docente_de_final",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.docente_de_final",
     "src.trabajos_practicos.entities.final_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.entregas_de_la_comision",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.entregas_de_la_comision",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.entregas_de_la_comision",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "src.trabajos_practicos.entities.historial_de_evaluacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_final",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_final",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.evaluacion_final",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.final_del_grupo",
     "src.trabajos_practicos.entities.calculo_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.final_del_grupo",
     "src.trabajos_practicos.entities.entregas_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.final_del_grupo",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.final_del_grupo",
     "src.trabajos_practicos.entities.evaluacion_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.final_del_grupo",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.final_del_grupo",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.grupo",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "src.trabajos_practicos.entities.participantes",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.historial_de_evaluacion",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.nota_del_grupo",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.nota_del_grupo",
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.nota_del_grupo",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.nota_del_grupo",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "src.trabajos_practicos.entities.calculo_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "src.trabajos_practicos.entities.entregas_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "src.trabajos_practicos.entities.evaluacion_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.participantes",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.comisiones_port",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.comisiones_port",
     "src.trabajos_practicos.frameworks.adapters.comisiones_port_in_process",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.ports.evaluacion_repository_port",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.evaluacion_repository_port",
     "src.trabajos_practicos.entities.historial_de_evaluacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.evaluacion_repository_port",
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.ports.final_repository_port",
     "src.trabajos_practicos.entities.evaluacion_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.final_repository_port",
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.ports.grupo_repository_port",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.grupo_repository_port",
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.ports.inscripciones_port",
     "src.trabajos_practicos.frameworks.adapters.inscripciones_port_in_process",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.ports.materias_port",
     "src.trabajos_practicos.frameworks.adapters.materias_port_in_process",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.ports.participantes_port",
     "src.trabajos_practicos.entities.participantes",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.participantes_port",
     "src.trabajos_practicos.frameworks.adapters.participantes_port_in_process",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port",
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "implementa"
    ],
    [
     "src.trabajos_practicos.entities.resumen",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.resumen",
     "src.trabajos_practicos.entities.final_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.resumen",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.resumen",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.revision",
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.revision",
     "src.trabajos_practicos.entities.historial_de_evaluacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.revision",
     "src.trabajos_practicos.entities.nota_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.revision_final",
     "src.trabajos_practicos.entities.docente_de_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.revision_final",
     "src.trabajos_practicos.entities.evaluacion_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.revision_final",
     "src.trabajos_practicos.entities.final_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.tablero",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.tablero",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.tablero",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.tablero",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.entities.trabajo_practico",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.comisiones_port_in_process",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.fabricas",
     "externo:banco_preguntas:codigo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.fabricas",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.fabricas",
     "src.trabajos_practicos.frameworks.adapters.comisiones_port_in_process",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.fabricas",
     "src.trabajos_practicos.frameworks.adapters.inscripciones_port_in_process",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.fabricas",
     "src.trabajos_practicos.frameworks.adapters.materias_port_in_process",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.fabricas",
     "src.trabajos_practicos.frameworks.adapters.participantes_port_in_process",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.inscripciones_port_in_process",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.materias_port_in_process",
     "externo:banco_preguntas:codigo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.participantes_port_in_process",
     "externo:identidad:codigo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.adapters.participantes_port_in_process",
     "src.trabajos_practicos.entities.participantes",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.aplicaciones_router",
     "src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.aplicaciones_router",
     "src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.aplicaciones_router",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.evaluaciones_router",
     "src.trabajos_practicos.interface_adapters.controllers.evaluaciones_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.evaluaciones_router",
     "src.trabajos_practicos.interface_adapters.controllers.tablero_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.evaluaciones_router",
     "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.evaluaciones_router",
     "src.trabajos_practicos.interface_adapters.presenters.tablero_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.evaluaciones_router",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.final_router",
     "src.trabajos_practicos.interface_adapters.controllers.final_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.final_router",
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.final_router",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.grupos_router",
     "src.trabajos_practicos.interface_adapters.controllers.grupos_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.grupos_router",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.grupos_router",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.mis_trabajos_router",
     "src.trabajos_practicos.interface_adapters.controllers.mis_trabajos_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.mis_trabajos_router",
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.reparto_router",
     "src.trabajos_practicos.interface_adapters.controllers.reparto_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.reparto_router",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.reparto_router",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.resumen_router",
     "src.trabajos_practicos.interface_adapters.controllers.resumen_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.resumen_router",
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.resumen_router",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.revision_router",
     "src.trabajos_practicos.interface_adapters.controllers.revision_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.revision_router",
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.revision_router",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.trabajos_practicos_router",
     "src.trabajos_practicos.interface_adapters.controllers.entregas_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.trabajos_practicos_router",
     "src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.trabajos_practicos_router",
     "src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.api.trabajos_practicos_router",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "src.trabajos_practicos.entities.historial_de_evaluacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "tabla:trabajo_practico_evaluacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "tabla:trabajo_practico_evaluacion_docente",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "tabla:trabajo_practico_evaluacion_historial",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "tabla:trabajo_practico_evaluacion_integrante",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "tabla:trabajo_practico_evaluacion_valor",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "src.trabajos_practicos.entities.evaluacion_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "tabla:trabajo_practico_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "tabla:trabajo_practico_final_estudiante",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "tabla:trabajo_practico_final_historial",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "tabla:trabajo_practico_final_oral",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.final_repository",
     "tabla:trabajo_practico_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "tabla:trabajo_practico_entrega_docente",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "tabla:trabajo_practico_evaluacion_docente",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "tabla:trabajo_practico_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "tabla:trabajo_practico_grupo_docente",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "tabla:trabajo_practico_historial",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "tabla:trabajo_practico_integrante",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "tabla:trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "tabla:trabajo_practico_anulacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "tabla:trabajo_practico_aplicacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "tabla:trabajo_practico_criterio",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "tabla:trabajo_practico_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_anulacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_aplicacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_entrega_docente",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_evaluacion_docente",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_evaluacion_historial",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_evaluacion_integrante",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_final_estudiante",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_final_historial",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_grupo_docente",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_historial",
     "usa"
    ],
    [
     "src.trabajos_practicos.frameworks.repositories.uso_query",
     "tabla:trabajo_practico_integrante",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller",
     "src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller",
     "src.trabajos_practicos.use_cases.anular_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller",
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller",
     "src.trabajos_practicos.use_cases.usar_en_otra_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.entregas_controller",
     "src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.entregas_controller",
     "src.trabajos_practicos.use_cases.definir_entregas",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.entregas_controller",
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.entregas_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.evaluaciones_controller",
     "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.evaluaciones_controller",
     "src.trabajos_practicos.use_cases.evaluar",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.evaluaciones_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.final_controller",
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.final_controller",
     "src.trabajos_practicos.use_cases.cerrar_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.final_controller",
     "src.trabajos_practicos.use_cases.evaluar_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.final_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.grupos_controller",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.grupos_controller",
     "src.trabajos_practicos.use_cases.armar_grupos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.grupos_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.mis_trabajos_controller",
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.mis_trabajos_controller",
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.mis_trabajos_controller",
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.reparto_controller",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.reparto_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.reparto_controller",
     "src.trabajos_practicos.use_cases.repartir_grupos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.resumen_controller",
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.resumen_controller",
     "src.trabajos_practicos.use_cases.consultar_resumen",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.resumen_controller",
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.resumen_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.revision_controller",
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.revision_controller",
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.revision_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.tablero_controller",
     "src.trabajos_practicos.interface_adapters.presenters.tablero_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.tablero_controller",
     "src.trabajos_practicos.use_cases.consultar_tablero",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.tablero_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller",
     "src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller",
     "src.trabajos_practicos.use_cases.cambiar_trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller",
     "src.trabajos_practicos.use_cases.consultar_trabajos_practicos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller",
     "src.trabajos_practicos.use_cases.definir_trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller",
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "src.trabajos_practicos.entities.participantes",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "src.trabajos_practicos.entities.calculo_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "src.trabajos_practicos.entities.docente_de_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "src.trabajos_practicos.entities.evaluacion_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "src.trabajos_practicos.entities.final_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "src.trabajos_practicos.entities.revision_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.entities.calculo_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.notas_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.notas_presenter",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.entities.calculo_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.entities.docente_de_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.entities.final_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.entities.resumen",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.notas_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "src.trabajos_practicos.entities.historial_de_evaluacion",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "src.trabajos_practicos.entities.revision",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.notas_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.tablero_presenter",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.tablero_presenter",
     "src.trabajos_practicos.entities.tablero",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.tablero_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.tablero_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.tablero_presenter",
     "src.trabajos_practicos.interface_adapters.presenters.notas_presenter",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter",
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.anular_entrega",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.anular_entrega",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.anular_entrega",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.anular_entrega",
     "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.anular_entrega",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.anular_entrega",
     "src.trabajos_practicos.use_cases.permisos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.armar_grupos",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.armar_grupos",
     "src.trabajos_practicos.entities.ports.final_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.armar_grupos",
     "src.trabajos_practicos.use_cases.grupos_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.armar_grupos",
     "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.armar_grupos",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cambiar_trabajo_practico",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cambiar_trabajo_practico",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cambiar_trabajo_practico",
     "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cambiar_trabajo_practico",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cambiar_trabajo_practico",
     "src.trabajos_practicos.use_cases.permisos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "src.trabajos_practicos.entities.nota_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "src.trabajos_practicos.entities.notas",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "src.trabajos_practicos.entities.ports.evaluacion_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "src.trabajos_practicos.entities.ports.participantes_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "src.trabajos_practicos.entities.revision",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_entrega",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_final",
     "src.trabajos_practicos.entities.docente_de_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_final",
     "src.trabajos_practicos.entities.final_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_final",
     "src.trabajos_practicos.entities.ports.final_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_final",
     "src.trabajos_practicos.entities.ports.participantes_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_final",
     "src.trabajos_practicos.entities.revision_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_final",
     "src.trabajos_practicos.use_cases.finales_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.cerrar_final",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_resumen",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_resumen",
     "src.trabajos_practicos.entities.resumen",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_resumen",
     "src.trabajos_practicos.use_cases.finales_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_resumen",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_resumen",
     "src.trabajos_practicos.use_cases.permisos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_tablero",
     "src.trabajos_practicos.entities.ports.evaluacion_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_tablero",
     "src.trabajos_practicos.entities.tablero",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_tablero",
     "src.trabajos_practicos.use_cases.grupos_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_tablero",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_trabajos_practicos",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_trabajos_practicos",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_trabajos_practicos",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_trabajos_practicos",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.consultar_trabajos_practicos",
     "src.trabajos_practicos.use_cases.permisos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_entregas",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_entregas",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_entregas",
     "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_entregas",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_entregas",
     "src.trabajos_practicos.use_cases.permisos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_trabajo_practico",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_trabajo_practico",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_trabajo_practico",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.definir_trabajo_practico",
     "src.trabajos_practicos.use_cases.permisos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "src.trabajos_practicos.entities.ports.comisiones_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "src.trabajos_practicos.entities.ports.materias_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "src.trabajos_practicos.entities.nota_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "src.trabajos_practicos.entities.ports.evaluacion_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "src.trabajos_practicos.use_cases.grupos_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluar",
     "src.trabajos_practicos.entities.evaluacion_abierta",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluar",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluar",
     "src.trabajos_practicos.use_cases.evaluaciones_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluar",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluar_final",
     "src.trabajos_practicos.entities.docente_de_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluar_final",
     "src.trabajos_practicos.use_cases.finales_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.evaluar_final",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.docente_de_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.entregas_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.evaluacion_final",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.final_del_grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.ports.final_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.resumen",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.use_cases.grupos_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.finales_service",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.trabajos_practicos.entities.ports.grupo_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.trabajos_practicos.entities.ports.participantes_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.grupos_service",
     "src.trabajos_practicos.use_cases.permisos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "src.trabajos_practicos.entities.ports.comisiones_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "src.trabajos_practicos.entities.ports.final_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.entregas_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.notas_del_estudiante",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.ports.final_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.ports.grupo_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.ports.inscripciones_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.ports.participantes_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.mis_trabajos",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.pedidos",
     "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.pedidos",
     "src.trabajos_practicos.entities.grupo",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.pedidos",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.permisos",
     "src.trabajos_practicos.entities.errors",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.permisos",
     "src.trabajos_practicos.entities.ports.comisiones_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.permisos",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.permisos",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.permisos",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.repartir_grupos",
     "src.trabajos_practicos.entities.grupos_de_la_comision",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.repartir_grupos",
     "src.trabajos_practicos.entities.ports.evaluacion_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.repartir_grupos",
     "src.trabajos_practicos.use_cases.grupos_service",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.repartir_grupos",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.usar_en_otra_comision",
     "src.shared.entities.ports.reloj",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.usar_en_otra_comision",
     "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.usar_en_otra_comision",
     "src.trabajos_practicos.entities.trabajo_practico",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.usar_en_otra_comision",
     "src.trabajos_practicos.use_cases.pedidos",
     "usa"
    ],
    [
     "src.trabajos_practicos.use_cases.usar_en_otra_comision",
     "src.trabajos_practicos.use_cases.permisos",
     "usa"
    ]
   ],
   "cadenas": [
    {
     "pasos": [
      {
       "capa": "fw",
       "t": "Router"
      },
      {
       "capa": "ia",
       "t": "Controller"
      },
      {
       "capa": "uc",
       "t": "Caso de uso"
      },
      {
       "capa": "ent",
       "t": "Agregado"
      },
      {
       "capa": "ent",
       "t": "Puerto"
      },
      {
       "capa": "fw",
       "t": "Repositorio"
      },
      {
       "capa": "ext",
       "t": "Tablas"
      }
     ],
     "rotulo": "Pedido"
    }
   ],
   "desviaciones": [],
   "grupos": {
    "dominio": [
     "Errores",
     "Agregado"
    ],
    "puertos": [
     "Repositorios",
     "Hacia otros BC",
     "De shared/"
    ],
    "uc": [
     "Consultas",
     "Autorización",
     "Soporte compartido",
     "Comandos"
    ]
   },
   "identificada": "Clean Architecture",
   "nodos": [
    {
     "col": "actores",
     "d": "La aplicación web que consume la API del BC.",
     "grupo": "Usuarios",
     "id": "actor:web",
     "items": [],
     "s": "HTTP con JWT",
     "t": "Frontend React"
    },
    {
     "col": "dominio",
     "d": "Un docente frente a la evaluación final de un grupo: qué ve, qué carga y cuándo cierra.",
     "file": "src/trabajos_practicos/entities/docente_de_final.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.docente_de_final",
     "items": [
      "DocenteDeFinal"
     ],
     "t": "DocenteDeFinal"
    },
    {
     "col": "dominio",
     "d": "Las entregas evaluadas de una comisión: qué nota le cuenta a cada estudiante (`RF-33`).",
     "file": "src/trabajos_practicos/entities/entregas_de_la_comision.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.entregas_de_la_comision",
     "items": [
      "EntregasDelEstudiante",
      "EntregasDeLaComision"
     ],
     "t": "EntregasDeLaComision"
    },
    {
     "col": "dominio",
     "d": "La evaluación de un grupo, abierta por un docente, con las reglas de la rúbrica y el reparto.",
     "file": "src/trabajos_practicos/entities/evaluacion_abierta.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.evaluacion_abierta",
     "items": [
      "EvaluacionAbierta"
     ],
     "t": "EvaluacionAbierta"
    },
    {
     "col": "dominio",
     "d": "Agregado `EvaluacionDeEntrega`: lo que evaluó cada docente de un grupo en ella (`RF-30`).",
     "file": "src/trabajos_practicos/entities/evaluacion_de_entrega.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.evaluacion_de_entrega",
     "items": [
      "Valor",
      "EstadoDeEntrega",
      "EvaluacionDeDocente",
      "Cierre",
      "EvaluacionDeEntrega"
     ],
     "t": "EvaluacionDeEntrega"
    },
    {
     "col": "dominio",
     "d": "Agregado `EvaluacionFinal`: el oral de cada estudiante y el material de un grupo (`RF-32`).",
     "file": "src/trabajos_practicos/entities/evaluacion_final.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.evaluacion_final",
     "items": [
      "HechoFinal",
      "RenglonFinal",
      "FinalDeEstudiante",
      "EvaluacionFinal"
     ],
     "t": "EvaluacionFinal"
    },
    {
     "col": "dominio",
     "d": "La evaluación final de un grupo: la nota de cada integrante y qué falta (`RF-33`).",
     "file": "src/trabajos_practicos/entities/final_del_grupo.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.final_del_grupo",
     "items": [
      "EstadoDeFinal",
      "FinalDelGrupo"
     ],
     "t": "FinalDelGrupo"
    },
    {
     "col": "dominio",
     "d": "Agregado `Grupo`: integrantes, docentes que lo evalúan e historial (`RF-28`, `RF-29`).",
     "file": "src/trabajos_practicos/entities/grupo.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.grupo",
     "items": [
      "Hecho",
      "Firma",
      "Asignacion",
      "Renglon",
      "Grupo"
     ],
     "t": "Grupo"
    },
    {
     "col": "dominio",
     "d": "Los grupos de una comisión en conjunto: las reglas que un grupo solo no puede comprobar.",
     "file": "src/trabajos_practicos/entities/grupos_de_la_comision.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.grupos_de_la_comision",
     "items": [
      "GruposDeLaComision"
     ],
     "t": "GruposDeLaComision"
    },
    {
     "col": "dominio",
     "d": "La nota de un grupo en una entrega: quiénes la hacen, quién la ve, el cierre y la reapertura.",
     "file": "src/trabajos_practicos/entities/nota_del_grupo.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.nota_del_grupo",
     "items": [
      "NotaDelGrupo"
     ],
     "t": "NotaDelGrupo"
    },
    {
     "col": "dominio",
     "d": "Lo que un estudiante puede saber de un trabajo práctico: solo lo suyo y lo cerrado (`RF-34`).",
     "file": "src/trabajos_practicos/entities/notas_del_estudiante.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.notas_del_estudiante",
     "items": [
      "EstadoParaEstudiante",
      "TrabajoEnComision",
      "MiGrupo",
      "NotasDelEstudiante"
     ],
     "t": "NotasDelEstudiante"
    },
    {
     "col": "dominio",
     "d": "Quiénes están hoy en una comisión, según Identidad.",
     "file": "src/trabajos_practicos/entities/participantes.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.participantes",
     "items": [
      "Participantes"
     ],
     "t": "Participantes"
    },
    {
     "col": "dominio",
     "d": "Lo que se mira para decidir si se cierra la entrega de un grupo (`RF-31`).",
     "file": "src/trabajos_practicos/entities/revision.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.revision",
     "items": [
      "Revision"
     ],
     "t": "Revision"
    },
    {
     "col": "dominio",
     "d": "Lo que se mira para decidir si se cierra la nota final de un grupo (`RF-33`).",
     "file": "src/trabajos_practicos/entities/revision_final.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.revision_final",
     "items": [
      "RevisionFinal"
     ],
     "t": "RevisionFinal"
    },
    {
     "col": "dominio",
     "d": "Cómo va una entrega en una comisión: el estado de cada grupo para el docente que consulta.",
     "file": "src/trabajos_practicos/entities/tablero.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.tablero",
     "items": [
      "EstadoDeGrupo",
      "Tablero"
     ],
     "t": "Tablero"
    },
    {
     "col": "dominio",
     "d": "Agregado `TrabajoPractico`: entregas con rúbrica, pesos y comisiones que lo usan (`RF-27`).",
     "file": "src/trabajos_practicos/entities/trabajo_practico.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.trabajo_practico",
     "items": [
      "Pesos",
      "Criterio",
      "ContenidoDeEntrega",
      "Entrega",
      "Anulacion",
      "Aplicacion",
      "TrabajoPractico"
     ],
     "t": "TrabajoPractico"
    },
    {
     "col": "dominio",
     "d": "Cálculo de la nota final de un estudiante, con fracciones (`RF-33`, `RNF-EXAC-1`).",
     "file": "src/trabajos_practicos/entities/calculo_final.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.calculo_final",
     "items": [
      "Calculo",
      "ResultadoFinal"
     ],
     "t": "calculo_final"
    },
    {
     "col": "dominio",
     "d": "Errores de dominio del BC Trabajos prácticos.",
     "file": "src/trabajos_practicos/entities/errors.py",
     "grupo": "Errores",
     "id": "src.trabajos_practicos.entities.errors",
     "items": [
      "TrabajoPracticoNoExiste",
      "EntregaNoExiste",
      "ComisionNoExiste",
      "TrabajoNoAplicado",
      "DocenteNoEsDeLaMateria",
      "DocenteNoEsDeLaComision",
      "PesosInvalidos",
      "NombreVacio",
      "RubricaInvalida",
      "ComisionDeOtraMateria",
      "ComisionNoAdmiteCambios",
      "FiltroInvalido",
      "RubricaFija",
      "ComisionConTrabajo",
      "EntregaYaAnulada",
      "GrupoNoExiste",
      "SinEstudiantes",
      "EstudianteNoInscripto",
      "NoIntegraElGrupo",
      "DocenteAjeno",
      "SinDocentes",
      "YaTieneGrupo",
      "EvaluacionEmpezada",
      "UnicoIntegrante",
      "NoEvaluaAlGrupo",
      "CriteriosSinMarcar",
      "EntregaCerrada",
      "EntregaNoCerrada",
      "NotaCambiada",
      "FaltaTuEvaluacion",
      "RubricaCambiada",
      "NotaOralInvalida",
      "EstudianteNoIntegra",
      "NotaFinalCerrada",
      "NotaFinalNoCerrada",
      "NotasPendientes"
     ],
     "t": "errors"
    },
    {
     "col": "dominio",
     "d": "El historial de una evaluación: de solo agregar, desde que alguien confirma (`RNF-TRAZ-1`).",
     "file": "src/trabajos_practicos/entities/historial_de_evaluacion.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.historial_de_evaluacion",
     "items": [
      "HechoDeEvaluacion",
      "RenglonDeEvaluacion"
     ],
     "t": "historial_de_evaluacion"
    },
    {
     "col": "dominio",
     "d": "Cálculo de las notas de una entrega, con fracciones: no se pierde nada al promediar (`RF-31`).",
     "file": "src/trabajos_practicos/entities/notas.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.notas",
     "items": [],
     "t": "notas"
    },
    {
     "col": "dominio",
     "d": "El resumen de una comisión: las notas de todos los grupos y qué falta cerrar (`RF-33`).",
     "file": "src/trabajos_practicos/entities/resumen.py",
     "grupo": "Agregado",
     "id": "src.trabajos_practicos.entities.resumen",
     "items": [
      "EstadoEnResumen",
      "Casillero",
      "Pendiente",
      "ResumenDeLaComision"
     ],
     "t": "resumen"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI del uso de un trabajo práctico en las comisiones (`RF-27`).",
     "file": "src/trabajos_practicos/frameworks/api/aplicaciones_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.aplicaciones_router",
     "items": [
      "POST /trabajos-practicos/{trabajo_id}/aplicaciones",
      "POST /trabajos-practicos/{trabajo_id}/copias",
      "POST /trabajos-practicos/{trabajo_id}/aplicaciones/{comision_id}/anulaciones"
     ],
     "t": "aplicaciones_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI para evaluar a los grupos (`RF-30`).",
     "file": "src/trabajos_practicos/frameworks/api/evaluaciones_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.evaluaciones_router",
     "items": [
      "GET /trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/entregas/{entrega_id}/tablero",
      "GET /grupos/{grupo_id}/entregas/{entrega_id}/evaluacion",
      "PUT /grupos/{grupo_id}/entregas/{entrega_id}/evaluacion/criterios/{criterio_id}",
      "PUT /grupos/{grupo_id}/entregas/{entrega_id}/evaluacion/observacion",
      "POST /grupos/{grupo_id}/entregas/{entrega_id}/evaluacion/confirmacion"
     ],
     "t": "evaluaciones_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de la entrega final y la nota final de un grupo (`RF-32`, `RF-33`).",
     "file": "src/trabajos_practicos/frameworks/api/final_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.final_router",
     "items": [
      "GET /trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/final/tablero",
      "GET /grupos/{grupo_id}/final",
      "PUT /grupos/{grupo_id}/final/material",
      "PUT /grupos/{grupo_id}/final/orales/{estudiante_id}",
      "PUT /grupos/{grupo_id}/final/ausencias/{estudiante_id}",
      "DELETE /grupos/{grupo_id}/final/ausencias/{estudiante_id}",
      "POST /grupos/{grupo_id}/final/cierre",
      "POST /grupos/{grupo_id}/final/reapertura"
     ],
     "t": "final_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de los grupos de una comisión y sus integrantes (`RF-28`).",
     "file": "src/trabajos_practicos/frameworks/api/grupos_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.grupos_router",
     "items": [
      "GET /trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/grupos",
      "POST /trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/grupos",
      "POST /grupos/{grupo_id}/integrantes",
      "POST /grupos/{grupo_id}/cambios-de-grupo"
     ],
     "t": "grupos_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de los trabajos prácticos del estudiante (`RF-34`).",
     "file": "src/trabajos_practicos/frameworks/api/mis_trabajos_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.mis_trabajos_router",
     "items": [
      "GET /mis-trabajos-practicos",
      "GET /mis-trabajos-practicos/{trabajo_id}"
     ],
     "t": "mis_trabajos_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI de quién evalúa a cada grupo (`RF-29`).",
     "file": "src/trabajos_practicos/frameworks/api/reparto_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.reparto_router",
     "items": [
      "PUT /grupos/{grupo_id}/docentes",
      "PUT /grupos/{grupo_id}/entregas/{entrega_id}/docentes",
      "DELETE /grupos/{grupo_id}/entregas/{entrega_id}/docentes"
     ],
     "t": "reparto_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI del resumen de la comisión y de lo que falta cerrar (`RF-33`).",
     "file": "src/trabajos_practicos/frameworks/api/resumen_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.resumen_router",
     "items": [
      "GET /trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/resumen",
      "GET /trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/resumen.pdf",
      "GET /trabajos-practicos/comisiones/{comision_id}/pendientes"
     ],
     "t": "resumen_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI para revisar, cerrar y reabrir la entrega de un grupo (`RF-31`).",
     "file": "src/trabajos_practicos/frameworks/api/revision_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.revision_router",
     "items": [
      "GET /grupos/{grupo_id}/entregas/{entrega_id}/revision",
      "POST /grupos/{grupo_id}/entregas/{entrega_id}/cierre",
      "POST /grupos/{grupo_id}/entregas/{entrega_id}/reapertura"
     ],
     "t": "revision_router"
    },
    {
     "col": "entrada",
     "d": "Router FastAPI del trabajo práctico y sus entregas (`RF-27`).",
     "file": "src/trabajos_practicos/frameworks/api/trabajos_practicos_router.py",
     "grupo": "Routers",
     "id": "src.trabajos_practicos.frameworks.api.trabajos_practicos_router",
     "items": [
      "GET /trabajos-practicos",
      "POST /trabajos-practicos",
      "GET /trabajos-practicos/{trabajo_id}",
      "PATCH /trabajos-practicos/{trabajo_id}",
      "POST /trabajos-practicos/{trabajo_id}/entregas",
      "PUT /trabajos-practicos/{trabajo_id}/entregas/{entrega_id}"
     ],
     "t": "trabajos_practicos_router"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:banco_preguntas:codigo",
     "items": [
      "MateriasDeBanco"
     ],
     "s": "código interno",
     "t": "BC Banco de Preguntas"
    },
    {
     "col": "externos",
     "d": "Se accede a internos del proveedor: no publica una interfaz propia (AC-01).",
     "grupo": "Otros BC",
     "id": "externo:identidad:codigo",
     "items": [
      "ComisionesDeIdentidad",
      "CuentasDeIdentidad",
      "EstadoDeComisiones",
      "ParticipantesDeComision"
     ],
     "s": "código interno",
     "t": "BC Identidad"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico",
     "items": [],
     "s": "TrabajoPracticoModel",
     "t": "trabajo_practico"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_anulacion",
     "items": [],
     "s": "AnulacionModel",
     "t": "trabajo_practico_anulacion"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_aplicacion",
     "items": [],
     "s": "AplicacionModel",
     "t": "trabajo_practico_aplicacion"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_criterio",
     "items": [],
     "s": "CriterioModel",
     "t": "trabajo_practico_criterio"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_entrega",
     "items": [],
     "s": "EntregaModel",
     "t": "trabajo_practico_entrega"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_entrega_docente",
     "items": [],
     "s": "DocenteDeEntregaModel",
     "t": "trabajo_practico_entrega_docente"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_evaluacion",
     "items": [],
     "s": "EvaluacionModel",
     "t": "trabajo_practico_evaluacion"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_evaluacion_docente",
     "items": [],
     "s": "EvaluacionDocenteModel",
     "t": "trabajo_practico_evaluacion_docente"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_evaluacion_historial",
     "items": [],
     "s": "HistorialDeEvaluacionModel",
     "t": "trabajo_practico_evaluacion_historial"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_evaluacion_integrante",
     "items": [],
     "s": "IntegranteAlCierreModel",
     "t": "trabajo_practico_evaluacion_integrante"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_evaluacion_valor",
     "items": [],
     "s": "ValorModel",
     "t": "trabajo_practico_evaluacion_valor"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_final",
     "items": [],
     "s": "FinalModel",
     "t": "trabajo_practico_final"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_final_estudiante",
     "items": [],
     "s": "FinalEstudianteModel",
     "t": "trabajo_practico_final_estudiante"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_final_historial",
     "items": [],
     "s": "HistorialFinalModel",
     "t": "trabajo_practico_final_historial"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_final_oral",
     "items": [],
     "s": "OralModel",
     "t": "trabajo_practico_final_oral"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_grupo",
     "items": [],
     "s": "GrupoModel",
     "t": "trabajo_practico_grupo"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_grupo_docente",
     "items": [],
     "s": "DocenteDelGrupoModel",
     "t": "trabajo_practico_grupo_docente"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_historial",
     "items": [],
     "s": "HistorialModel",
     "t": "trabajo_practico_historial"
    },
    {
     "col": "externos",
     "d": "Tabla propia del BC, definida en src/trabajos_practicos/frameworks/db/models.py.",
     "grupo": "Tablas PostgreSQL",
     "id": "tabla:trabajo_practico_integrante",
     "items": [],
     "s": "IntegranteModel",
     "t": "trabajo_practico_integrante"
    },
    {
     "col": "ia",
     "d": "Controller del uso de un trabajo práctico en las comisiones.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/aplicaciones_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller",
     "items": [
      "AplicacionesController"
     ],
     "t": "AplicacionesController"
    },
    {
     "col": "ia",
     "d": "Controller de las entregas de un trabajo práctico.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/entregas_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.entregas_controller",
     "items": [
      "EntregasController"
     ],
     "t": "EntregasController"
    },
    {
     "col": "ia",
     "d": "Controller de la evaluación de un docente.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/evaluaciones_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.evaluaciones_controller",
     "items": [
      "EvaluacionesController"
     ],
     "t": "EvaluacionesController"
    },
    {
     "col": "ia",
     "d": "Controller de los grupos de una comisión y sus integrantes.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/grupos_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.grupos_controller",
     "items": [
      "GruposController"
     ],
     "t": "GruposController"
    },
    {
     "col": "ia",
     "d": "Controller de los trabajos prácticos del estudiante.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/mis_trabajos_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.mis_trabajos_controller",
     "items": [
      "MisTrabajosController"
     ],
     "t": "MisTrabajosController"
    },
    {
     "col": "ia",
     "d": "Presenter de las notas: con dos decimales y su nivel (`RF-31`).",
     "file": "src/trabajos_practicos/interface_adapters/presenters/notas_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.notas_presenter",
     "items": [
      "NotaSalida"
     ],
     "t": "NotaSalida"
    },
    {
     "col": "ia",
     "d": "Controller de quién evalúa a cada grupo.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/reparto_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.reparto_controller",
     "items": [
      "RepartoController"
     ],
     "t": "RepartoController"
    },
    {
     "col": "ia",
     "d": "Controller del resumen de la comisión.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/resumen_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.resumen_controller",
     "items": [
      "ResumenController"
     ],
     "t": "ResumenController"
    },
    {
     "col": "ia",
     "d": "Controller de la nota de un grupo en una entrega.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/revision_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.revision_controller",
     "items": [
      "RevisionController"
     ],
     "t": "RevisionController"
    },
    {
     "col": "ia",
     "d": "Controller del tablero de una entrega.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/tablero_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.tablero_controller",
     "items": [
      "TableroController"
     ],
     "t": "TableroController"
    },
    {
     "col": "ia",
     "d": "Controller del trabajo práctico: definirlo, consultarlo y cambiarlo.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/trabajos_practicos_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller",
     "items": [
      "TrabajosPracticosController"
     ],
     "t": "TrabajosPracticosController"
    },
    {
     "col": "ia",
     "d": "Presenter de la evaluación propia: de los demás docentes solo dice si confirmaron (`RF-30`).",
     "file": "src/trabajos_practicos/interface_adapters/presenters/evaluacion_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter",
     "items": [
      "DocenteQueEvaluaSalida",
      "CriterioMarcadoSalida",
      "EvaluacionSalida"
     ],
     "t": "evaluacion_presenter"
    },
    {
     "col": "ia",
     "d": "Controllers de la nota final de un grupo.",
     "file": "src/trabajos_practicos/interface_adapters/controllers/final_controller.py",
     "grupo": "Controllers",
     "id": "src.trabajos_practicos.interface_adapters.controllers.final_controller",
     "items": [
      "FinalController",
      "CargaFinalController"
     ],
     "t": "final_controller"
    },
    {
     "col": "ia",
     "d": "Presenter de la nota final: lo que un docente todavía no puede ver no sale del servidor.",
     "file": "src/trabajos_practicos/interface_adapters/presenters/final_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.final_presenter",
     "items": [
      "CalculoSalida",
      "NotaFinalSalida",
      "OralSalida",
      "FinalDeEstudianteSalida",
      "CambioFinalSalida",
      "FinalSalida",
      "GrupoDelTableroFinalSalida"
     ],
     "t": "final_presenter"
    },
    {
     "col": "ia",
     "d": "Presenter de los grupos (`ADR-031`): solo muestra a quienes hoy están en la comisión.",
     "file": "src/trabajos_practicos/interface_adapters/presenters/grupos_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.grupos_presenter",
     "items": [
      "PersonaSalida",
      "DocentesDeEntregaSalida",
      "GrupoSalida",
      "GruposSalida"
     ],
     "t": "grupos_presenter"
    },
    {
     "col": "ia",
     "d": "Presenter de las notas del estudiante: lo que no le corresponde no sale del servidor.",
     "file": "src/trabajos_practicos/interface_adapters/presenters/mis_trabajos_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter",
     "items": [
      "MiTrabajoEnListaSalida",
      "IntegranteSalida",
      "MiGrupoSalida",
      "MiCriterioSalida",
      "MiEntregaSalida",
      "MiNotaFinalSalida",
      "MiTrabajoSalida"
     ],
     "t": "mis_trabajos_presenter"
    },
    {
     "col": "ia",
     "d": "Presenter del resumen: las mismas notas para la pantalla y para el PDF.",
     "file": "src/trabajos_practicos/interface_adapters/presenters/resumen_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.resumen_presenter",
     "items": [
      "TotalesSalida",
      "EntregaDelResumenSalida",
      "CasilleroSalida",
      "GrupoDelResumenSalida",
      "EstudianteDelResumenSalida",
      "ResumenSalida",
      "PendienteSalida"
     ],
     "t": "resumen_presenter"
    },
    {
     "col": "ia",
     "d": "Presenter de la revisión: quien todavía no ve las notas recibe solo quiénes confirmaron.",
     "file": "src/trabajos_practicos/interface_adapters/presenters/revision_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.revision_presenter",
     "items": [
      "ValorDeDocenteSalida",
      "CriterioRevisadoSalida",
      "NotaDeDocenteSalida",
      "CambioSalida",
      "NotasDeEntregaSalida",
      "RevisionSalida"
     ],
     "t": "revision_presenter"
    },
    {
     "col": "ia",
     "d": "Presenter del tablero: el estado de cada grupo, con su nota solo si está cerrada.",
     "file": "src/trabajos_practicos/interface_adapters/presenters/tablero_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.tablero_presenter",
     "items": [
      "GrupoDelTableroSalida",
      "TableroSalida"
     ],
     "t": "tablero_presenter"
    },
    {
     "col": "ia",
     "d": "Presenter de Trabajos prácticos (`ADR-031`): entidades -> tipos de salida de la API.",
     "file": "src/trabajos_practicos/interface_adapters/presenters/trabajo_practico_presenter.py",
     "grupo": "Presenters",
     "id": "src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter",
     "items": [
      "PesosSalida",
      "CriterioSalida",
      "EntregaSalida",
      "AplicacionSalida",
      "TrabajoPracticoSalida",
      "TrabajoPracticoResumenSalida"
     ],
     "t": "trabajo_practico_presenter"
    },
    {
     "col": "puertos",
     "d": "Puerto con el que Trabajos prácticos consulta las comisiones de Identidad (`ADR-044`).",
     "file": "src/trabajos_practicos/entities/ports/comisiones_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.trabajos_practicos.entities.ports.comisiones_port",
     "items": [
      "DatosDeComision",
      "ComisionesPort"
     ],
     "t": "ComisionesPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia del agregado `EvaluacionDeEntrega`.",
     "file": "src/trabajos_practicos/entities/ports/evaluacion_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.entities.ports.evaluacion_repository_port",
     "items": [
      "EvaluacionRepositoryPort"
     ],
     "t": "EvaluacionRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia del agregado `EvaluacionFinal`.",
     "file": "src/trabajos_practicos/entities/ports/final_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.entities.ports.final_repository_port",
     "items": [
      "GrupoConFinalCerrada",
      "FinalRepositoryPort"
     ],
     "t": "FinalRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia del agregado `Grupo`.",
     "file": "src/trabajos_practicos/entities/ports/grupo_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.entities.ports.grupo_repository_port",
     "items": [
      "LugarDelGrupo",
      "GrupoRepositoryPort"
     ],
     "t": "GrupoRepositoryPort"
    },
    {
     "col": "puertos",
     "d": "Puerto con el que Trabajos prácticos consulta qué cursa un estudiante (`ADR-044`).",
     "file": "src/trabajos_practicos/entities/ports/inscripciones_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.trabajos_practicos.entities.ports.inscripciones_port",
     "items": [
      "InscripcionesPort"
     ],
     "t": "InscripcionesPort"
    },
    {
     "col": "puertos",
     "d": "Puerto con el que Trabajos prácticos consulta las materias de Banco de Preguntas (`ADR-044`).",
     "file": "src/trabajos_practicos/entities/ports/materias_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.trabajos_practicos.entities.ports.materias_port",
     "items": [
      "MateriasPort"
     ],
     "t": "MateriasPort"
    },
    {
     "col": "puertos",
     "d": "Puerto con el que Trabajos prácticos consulta quiénes están en una comisión (`ADR-044`).",
     "file": "src/trabajos_practicos/entities/ports/participantes_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.trabajos_practicos.entities.ports.participantes_port",
     "items": [
      "ParticipantesPort"
     ],
     "t": "ParticipantesPort"
    },
    {
     "col": "puertos",
     "d": "Puerto del reloj: la hora de un hecho se toma una sola vez y se pasa al dominio (`ADR-002`).",
     "file": "src/shared/entities/ports/reloj.py",
     "grupo": "De shared/",
     "id": "src.shared.entities.ports.reloj",
     "items": [
      "Reloj"
     ],
     "t": "Reloj"
    },
    {
     "col": "puertos",
     "d": "Puerto para leer de una vez todo lo evaluado, que es lo que necesita la nota final.",
     "file": "src/trabajos_practicos/entities/ports/todas_las_evaluaciones_port.py",
     "grupo": "Hacia otros BC",
     "id": "src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port",
     "items": [
      "TodasLasEvaluacionesPort"
     ],
     "t": "TodasLasEvaluacionesPort"
    },
    {
     "col": "puertos",
     "d": "Puerto de persistencia del agregado `TrabajoPractico`.",
     "file": "src/trabajos_practicos/entities/ports/trabajo_practico_repository_port.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.entities.ports.trabajo_practico_repository_port",
     "items": [
      "TrabajoPracticoRepositoryPort"
     ],
     "t": "TrabajoPracticoRepositoryPort"
    },
    {
     "col": "salida",
     "d": "Adaptador de `ComisionesPort` — llamada in-process a Identidad por su interfaz pública.",
     "file": "src/trabajos_practicos/frameworks/adapters/comisiones_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.trabajos_practicos.frameworks.adapters.comisiones_port_in_process",
     "items": [
      "ComisionesPortInProcess"
     ],
     "t": "ComisionesPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `InscripcionesPort` — llamada in-process a Identidad por su interfaz pública.",
     "file": "src/trabajos_practicos/frameworks/adapters/inscripciones_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.trabajos_practicos.frameworks.adapters.inscripciones_port_in_process",
     "items": [
      "InscripcionesPortInProcess"
     ],
     "t": "InscripcionesPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `MateriasPort` — llamada in-process a Banco por su interfaz pública.",
     "file": "src/trabajos_practicos/frameworks/adapters/materias_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.trabajos_practicos.frameworks.adapters.materias_port_in_process",
     "items": [
      "MateriasPortInProcess"
     ],
     "t": "MateriasPortInProcess"
    },
    {
     "col": "salida",
     "d": "Adaptador de `ParticipantesPort` — llamada in-process a Identidad por su interfaz pública.",
     "file": "src/trabajos_practicos/frameworks/adapters/participantes_port_in_process.py",
     "grupo": "Adaptadores a otros BC",
     "id": "src.trabajos_practicos.frameworks.adapters.participantes_port_in_process",
     "items": [
      "ParticipantesPortInProcess"
     ],
     "t": "ParticipantesPortInProcess"
    },
    {
     "col": "salida",
     "d": "Implementación del puerto `Reloj` sobre el reloj del sistema.",
     "file": "src/shared/frameworks/reloj.py",
     "grupo": "De shared/",
     "id": "src.shared.frameworks.reloj",
     "items": [
      "RelojDelSistema"
     ],
     "t": "RelojDelSistema"
    },
    {
     "col": "salida",
     "d": "Repositorio SQLAlchemy del agregado `EvaluacionFinal` y de su historial.",
     "file": "src/trabajos_practicos/frameworks/repositories/final_repository.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.frameworks.repositories.final_repository",
     "items": [
      "SQLAlchemyFinalRepository"
     ],
     "t": "SQLAlchemyFinalRepository"
    },
    {
     "col": "salida",
     "d": "Repositorio SQLAlchemy del agregado `Grupo` y de su historial.",
     "file": "src/trabajos_practicos/frameworks/repositories/grupo_repository.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.frameworks.repositories.grupo_repository",
     "items": [
      "SQLAlchemyGrupoRepository"
     ],
     "t": "SQLAlchemyGrupoRepository"
    },
    {
     "col": "salida",
     "d": "Repositorio SQLAlchemy del agregado `TrabajoPractico`.",
     "file": "src/trabajos_practicos/frameworks/repositories/trabajo_practico_repository.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository",
     "items": [
      "SQLAlchemyTrabajoPracticoRepository"
     ],
     "t": "SQLAlchemyTrabajoPracticoRepository"
    },
    {
     "col": "salida",
     "d": "Repositorio SQLAlchemy del agregado `EvaluacionDeEntrega` y de su historial.",
     "file": "src/trabajos_practicos/frameworks/repositories/evaluacion_repository.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.frameworks.repositories.evaluacion_repository",
     "items": [
      "SQLAlchemyEvaluacionRepository",
      "SQLAlchemyTodasLasEvaluaciones"
     ],
     "t": "evaluacion_repository"
    },
    {
     "col": "salida",
     "d": "Arma los adaptadores hacia otros contextos sobre una sesión.",
     "file": "src/trabajos_practicos/frameworks/adapters/fabricas.py",
     "grupo": "Infraestructura",
     "id": "src.trabajos_practicos.frameworks.adapters.fabricas",
     "items": [],
     "t": "fabricas"
    },
    {
     "col": "salida",
     "d": "Lecturas para la interfaz pública: qué comisiones, materias y cuentas usan.",
     "file": "src/trabajos_practicos/frameworks/repositories/uso_query.py",
     "grupo": "Repositorios",
     "id": "src.trabajos_practicos.frameworks.repositories.uso_query",
     "items": [],
     "t": "uso_query"
    },
    {
     "col": "uc",
     "d": "Caso de uso para anular una entrega en una comisión (`RF-27`).",
     "file": "src/trabajos_practicos/use_cases/anular_entrega.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.anular_entrega",
     "items": [
      "AnularEntregaUseCase"
     ],
     "t": "anular_entrega"
    },
    {
     "col": "uc",
     "d": "Casos de uso sobre los integrantes: consultar, armar, sumar y cambiar de grupo (`RF-28`).",
     "file": "src/trabajos_practicos/use_cases/armar_grupos.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.armar_grupos",
     "items": [
      "ConsultarGruposUseCase",
      "ArmarGrupoUseCase",
      "SumarEstudiantesUseCase",
      "CambiarDeGrupoUseCase"
     ],
     "t": "armar_grupos"
    },
    {
     "col": "uc",
     "d": "Caso de uso: cambiar el nombre y los pesos de un trabajo práctico.",
     "file": "src/trabajos_practicos/use_cases/cambiar_trabajo_practico.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.cambiar_trabajo_practico",
     "items": [
      "CambiarTrabajoPracticoUseCase"
     ],
     "t": "cambiar_trabajo_practico"
    },
    {
     "col": "uc",
     "d": "Casos de uso para revisar la nota de un grupo, cerrarla y reabrirla (`RF-31`).",
     "file": "src/trabajos_practicos/use_cases/cerrar_entrega.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.cerrar_entrega",
     "items": [
      "ConsultarRevisionUseCase",
      "CerrarEntregaUseCase",
      "ReabrirEntregaUseCase"
     ],
     "t": "cerrar_entrega"
    },
    {
     "col": "uc",
     "d": "Casos de uso para revisar la nota final de un grupo, cerrarla y reabrirla (`RF-33`).",
     "file": "src/trabajos_practicos/use_cases/cerrar_final.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.cerrar_final",
     "items": [
      "ConsultarFinalUseCase",
      "ConsultarTableroFinalUseCase",
      "CerrarFinalUseCase",
      "ReabrirFinalUseCase"
     ],
     "t": "cerrar_final"
    },
    {
     "col": "uc",
     "d": "Casos de uso del resumen de la comisión y de lo que falta cerrar (`RF-33`).",
     "file": "src/trabajos_practicos/use_cases/consultar_resumen.py",
     "grupo": "Consultas",
     "id": "src.trabajos_practicos.use_cases.consultar_resumen",
     "items": [
      "ConsultarResumenUseCase",
      "ConsultarPendientesUseCase"
     ],
     "t": "consultar_resumen"
    },
    {
     "col": "uc",
     "d": "Caso de uso del tablero: cómo va cada grupo de la comisión en una entrega.",
     "file": "src/trabajos_practicos/use_cases/consultar_tablero.py",
     "grupo": "Consultas",
     "id": "src.trabajos_practicos.use_cases.consultar_tablero",
     "items": [
      "ConsultarTableroUseCase"
     ],
     "t": "consultar_tablero"
    },
    {
     "col": "uc",
     "d": "Casos de uso de consulta: el listado y el detalle de los trabajos prácticos.",
     "file": "src/trabajos_practicos/use_cases/consultar_trabajos_practicos.py",
     "grupo": "Consultas",
     "id": "src.trabajos_practicos.use_cases.consultar_trabajos_practicos",
     "items": [
      "ListarTrabajosPracticosUseCase",
      "ObtenerTrabajoPracticoUseCase"
     ],
     "t": "consultar_trabajos_practicos"
    },
    {
     "col": "uc",
     "d": "Casos de uso sobre las entregas: agregar y cambiar.",
     "file": "src/trabajos_practicos/use_cases/definir_entregas.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.definir_entregas",
     "items": [
      "AgregarEntregaUseCase",
      "CambiarEntregaUseCase"
     ],
     "t": "definir_entregas"
    },
    {
     "col": "uc",
     "d": "Caso de uso: definir el trabajo práctico de una comisión.",
     "file": "src/trabajos_practicos/use_cases/definir_trabajo_practico.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.definir_trabajo_practico",
     "items": [
      "DefinirTrabajoPracticoUseCase"
     ],
     "t": "definir_trabajo_practico"
    },
    {
     "col": "uc",
     "d": "Completa un trabajo práctico con los datos de otros contextos que muestra la pantalla.",
     "file": "src/trabajos_practicos/use_cases/detalle_de_trabajo.py",
     "grupo": "Soporte compartido",
     "id": "src.trabajos_practicos.use_cases.detalle_de_trabajo",
     "items": [
      "DetalleDeTrabajo",
      "DetalleDeTrabajoService"
     ],
     "t": "detalle_de_trabajo"
    },
    {
     "col": "uc",
     "d": "Abre la evaluación de un grupo para un docente, con el bloqueo que necesita, y la guarda.",
     "file": "src/trabajos_practicos/use_cases/evaluaciones_service.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.evaluaciones_service",
     "items": [
      "EvaluacionesService"
     ],
     "t": "evaluaciones_service"
    },
    {
     "col": "uc",
     "d": "Casos de uso para evaluar a un grupo: ver lo propio, marcar, anotar y confirmar (`RF-30`).",
     "file": "src/trabajos_practicos/use_cases/evaluar.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.evaluar",
     "items": [
      "ConsultarEvaluacionUseCase",
      "MarcarCriterioUseCase",
      "AnotarObservacionUseCase",
      "ConfirmarEvaluacionUseCase"
     ],
     "t": "evaluar"
    },
    {
     "col": "uc",
     "d": "Casos de uso para cargar la entrega final: el material, los orales y las ausencias (`RF-32`).",
     "file": "src/trabajos_practicos/use_cases/evaluar_final.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.evaluar_final",
     "items": [
      "EvaluarMaterialUseCase",
      "PonerOralUseCase",
      "MarcarAusenciaUseCase"
     ],
     "t": "evaluar_final"
    },
    {
     "col": "uc",
     "d": "Abre la evaluación final de un grupo para un docente, con el bloqueo que necesita.",
     "file": "src/trabajos_practicos/use_cases/finales_service.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.finales_service",
     "items": [
      "FinalesService"
     ],
     "t": "finales_service"
    },
    {
     "col": "uc",
     "d": "Abre los grupos de una comisión para un docente de ella y guarda lo que cambia.",
     "file": "src/trabajos_practicos/use_cases/grupos_service.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.grupos_service",
     "items": [
      "GruposService"
     ],
     "t": "grupos_service"
    },
    {
     "col": "uc",
     "d": "Impide los cambios que afectarían una nota final cerrada (INV-TP-19 e INV-TP-20).",
     "file": "src/trabajos_practicos/use_cases/guarda_de_nota_final.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.guarda_de_nota_final",
     "items": [
      "GuardaDeNotaFinal"
     ],
     "t": "guarda_de_nota_final"
    },
    {
     "col": "uc",
     "d": "Casos de uso del estudiante: sus trabajos prácticos y sus notas (`RF-34`).",
     "file": "src/trabajos_practicos/use_cases/mis_trabajos.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.mis_trabajos",
     "items": [
      "ListarMisTrabajosUseCase",
      "GrupoDelEstudianteService",
      "VerMiTrabajoUseCase"
     ],
     "t": "mis_trabajos"
    },
    {
     "col": "uc",
     "d": "Lo que un docente pide sobre un trabajo práctico, en un solo objeto.",
     "file": "src/trabajos_practicos/use_cases/pedidos.py",
     "grupo": "Soporte compartido",
     "id": "src.trabajos_practicos.use_cases.pedidos",
     "items": [
      "PedidoSobreTrabajo",
      "PedidoEnComision",
      "PedidoDeEntrega",
      "PedidoSobreGrupo",
      "PedidoDeArmar",
      "PedidoDeSumar",
      "PedidoDeCambioDeGrupo",
      "PedidoDeDocentes",
      "PedidoDeEvaluacion",
      "PedidoDeMarca",
      "PedidoDeObservacion",
      "PedidoDeCierre",
      "PedidoDeMaterial",
      "PedidoDeOral",
      "PedidoDeAusencia",
      "PedidoDeCierreFinal"
     ],
     "t": "pedidos"
    },
    {
     "col": "uc",
     "d": "Quién puede consultar o cambiar un trabajo práctico, y cuándo (`US-14.1.1` §B).",
     "file": "src/trabajos_practicos/use_cases/permisos.py",
     "grupo": "Autorización",
     "id": "src.trabajos_practicos.use_cases.permisos",
     "items": [
      "PermisosDeComision",
      "PermisosDeTrabajo"
     ],
     "t": "permisos"
    },
    {
     "col": "uc",
     "d": "Casos de uso sobre quién evalúa a cada grupo (`RF-29`).",
     "file": "src/trabajos_practicos/use_cases/repartir_grupos.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.repartir_grupos",
     "items": [
      "AsignarDocentesUseCase",
      "QuitarCambioDeDocentesUseCase"
     ],
     "t": "repartir_grupos"
    },
    {
     "col": "uc",
     "d": "Casos de uso para llevar un trabajo práctico a otra comisión: el mismo, o una copia.",
     "file": "src/trabajos_practicos/use_cases/usar_en_otra_comision.py",
     "grupo": "Comandos",
     "id": "src.trabajos_practicos.use_cases.usar_en_otra_comision",
     "items": [
      "AplicarAComisionUseCase",
      "CopiarTrabajoPracticoUseCase"
     ],
     "t": "usar_en_otra_comision"
    }
   ],
   "nombre": "Trabajos Prácticos",
   "patron": "Estado + repositorios",
   "resumen": "Trabajos prácticos por comisión: entregas, rúbricas y pesos de la nota.",
   "tipo": "Supporting",
   "veredictos": [
    [
     "Sí",
     "Cuatro capas completas; el repositorio y los otros BC, detrás de puertos."
    ],
    [
     "No",
     "Hay capas, pero la persistencia no está debajo del dominio: el dominio define puertos y frameworks los implementa (inversión de dependencia)."
    ],
    [
     "No",
     "Guarda el estado en tablas y no emite eventos (ADR-044)."
    ]
   ],
   "vista_doc": "15-componentes-trabajos-practicos.md"
  }
 },
 "estilos": [
  "Clean Architecture",
  "Capas (clásica)",
  "Event-Driven"
 ],
 "mapa": {
  "bc": {
   "actividad_evaluativa": {
    "capas": {
     "entities": 33,
     "frameworks": 26,
     "interface_adapters": 19,
     "use_cases": 41
    },
    "persistencia": "Event Sourcing",
    "shared": 50,
    "shared_usa": [
     "ALTO_LINEA",
     "AZUL",
     "Base",
     "CUENTA_ACTIVA",
     "Conflicto",
     "DocumentoPdf",
     "FAMILIA",
     "GRIS",
     "JWTExpirado",
     "JWTInvalido",
     "JWTIssuerPort",
     "JWTPayload",
     "LINEA",
     "MARGEN",
     "NoAutorizado",
     "NoEncontrado",
     "PyJWTIssuer",
     "ROJO",
     "ReglaViolada",
     "Reloj",
     "RelojDelSistema",
     "SIN_DATO",
     "SessionDep",
     "SessionLocal",
     "TipoPerfil",
     "VERDE",
     "alto_de",
     "build_get_current_user",
     "get_cuenta_activa_port",
     "hora_argentina",
     "require_rol"
    ],
    "sigla": "ES"
   },
   "analytics": {
    "capas": {
     "entities": 16,
     "frameworks": 14,
     "interface_adapters": 7,
     "use_cases": 16
    },
    "persistencia": "Solo lectura",
    "shared": 18,
    "shared_usa": [
     "ALTO_LINEA",
     "AZUL",
     "Base",
     "Conflicto",
     "DocumentoPdf",
     "FAMILIA",
     "GRIS",
     "JWTIssuerPort",
     "JWTPayload",
     "LINEA",
     "MARGEN",
     "NoAutorizado",
     "NoEncontrado",
     "PyJWTIssuer",
     "ReglaViolada",
     "Reloj",
     "RelojDelSistema",
     "SIN_DATO",
     "SessionDep",
     "TEXTO",
     "TipoPerfil",
     "build_get_current_user",
     "get_cuenta_activa_port",
     "hora_argentina",
     "require_rol"
    ],
    "sigla": "LECT"
   },
   "banco_preguntas": {
    "capas": {
     "entities": 18,
     "frameworks": 14,
     "interface_adapters": 11,
     "use_cases": 15
    },
    "persistencia": "Estado en tablas",
    "shared": 17,
    "shared_usa": [
     "Base",
     "Conexion",
     "Conflicto",
     "JWTIssuerPort",
     "JWTPayload",
     "NoAutorizado",
     "NoEncontrado",
     "PyJWTIssuer",
     "ReglaViolada",
     "SessionDep",
     "TipoPerfil",
     "build_get_current_user",
     "get_cuenta_activa_port",
     "require_rol",
     "unidad_de_trabajo"
    ],
    "sigla": "CRUD"
   },
   "identidad": {
    "capas": {
     "entities": 27,
     "frameworks": 37,
     "interface_adapters": 16,
     "use_cases": 42
    },
    "persistencia": "Estado en tablas",
    "shared": 49,
    "shared_usa": [
     "Base",
     "Conexion",
     "Conflicto",
     "JWT",
     "JWTIssuerPort",
     "JWTPayload",
     "NoAutenticado",
     "NoAutorizado",
     "NoEncontrado",
     "PyJWTIssuer",
     "ReglaViolada",
     "Reloj",
     "RelojDelSistema",
     "SessionDep",
     "TipoPerfil",
     "build_get_current_user",
     "get_cuenta_activa_port",
     "require_rol",
     "unidad_de_trabajo"
    ],
    "sigla": "CRUD"
   },
   "notificaciones": {
    "capas": {
     "entities": 4,
     "frameworks": 2,
     "interface_adapters": 0,
     "use_cases": 1
    },
    "persistencia": "Sin persistencia",
    "shared": 4,
    "shared_usa": [
     "Conexion",
     "enviar_email",
     "hora_argentina",
     "obtener_despachador"
    ],
    "sigla": "—"
   },
   "trabajos_practicos": {
    "capas": {
     "entities": 29,
     "frameworks": 30,
     "interface_adapters": 20,
     "use_cases": 22
    },
    "persistencia": "Estado en tablas",
    "shared": 20,
    "shared_usa": [
     "ALTO_LINEA",
     "AZUL",
     "Base",
     "Conflicto",
     "DocumentoPdf",
     "FAMILIA",
     "GRIS",
     "JWTIssuerPort",
     "JWTPayload",
     "LINEA",
     "MARGEN",
     "NoAutorizado",
     "NoEncontrado",
     "PyJWTIssuer",
     "ReglaViolada",
     "Reloj",
     "RelojDelSistema",
     "SIN_DATO",
     "SessionDep",
     "TEXTO",
     "TipoPerfil",
     "build_get_current_user",
     "get_cuenta_activa_port",
     "hora_argentina",
     "require_rol"
    ],
    "sigla": "CRUD"
   }
  },
  "shared": {
   "entities": 7,
   "frameworks": 12,
   "interface_adapters": 2,
   "use_cases": 0
  }
 },
 "orden": [
  "actividad_evaluativa",
  "trabajos_practicos",
  "identidad",
  "banco_preguntas",
  "analytics",
  "notificaciones"
 ],
 "relaciones": [
  {
   "adaptadores": [
    "src/identidad/frameworks/adapters/canal_recuperacion_port_in_process.py"
   ],
   "consumidor": "identidad",
   "datos": false,
   "declarado": "Customer-Supplier",
   "nota": "Usa un envío genérico: destinatario, asunto y cuerpo.",
   "observado": "Customer-Supplier",
   "proveedor": "notificaciones",
   "puertos": [
    "CanalRecuperacionPort"
   ],
   "usa": [
    "EmailsDeNotificaciones (otro)"
   ]
  },
  {
   "adaptadores": [
    "src/banco_preguntas/frameworks/adapters/comision_consulta_port_in_process.py"
   ],
   "consumidor": "banco_preguntas",
   "datos": false,
   "declarado": "Customer-Supplier",
   "nota": "Dos preguntas sobre comisiones y docentes: cruzan booleanos.",
   "observado": "Customer-Supplier",
   "proveedor": "identidad",
   "puertos": [
    "ComisionConsultaPort"
   ],
   "usa": [
    "ComisionesDeIdentidad (otro)"
   ]
  },
  {
   "adaptadores": [
    "src/actividad_evaluativa/frameworks/adapters/materia_consulta_port_in_process.py",
    "src/actividad_evaluativa/frameworks/adapters/pregunta_consulta_port_in_process.py"
   ],
   "consumidor": "actividad_evaluativa",
   "datos": false,
   "declarado": "Customer-Supplier",
   "nota": "Convierte preguntas en corrección, contenido y niveles propios, y los errores de Banco en errores propios.",
   "observado": "ACL",
   "proveedor": "banco_preguntas",
   "puertos": [
    "MateriaConsultaPort",
    "PreguntaConsultaPort"
   ],
   "usa": [
    "MateriasDeBanco (otro)",
    "PreguntasDeBanco (otro)",
    "RespuestaNoCorregible (otro)"
   ]
  },
  {
   "adaptadores": [
    "src/actividad_evaluativa/frameworks/adapters/comision_consulta_port_in_process.py",
    "src/actividad_evaluativa/frameworks/adapters/estudiante_consulta_port_in_process.py"
   ],
   "consumidor": "actividad_evaluativa",
   "datos": false,
   "declarado": "Customer-Supplier",
   "nota": "Cruzan ids, nombres y booleanos.",
   "observado": "Customer-Supplier",
   "proveedor": "identidad",
   "puertos": [
    "ComisionConsultaPort",
    "EstudianteConsultaPort"
   ],
   "usa": [
    "ComisionesDeIdentidad (otro)",
    "CuentasDeIdentidad (otro)"
   ]
  },
  {
   "adaptadores": [
    "src/actividad_evaluativa/frameworks/adapters/notificacion_port_in_process.py"
   ],
   "consumidor": "actividad_evaluativa",
   "datos": false,
   "declarado": "Customer-Supplier",
   "nota": "Notificaciones ofrece los avisos que este BC necesita; cruzan los datos del aviso (ADR-006).",
   "observado": "Customer-Supplier",
   "proveedor": "notificaciones",
   "puertos": [
    "NotificacionPort"
   ],
   "usa": [
    "AvisosDeNotificaciones (otro)"
   ]
  },
  {
   "adaptadores": [
    "src/trabajos_practicos/frameworks/adapters/comisiones_port_in_process.py",
    "src/trabajos_practicos/frameworks/adapters/fabricas.py",
    "src/trabajos_practicos/frameworks/adapters/inscripciones_port_in_process.py",
    "src/trabajos_practicos/frameworks/adapters/participantes_port_in_process.py"
   ],
   "consumidor": "trabajos_practicos",
   "datos": false,
   "declarado": "Customer-Supplier",
   "nota": "Pregunta por el estado y los docentes de una comisión: cruzan ids, horarios y booleanos.",
   "observado": "Customer-Supplier",
   "proveedor": "identidad",
   "puertos": [
    "ComisionesPort",
    "InscripcionesPort",
    "ParticipantesPort"
   ],
   "usa": [
    "ComisionesDeIdentidad (otro)",
    "CuentasDeIdentidad (otro)",
    "EstadoDeComisiones (otro)",
    "ParticipantesDeComision (otro)"
   ]
  },
  {
   "adaptadores": [
    "src/trabajos_practicos/frameworks/adapters/fabricas.py",
    "src/trabajos_practicos/frameworks/adapters/materias_port_in_process.py"
   ],
   "consumidor": "trabajos_practicos",
   "datos": false,
   "declarado": "Customer-Supplier",
   "nota": "Pide el nombre de la materia.",
   "observado": "Customer-Supplier",
   "proveedor": "banco_preguntas",
   "puertos": [
    "MateriasPort"
   ],
   "usa": [
    "MateriasDeBanco (otro)"
   ]
  },
  {
   "adaptadores": [
    "src/analytics/frameworks/adapters/comision_consulta_port_in_process.py",
    "src/analytics/frameworks/adapters/estudiante_consulta_port_in_process.py"
   ],
   "consumidor": "analytics",
   "datos": false,
   "declarado": "Customer-Supplier",
   "nota": "Pide comisiones y estudiantes: cruzan ids, nombres y horarios.",
   "observado": "Customer-Supplier",
   "proveedor": "identidad",
   "puertos": [
    "ComisionConsultaPort",
    "EstudianteConsultaPort"
   ],
   "usa": [
    "ComisionesDeIdentidad (otro)",
    "CuentasDeIdentidad (otro)"
   ]
  },
  {
   "adaptadores": [
    "src/analytics/frameworks/adapters/evaluacion_desempeno_consulta_port_in_process.py",
    "src/analytics/frameworks/adapters/sesion_en_vivo_desempeno_consulta_port_in_process.py"
   ],
   "consumidor": "analytics",
   "datos": true,
   "declarado": "Conformist",
   "nota": "Lee las tablas, interpreta el contenido de los eventos y reconstruye los agregados del proveedor (ADR-026). Entrega resúmenes propios, pero depende de su modelo interno.",
   "observado": "Conformist",
   "proveedor": "actividad_evaluativa",
   "puertos": [
    "EvaluacionDesempenoConsultaPort",
    "SesionEnVivoDesempenoConsultaPort"
   ],
   "usa": [
    "ActividadEvaluativaEnVivo (entidad)",
    "ActividadEvaluativaPeriodoAbierto (entidad)",
    "EstadoEvaluacion (entidad)",
    "EstadoSesionEnVivo (entidad)",
    "Evaluacion (entidad)",
    "EventoAlmacenado (puerto)",
    "EventoModel (modelo ORM)",
    "ParticipacionEnVivo (entidad)",
    "RankingPorSesionModel (modelo ORM)",
    "es_de_comision (entidad)",
    "esta_terminada (entidad)",
    "historia (entidad)"
   ]
  },
  {
   "adaptadores": [
    "src/analytics/frameworks/adapters/materia_consulta_port_in_process.py",
    "src/analytics/frameworks/adapters/pregunta_metadato_consulta_port_in_process.py"
   ],
   "consumidor": "analytics",
   "datos": true,
   "declarado": "Conformist",
   "nota": "Lee el modelo ORM de la pregunta (ADR-026): un cambio de esquema lo rompe.",
   "observado": "Conformist",
   "proveedor": "banco_preguntas",
   "puertos": [
    "MateriaConsultaPort",
    "PreguntaMetadatoConsultaPort"
   ],
   "usa": [
    "MateriasDeBanco (otro)",
    "PreguntaPlantillaModel (modelo ORM)"
   ]
  }
 ]
};
