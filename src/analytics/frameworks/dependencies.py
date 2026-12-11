"""Proveedores de dependencias FastAPI (DI) del BC Analytics.

Composition root del BC — arranca con el puerto de consulta al event store ajeno de Actividad
Evaluativa (`US-4.1.1`). `US-4.1.2` agrega el primer controller y el RBAC de rol `estudiante`,
mismo patrón que `src/actividad_evaluativa/frameworks/dependencies.py`. `US-4.2.1` agrega el
RBAC de rol `docente` y el puerto de consulta de `Usuario` (Identidad) para validar que el
`estudiante_id` elegido existe. `US-4.2.3` agrega el puerto de consulta de metadatos de
pregunta (Banco de Preguntas). `US-4.2.4` cablea el segundo Use Case del controller,
componiendo los 3 puertos de consulta ya provistos.
"""

from __future__ import annotations

from src.analytics.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.analytics.entities.ports.estudiante_consulta_port import EstudianteConsultaPort
from src.analytics.entities.ports.evaluacion_desempeno_consulta_port import (
    EvaluacionDesempenoConsultaPort,
)
from src.analytics.entities.ports.pregunta_metadato_consulta_port import (
    PreguntaMetadatoConsultaPort,
)
from src.analytics.frameworks.adapters.actividades_de_comision_consulta_port_in_process import (
    ActividadesDeComisionConsultaPortInProcess,
)
from src.analytics.frameworks.adapters.comision_consulta_port_in_process import (
    crear_adaptador_de_comisiones,
)
from src.analytics.frameworks.adapters.estudiante_consulta_port_in_process import (
    crear_adaptador_de_estudiantes,
)
from src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process import (
    EvaluacionDesempenoConsultaPortInProcess,
)
from src.analytics.frameworks.adapters.materia_consulta_port_in_process import (
    crear_adaptador_de_materias,
)
from src.analytics.frameworks.adapters.pregunta_metadato_consulta_port_in_process import (
    PreguntaMetadatoConsultaPortInProcess,
)
from src.analytics.frameworks.adapters.reporte_de_cierre_pdf_port_fpdf import (
    ReporteDeCierrePdfPortFpdf,
)
from src.analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process import (
    SesionEnVivoDesempenoConsultaPortInProcess,
)
from src.analytics.frameworks.repositories.parametros_de_calculo_repository import (
    SQLAlchemyParametrosDeCalculoRepository,
)
from src.analytics.frameworks.repositories.resultado_de_cierre_repository import (
    SQLAlchemyResultadoDeCierreRepository,
)
from src.analytics.interface_adapters.controllers.analytics_completitud_controller import (
    AnalyticsCompletitudController,
)
from src.analytics.interface_adapters.controllers.analytics_controller import (
    AnalyticsController,
)
from src.analytics.interface_adapters.controllers.analytics_informes_controller import (
    AnalyticsInformesController,
)
from src.analytics.interface_adapters.controllers.analytics_parametros_de_calculo_controller import (
    AnalyticsParametrosDeCalculoController,
)
from src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller import (
    AnalyticsResultadoCierreController,
)
from src.analytics.use_cases._acceso_a_comision import AccesoAComision
from src.analytics.use_cases._datos_de_cierre import LectorDeDatosDeCierre
from src.analytics.use_cases._foto_de_cierre import TomadorDeFoto
from src.analytics.use_cases._periodo_abierto_de_cierre import LectorDePeriodoAbierto
from src.analytics.use_cases.consultar_parametros_de_calculo import (
    ConsultarParametrosDeCalculoUseCase,
)
from src.analytics.use_cases.generar_reporte_de_cierre import GenerarReporteDeCierreUseCase
from src.analytics.use_cases.guardar_parametros_de_calculo import GuardarParametrosDeCalculoUseCase
from src.analytics.use_cases.obtener_completitud_por_actividad import (
    ObtenerCompletitudPorActividadUseCase,
)
from src.analytics.use_cases.obtener_desempeno_estudiante import (
    ObtenerDesempenoEstudianteUseCase,
)
from src.analytics.use_cases.obtener_desempeno_por_comision import (
    ObtenerDesempenoPorComisionUseCase,
)
from src.analytics.use_cases.obtener_evolucion_temporal_comision import (
    ObtenerEvolucionTemporalComisionUseCase,
)
from src.analytics.use_cases.obtener_evolucion_temporal_estudiante import (
    ObtenerEvolucionTemporalEstudianteUseCase,
)
from src.analytics.use_cases.obtener_ranking_preguntas_falladas import (
    ObtenerRankingPreguntasFalladasUseCase,
)
from src.analytics.use_cases.obtener_resultado_de_cierre import (
    ObtenerResultadoDeCierreUseCase,
)
from src.analytics.use_cases.obtener_tasa_error_por_tema import (
    ObtenerTasaErrorPorTemaUseCase,
)
from src.analytics.use_cases.prever_resultado_de_cierre import PreverResultadoDeCierreUseCase
from src.shared.entities.ports.jwt_issuer_port import JWTIssuerPort
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import SessionDep
from src.shared.frameworks.reloj import RelojDelSistema
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer
from src.shared.interface_adapters.security.get_current_user import build_get_current_user
from src.shared.interface_adapters.security.require_rol import require_rol


