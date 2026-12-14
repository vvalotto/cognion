"""Proveedores de dependencias FastAPI (DI) del BC Actividad Evaluativa.

Composition root del BC — arranca con el event store (`US-3.1.1`) y el controller de
actividades (`US-3.1.2`). Próximas US agregan acá sus propios use cases y controllers, mismo
patrón que `src/banco_preguntas/frameworks/dependencies.py`.
"""

from __future__ import annotations

from datetime import timedelta
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.errors import ComisionNoAutorizada, SesionNoExiste
from src.actividad_evaluativa.entities.ports.canal_tiempo_real_port import CanalTiempoRealPort
from src.actividad_evaluativa.frameworks.adapters.comision_consulta_port_in_process import (
    crear_adaptador_de_comisiones,
)
from src.actividad_evaluativa.frameworks.adapters.constancia_pdf_port_fpdf import (
    ConstanciaPdfPortFpdf,
)
from src.actividad_evaluativa.frameworks.adapters.estudiante_consulta_port_in_process import (
    crear_adaptador_de_estudiantes,
)
from src.actividad_evaluativa.frameworks.adapters.materia_consulta_port_in_process import (
    crear_adaptador_de_materias,
)
from src.actividad_evaluativa.frameworks.adapters.notificacion_port_in_process import (
    crear_adaptador_de_notificaciones,
)
from src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process import (
    crear_adaptador_de_preguntas,
)
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)
from src.actividad_evaluativa.frameworks.repositories.actividad_query_repository import (
    SQLAlchemyActividadQueryRepository,
)
from src.actividad_evaluativa.frameworks.repositories.evaluacion_activa_query_repository import (
    SQLAlchemyEvaluacionActivaQueryRepository,
)
from src.actividad_evaluativa.frameworks.repositories.evaluacion_estudiante_query_repository import (  # noqa: E501
    SQLAlchemyEvaluacionEstudianteQueryRepository,
)
from src.actividad_evaluativa.frameworks.repositories.participantes_sesion_query_repository import (
    SQLAlchemyParticipantesSesionQueryRepository,
)
from src.actividad_evaluativa.frameworks.repositories.proyecciones_en_vivo_repository import (
    SQLAlchemyProyeccionesEnVivo,
    SQLAlchemyProyeccionesEnVivoQuery,
)
from src.actividad_evaluativa.frameworks.repositories.sesiones_en_vivo_query_repository import (
    SQLAlchemySesionesEnVivoQueryRepository,
)
from src.actividad_evaluativa.frameworks.websockets.connection_manager import ConnectionManager
from src.actividad_evaluativa.frameworks.websockets.websocket_canal_tiempo_real import (
    WebSocketCanalTiempoReal,
)
from src.actividad_evaluativa.interface_adapters.controllers.actividades_controller import (
    ActividadesController,
)
from src.actividad_evaluativa.interface_adapters.controllers.actividades_estudiante_controller import (  # noqa: E501
    ActividadesEstudianteController,
)
from src.actividad_evaluativa.interface_adapters.controllers.actividades_query_controller import (
    ActividadesQueryController,
)
from src.actividad_evaluativa.interface_adapters.controllers.canal_en_vivo_controller import (
    CanalEnVivoController,
)
from src.actividad_evaluativa.interface_adapters.controllers.conduccion_en_vivo_controller import (
    ConduccionEnVivoController,
)
from src.actividad_evaluativa.interface_adapters.controllers.constancia_controller import (
    ConstanciaController,
)
from src.actividad_evaluativa.interface_adapters.controllers.eliminacion_controller import (
    EliminacionController,
)
from src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_controller import (
    EvaluacionesController,
)
from src.actividad_evaluativa.interface_adapters.controllers.evaluaciones_estado_controller import (
    EvaluacionesEstadoController,
)
from src.actividad_evaluativa.interface_adapters.controllers.participaciones_en_vivo_controller import (  # noqa: E501
    ParticipacionesEnVivoController,
)
from src.actividad_evaluativa.interface_adapters.controllers.revision_controller import (
    RevisionController,
)
from src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_controller import (
    SesionesEnVivoController,
)
from src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_listado_controller import (  # noqa: E501
    SesionesEnVivoListadoController,
)
from src.actividad_evaluativa.interface_adapters.controllers.sesiones_en_vivo_query_controller import (  # noqa: E501
    SesionesEnVivoQueryController,
)
from src.actividad_evaluativa.use_cases.autorizar_acceso_sesion_en_vivo import (
    AutorizarAccesoSesionEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.autorizar_conexion_canal import (
    AutorizarConexionCanalUseCase,
)
from src.actividad_evaluativa.use_cases.avanzar_siguiente_pregunta import (
    AvanzarSiguientePreguntaUseCase,
)
from src.actividad_evaluativa.use_cases.cancelar_sesion_en_vivo import (
    CancelarSesionEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.cerrar_actividad import CerrarActividadUseCase
from src.actividad_evaluativa.use_cases.cerrar_pregunta_actual import (
    CerrarPreguntaActualUseCase,
)
from src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto import (
    CrearActividadPeriodoAbiertoUseCase,
)
from src.actividad_evaluativa.use_cases.crear_sesion_en_vivo import CrearSesionEnVivoUseCase
from src.actividad_evaluativa.use_cases.eliminar_actividad import EliminarActividadUseCase
from src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo import (
    EliminarSesionEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.finalizar_evaluacion import FinalizarEvaluacionUseCase
from src.actividad_evaluativa.use_cases.finalizar_sesion_en_vivo import (
    FinalizarSesionEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.iniciar_evaluacion import IniciarEvaluacionUseCase
from src.actividad_evaluativa.use_cases.iniciar_sesion_en_vivo import (
    IniciarSesionEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.listar_actividades import ListarActividadesUseCase
from src.actividad_evaluativa.use_cases.listar_actividades_visibles import (
    ListarActividadesVisiblesUseCase,
)
from src.actividad_evaluativa.use_cases.listar_participantes import ListarParticipantesUseCase
from src.actividad_evaluativa.use_cases.listar_sesiones_en_vivo import ListarSesionesEnVivoUseCase
from src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad import (
    ModificarPeriodoDisponibilidadUseCase,
)
from src.actividad_evaluativa.use_cases.modificar_titulo_actividad import (
    ModificarTituloActividadUseCase,
)
from src.actividad_evaluativa.use_cases.mostrar_opciones_en_vivo import (
    MostrarOpcionesEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_actividad import ObtenerActividadUseCase
from src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion import (
    ObtenerConstanciaEvaluacionUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia import (
    ObtenerEncabezadoDeConstanciaUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_estado_sesion import ObtenerEstadoSesionUseCase
from src.actividad_evaluativa.use_cases.obtener_ranking import ObtenerRankingUseCase
from src.actividad_evaluativa.use_cases.obtener_revision_como_docente import (
    ObtenerRevisionComoDocenteUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_revision_evaluacion import (
    ObtenerRevisionEvaluacionUseCase,
)
from src.actividad_evaluativa.use_cases.reanudar_evaluacion import ReanudarEvaluacionUseCase
from src.actividad_evaluativa.use_cases.registrar_respuesta import RegistrarRespuestaUseCase
from src.actividad_evaluativa.use_cases.responder_pregunta_en_vivo import (
    ResponderPreguntaEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from src.actividad_evaluativa.use_cases.suspender_evaluacion import SuspenderEvaluacionUseCase
from src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo import (
    UnirseASesionEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from src.actividad_evaluativa.use_cases.verificar_vencimientos import (
    VerificarVencimientosUseCase,
)
from src.settings import settings
from src.shared.entities.jwt import JWTPayload
from src.shared.entities.ports.jwt_issuer_port import JWTIssuerPort
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.cuenta_activa import CUENTA_ACTIVA, get_cuenta_activa_port
from src.shared.frameworks.db import SessionDep, SessionLocal
from src.shared.frameworks.reloj import RelojDelSistema
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer
from src.shared.interface_adapters.security.get_current_user import build_get_current_user
from src.shared.interface_adapters.security.require_rol import require_rol


def get_actividades_controller(session: SessionDep) -> ActividadesController:
    """Arma el `ActividadesController` con sus dependencias concretas."""
    materia_consulta = crear_adaptador_de_materias(session)
    pregunta_consulta = crear_adaptador_de_preguntas(session)
    event_store = SQLAlchemyEventStore(session)
    evaluacion_activa_query = SQLAlchemyEvaluacionActivaQueryRepository(session)
    notificacion = crear_adaptador_de_notificaciones(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    autorizacion = VerificarAutorizacionComisionService(comision_consulta)
    return ActividadesController(
        CrearActividadPeriodoAbiertoUseCase(
            materia_consulta,
            pregunta_consulta,
            event_store,
            notificacion,
            autorizacion,
            RelojDelSistema(),
        ),
        ModificarPeriodoDisponibilidadUseCase(
            event_store, evaluacion_activa_query, comision_consulta, RelojDelSistema()
        ),
        CerrarActividadUseCase(
            event_store,
            evaluacion_activa_query,
            FinalizarEvaluacionUseCase(event_store, RelojDelSistema()),
            materia_consulta,
            notificacion,
            autorizacion,
            RelojDelSistema(),
        ),
        ModificarTituloActividadUseCase(event_store, comision_consulta, RelojDelSistema()),
    )


def get_eliminacion_controller(session: SessionDep) -> EliminacionController:
    """Arma el `EliminacionController` de los dos tipos de actividad (`US-MF-02`)."""
    event_store = SQLAlchemyEventStore(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    return EliminacionController(
        EliminarActividadUseCase(
            event_store,
            SQLAlchemyActividadQueryRepository(session),
            crear_adaptador_de_materias(session),
            crear_adaptador_de_notificaciones(session),
            VerificarAutorizacionComisionService(comision_consulta),
            RelojDelSistema(),
        ),
        EliminarSesionEnVivoUseCase(
            SesionesEnVivo(event_store),
            get_canal_tiempo_real(),
            comision_consulta,
            RelojDelSistema(),
        ),
    )


def get_actividades_query_controller(session: SessionDep) -> ActividadesQueryController:
    """Arma el `ActividadesQueryController` (consultas de solo lectura) con sus dependencias."""
    actividad_query = SQLAlchemyActividadQueryRepository(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    return ActividadesQueryController(
        ListarActividadesUseCase(actividad_query, comision_consulta),
        ObtenerActividadUseCase(actividad_query, comision_consulta),
    )


def get_actividades_estudiante_controller(session: SessionDep) -> ActividadesEstudianteController:
    """Arma el `ActividadesEstudianteController` con sus dependencias concretas (`US-3.4.5`)."""
    actividad_query = SQLAlchemyActividadQueryRepository(session)
    evaluacion_query = SQLAlchemyEvaluacionEstudianteQueryRepository(session)
    estudiante_consulta = crear_adaptador_de_estudiantes(session)
    return ActividadesEstudianteController(
        ListarActividadesVisiblesUseCase(actividad_query, evaluacion_query, estudiante_consulta)
    )


def get_jwt_issuer() -> JWTIssuerPort:
    """Provee la implementación de emisor de JWT a usar."""
    return PyJWTIssuer()


get_current_user = build_get_current_user(get_jwt_issuer(), get_cuenta_activa_port)
"""Dependency FastAPI que resuelve el usuario autenticado a partir del JWT recibido."""

require_docente = require_rol([TipoPerfil.DOCENTE], get_current_user)
"""Dependency que exige rol `docente` — endpoints de gestión de actividades (RF-02, RF-11)."""

require_estudiante = require_rol([TipoPerfil.ESTUDIANTE], get_current_user)
"""Dependency que exige rol `estudiante` — endpoints de rendición de evaluaciones (RF-02, RF-12)."""

require_estudiante_o_docente = require_rol(
    [TipoPerfil.ESTUDIANTE, TipoPerfil.DOCENTE], get_current_user
)
"""Dependency que exige rol `estudiante` o `docente` — revisión de una evaluación (`RF-13`),
accesible tanto al propio Estudiante dueño como al Docente vía el drill-down de Analytics
(`US-ADJ-44`, RF-20). El chequeo de pertenencia lo hace el Use Case (`verificar_propietario`),
no esta dependency."""


def get_evaluaciones_controller(session: SessionDep) -> EvaluacionesController:
    """Arma el `EvaluacionesController` con sus dependencias concretas."""
    estudiante_consulta = crear_adaptador_de_estudiantes(session)
    pregunta_consulta = crear_adaptador_de_preguntas(session)
    event_store = SQLAlchemyEventStore(session)
    return EvaluacionesController(
        IniciarEvaluacionUseCase(
            estudiante_consulta, pregunta_consulta, event_store, RelojDelSistema()
        ),
        RegistrarRespuestaUseCase(pregunta_consulta, event_store, RelojDelSistema()),
        pregunta_consulta,
    )


def get_evaluaciones_estado_controller(session: SessionDep) -> EvaluacionesEstadoController:
    """Arma el `EvaluacionesEstadoController` (suspender, reanudar, finalizar)."""
    pregunta_consulta = crear_adaptador_de_preguntas(session)
    event_store = SQLAlchemyEventStore(session)
    return EvaluacionesEstadoController(
        SuspenderEvaluacionUseCase(event_store, RelojDelSistema()),
        ReanudarEvaluacionUseCase(event_store, RelojDelSistema()),
        FinalizarEvaluacionUseCase(event_store, RelojDelSistema()),
        pregunta_consulta,
    )


def get_revision_controller(session: SessionDep) -> RevisionController:
    """Arma el `RevisionController` con sus dependencias concretas."""
    pregunta_consulta = crear_adaptador_de_preguntas(session)
    event_store = SQLAlchemyEventStore(session)
    revision = ObtenerRevisionEvaluacionUseCase(pregunta_consulta, event_store)
    como_docente = ObtenerRevisionComoDocenteUseCase(
        revision,
        event_store,
        crear_adaptador_de_estudiantes(session),
        crear_adaptador_de_comisiones(session),
    )
    return RevisionController(revision, como_docente)


def get_constancia_controller(session: SessionDep) -> ConstanciaController:
    """Arma el `ConstanciaController` (`US-MF-03`) con sus dependencias concretas."""
    revision = ObtenerRevisionEvaluacionUseCase(
        crear_adaptador_de_preguntas(session), SQLAlchemyEventStore(session)
    )
    return ConstanciaController(
        ObtenerConstanciaEvaluacionUseCase(
            revision,
            ObtenerEncabezadoDeConstanciaUseCase(
                SQLAlchemyActividadQueryRepository(session),
                crear_adaptador_de_materias(session),
                crear_adaptador_de_estudiantes(session),
                crear_adaptador_de_comisiones(session),
            ),
            ConstanciaPdfPortFpdf(),
            RelojDelSistema(),
        )
    )


def build_verificar_vencimientos_use_case(session: AsyncSession) -> VerificarVencimientosUseCase:
    """Arma `VerificarVencimientosUseCase` (`US-3.2.4`) con su propia sesión.

    A diferencia del resto de las factories de este módulo, no usa `Annotated[..., Depends]`:
    la Policy corre en un background task (`src/app.py`), fuera del ciclo request/response de
    FastAPI, con una sesión propia por corrida.
    """
    evaluacion_activa_query = SQLAlchemyEvaluacionActivaQueryRepository(session)
    event_store = SQLAlchemyEventStore(session)
    umbral_inactividad = timedelta(
        minutes=settings.verificador_vencimientos_umbral_inactividad_minutos
    )
    return VerificarVencimientosUseCase(
        evaluacion_activa_query,
        event_store,
        SuspenderEvaluacionUseCase(event_store, RelojDelSistema()),
        FinalizarEvaluacionUseCase(event_store, RelojDelSistema()),
        umbral_inactividad,
        RelojDelSistema(),
    )


_connection_manager = ConnectionManager()
"""Singleton del proceso (`US-6.1.1`) — vive fuera del ciclo de request/response de FastAPI,
mismo criterio que el background task de `VerificarVencimientosUseCase` (`US-3.2.4`): las
conexiones WebSocket de una sesión deben sobrevivir a cada request individual, no solo a la
sesión de base de datos de un endpoint."""


def get_connection_manager() -> ConnectionManager:
    """Provee el `ConnectionManager` singleton del proceso."""
    return _connection_manager


def get_canal_tiempo_real() -> CanalTiempoRealPort:
    """Provee la implementación de `CanalTiempoRealPort` sobre el `ConnectionManager` singleton."""
    return WebSocketCanalTiempoReal(_connection_manager)


def armar_autorizar_acceso_sesion(session: AsyncSession) -> AutorizarAccesoSesionEnVivoUseCase:
    """Arma el caso de uso con la regla de pertenencia a la comisión de la sesión (`US-12.1.2`)."""
    return AutorizarAccesoSesionEnVivoUseCase(
        SQLAlchemyEventStore(session),
        crear_adaptador_de_comisiones(session),
        crear_adaptador_de_estudiantes(session),
    )


def armar_canal_en_vivo_controller(session: AsyncSession) -> CanalEnVivoController:
    """Arma el `CanalEnVivoController` (`US-12.1.1`)."""
    return CanalEnVivoController(
        AutorizarConexionCanalUseCase(armar_autorizar_acceso_sesion(session))
    )


async def puede_conectar_al_canal(sesion_id: UUID, usuario_id: UUID, rol: TipoPerfil) -> bool:
    """Decide si el usuario puede abrir el canal, con una sesión de base que dura solo la consulta.

    Una cuenta dada de baja no entra aunque su token siga vigente (`US-RT-08`).

    No es una dependencia de FastAPI a propósito: una dependencia con `yield` viviría tanto como
    la conexión WebSocket y cada alumno conectado retendría una conexión de base toda la clase.
    """
    async with SessionLocal() as session:
        if not await CUENTA_ACTIVA.obtener(session).esta_activa(usuario_id):
            return False
        controller = armar_canal_en_vivo_controller(session)
        return await controller.puede_conectar(sesion_id, usuario_id, rol)


async def autorizar_acceso_sesion(
    sesion_id: UUID,
    session: SessionDep,
    usuario: JWTPayload = Depends(get_current_user),
) -> None:
    """Dependency HTTP: exige que el usuario pertenezca a la comisión de la sesión (`US-12.1.2`).

    404 si la sesión no existe y 403 si el usuario no pertenece a su comisión. Va después de la
    dependency de rol, que decide quién puede llamar al endpoint.
    """
    try:
        await armar_autorizar_acceso_sesion(session).execute(
            sesion_id, usuario.usuario_id, usuario.rol
        )
    except SesionNoExiste as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ComisionNoAutorizada as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc


def get_sesiones_en_vivo_controller(session: SessionDep) -> SesionesEnVivoController:
    """Arma el `SesionesEnVivoController` (`US-6.1.2` a `6.1.4`, `US-ADJ-58`)."""
    event_store = SQLAlchemyEventStore(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    return SesionesEnVivoController(
        CrearSesionEnVivoUseCase(
            comision_consulta,
            crear_adaptador_de_preguntas(session),
            crear_adaptador_de_materias(session),
            SesionesEnVivo(event_store),
            RelojDelSistema(),
        ),
        UnirseASesionEnVivoUseCase(
            crear_adaptador_de_estudiantes(session),
            event_store,
            SQLAlchemyParticipantesSesionQueryRepository(session),
            get_canal_tiempo_real(),
            SQLAlchemyProyeccionesEnVivo(session),
            RelojDelSistema(),
        ),
        IniciarSesionEnVivoUseCase(
            SesionesEnVivo(event_store),
            crear_adaptador_de_preguntas(session),
            get_canal_tiempo_real(),
            SQLAlchemyParticipantesSesionQueryRepository(session),
            VerificarAutorizacionComisionService(comision_consulta),
            RelojDelSistema(),
        ),
        CancelarSesionEnVivoUseCase(
            SesionesEnVivo(event_store),
            get_canal_tiempo_real(),
            comision_consulta,
            RelojDelSistema(),
        ),
    )


def get_conduccion_en_vivo_controller(session: SessionDep) -> ConduccionEnVivoController:
    """Arma el `ConduccionEnVivoController` con sus dependencias (`US-6.2.2` a `US-6.2.7`)."""
    event_store = SQLAlchemyEventStore(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    autorizacion = VerificarAutorizacionComisionService(comision_consulta)
    return ConduccionEnVivoController(
        MostrarOpcionesEnVivoUseCase(
            SesionesEnVivo(event_store),
            crear_adaptador_de_preguntas(session),
            get_canal_tiempo_real(),
            comision_consulta,
            RelojDelSistema(),
        ),
        CerrarPreguntaActualUseCase(
            SesionesEnVivo(event_store),
            SQLAlchemyProyeccionesEnVivoQuery(session),
            crear_adaptador_de_preguntas(session),
            get_canal_tiempo_real(),
            crear_adaptador_de_estudiantes(session),
            autorizacion,
            RelojDelSistema(),
        ),
        AvanzarSiguientePreguntaUseCase(
            SesionesEnVivo(event_store),
            crear_adaptador_de_preguntas(session),
            get_canal_tiempo_real(),
            comision_consulta,
            RelojDelSistema(),
        ),
        FinalizarSesionEnVivoUseCase(
            SesionesEnVivo(event_store),
            SQLAlchemyProyeccionesEnVivoQuery(session),
            get_canal_tiempo_real(),
            crear_adaptador_de_estudiantes(session),
            autorizacion,
            RelojDelSistema(),
        ),
    )


def get_sesiones_en_vivo_query_controller(session: SessionDep) -> SesionesEnVivoQueryController:
    """Arma el `SesionesEnVivoQueryController` con sus dependencias de lectura (`US-6.2.8`)."""
    event_store = SQLAlchemyEventStore(session)
    return SesionesEnVivoQueryController(
        ObtenerEstadoSesionUseCase(
            event_store,
            crear_adaptador_de_preguntas(session),
            SQLAlchemyProyeccionesEnVivoQuery(session),
            SQLAlchemyParticipantesSesionQueryRepository(session),
            crear_adaptador_de_estudiantes(session),
        ),
        ListarParticipantesUseCase(
            event_store,
            SQLAlchemyParticipantesSesionQueryRepository(session),
            crear_adaptador_de_estudiantes(session),
            crear_adaptador_de_comisiones(session),
        ),
        ObtenerRankingUseCase(
            event_store,
            SQLAlchemyProyeccionesEnVivoQuery(session),
            crear_adaptador_de_estudiantes(session),
        ),
    )


def get_sesiones_en_vivo_listado_controller(
    session: SessionDep,
) -> SesionesEnVivoListadoController:
    """Arma el `SesionesEnVivoListadoController`, separado del `...QueryController` (`US-6.3.2`)."""
    return SesionesEnVivoListadoController(
        ListarSesionesEnVivoUseCase(
            crear_adaptador_de_estudiantes(session),
            SQLAlchemySesionesEnVivoQueryRepository(session),
            crear_adaptador_de_materias(session),
            crear_adaptador_de_comisiones(session),
        )
    )


def get_participaciones_en_vivo_controller(session: SessionDep) -> ParticipacionesEnVivoController:
    """Arma el `ParticipacionesEnVivoController` con sus dependencias concretas (`US-6.2.4`)."""
    return ParticipacionesEnVivoController(
        ResponderPreguntaEnVivoUseCase(
            SQLAlchemyEventStore(session),
            crear_adaptador_de_preguntas(session),
            SQLAlchemyProyeccionesEnVivo(session),
            SQLAlchemyProyeccionesEnVivoQuery(session),
            get_canal_tiempo_real(),
            RelojDelSistema(),
        )
    )