def get_evaluacion_desempeno_consulta_port(
    session: SessionDep,
) -> EvaluacionDesempenoConsultaPort:
    """Provee el puerto de consulta de desempeño, cableado contra la sesión async compartida."""
    return EvaluacionDesempenoConsultaPortInProcess(session)


def get_estudiante_consulta_port(session: SessionDep) -> EstudianteConsultaPort:
    """Provee el puerto de consulta de `Usuario`/Estudiante, cableado contra Identidad."""
    return crear_adaptador_de_estudiantes(session)


def get_comision_consulta_port(session: SessionDep) -> ComisionConsultaPort:
    """Provee el puerto de consulta de `Comision`, cableado contra Identidad."""
    return crear_adaptador_de_comisiones(session)


def get_pregunta_metadato_consulta_port(session: SessionDep) -> PreguntaMetadatoConsultaPort:
    """Provee el puerto de consulta de metadatos de pregunta, cableado contra Banco de Preguntas."""
    return PreguntaMetadatoConsultaPortInProcess(session)


def get_analytics_controller(session: SessionDep) -> AnalyticsController:
    """Arma el `AnalyticsController` (desempeño individual) con sus dependencias concretas."""
    evaluacion_desempeno_consulta = EvaluacionDesempenoConsultaPortInProcess(session)
    sesion_en_vivo_desempeno_consulta = SesionEnVivoDesempenoConsultaPortInProcess(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    return AnalyticsController(
        ObtenerDesempenoEstudianteUseCase(
            evaluacion_desempeno_consulta, sesion_en_vivo_desempeno_consulta, comision_consulta
        ),
        ObtenerEvolucionTemporalEstudianteUseCase(evaluacion_desempeno_consulta, comision_consulta),
        crear_adaptador_de_estudiantes(session),
    )


def get_analytics_informes_controller(session: SessionDep) -> AnalyticsInformesController:
    """Arma el `AnalyticsInformesController` (informes agregados) con sus dependencias.

    Separado de `get_analytics_controller` — mismo criterio documentado en
    `AnalyticsInformesController` (`US-ADJ-46`, fix de CRITICAL de CBO).
    """
    evaluacion_desempeno_consulta = EvaluacionDesempenoConsultaPortInProcess(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    pregunta_metadato_consulta = PreguntaMetadatoConsultaPortInProcess(session)
    return AnalyticsInformesController(
        ObtenerTasaErrorPorTemaUseCase(
            evaluacion_desempeno_consulta, comision_consulta, pregunta_metadato_consulta
        ),
        ObtenerDesempenoPorComisionUseCase(comision_consulta, evaluacion_desempeno_consulta),
        ObtenerEvolucionTemporalComisionUseCase(comision_consulta, evaluacion_desempeno_consulta),
        ObtenerRankingPreguntasFalladasUseCase(
            evaluacion_desempeno_consulta, comision_consulta, pregunta_metadato_consulta
        ),
    )


def get_analytics_completitud_controller(session: SessionDep) -> AnalyticsCompletitudController:
    """Arma el `AnalyticsCompletitudController` con sus dependencias concretas.

    Tercer controller del BC — mismo criterio documentado en `AnalyticsCompletitudController`
    (`US-ADJ-47`, fix de CRITICAL de CBO detectado localmente antes de commitear).
    """
    evaluacion_desempeno_consulta = EvaluacionDesempenoConsultaPortInProcess(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    return AnalyticsCompletitudController(
        ObtenerCompletitudPorActividadUseCase(evaluacion_desempeno_consulta, comision_consulta)
    )


def _lector_de_cierre(session: SessionDep) -> LectorDeDatosDeCierre:
    """Arma el lector de datos que comparten la foto y la vista previa."""
    return LectorDeDatosDeCierre(
        crear_adaptador_de_comisiones(session),
        LectorDePeriodoAbierto(
            ActividadesDeComisionConsultaPortInProcess(session),
            EvaluacionDesempenoConsultaPortInProcess(session),
            RelojDelSistema(),
        ),
        SesionEnVivoDesempenoConsultaPortInProcess(session),
        crear_adaptador_de_materias(session),
    )


def get_analytics_parametros_de_calculo_controller(
    session: SessionDep,
) -> AnalyticsParametrosDeCalculoController:
    """Arma el controller de parámetros del cálculo (`US-MF-04c`)."""
    acceso = AccesoAComision(crear_adaptador_de_comisiones(session))
    repositorio = SQLAlchemyParametrosDeCalculoRepository(session)
    return AnalyticsParametrosDeCalculoController(
        ConsultarParametrosDeCalculoUseCase(acceso, repositorio),
        GuardarParametrosDeCalculoUseCase(acceso, repositorio, RelojDelSistema()),
    )


def get_analytics_resultado_cierre_controller(
    session: SessionDep,
) -> AnalyticsResultadoCierreController:
    """Arma el `AnalyticsResultadoCierreController` con sus dependencias concretas (`US-MF-04b`)."""
    comision_consulta = crear_adaptador_de_comisiones(session)
    reloj = RelojDelSistema()
    obtener_resultado = ObtenerResultadoDeCierreUseCase(
        comision_consulta,
        TomadorDeFoto(
            _lector_de_cierre(session), SQLAlchemyParametrosDeCalculoRepository(session), reloj
        ),
        SQLAlchemyResultadoDeCierreRepository(session),
    )
    return AnalyticsResultadoCierreController(
        obtener_resultado,
        GenerarReporteDeCierreUseCase(obtener_resultado, ReporteDeCierrePdfPortFpdf(), reloj),
        PreverResultadoDeCierreUseCase(
            AccesoAComision(comision_consulta), _lector_de_cierre(session)
        ),
    )


def get_jwt_issuer() -> JWTIssuerPort:
    """Provee la implementación de emisor de JWT a usar."""
    return PyJWTIssuer()


get_current_user = build_get_current_user(get_jwt_issuer())
"""Dependency FastAPI que resuelve el usuario autenticado a partir del JWT recibido."""

require_estudiante = require_rol([TipoPerfil.ESTUDIANTE], get_current_user)
"""Dependency que exige rol `estudiante` — consulta del propio desempeño (RF-02, RF-15)."""

require_docente = require_rol([TipoPerfil.DOCENTE], get_current_user)
"""Dependency que exige rol `docente` — consulta del desempeño de un Estudiante elegido
(RF-02, RF-16)."""
