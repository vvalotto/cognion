"""Proveedores de dependencias FastAPI (DI) del BC Trabajos prácticos."""

from __future__ import annotations

from src.shared.entities.ports.jwt_issuer_port import JWTIssuerPort
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.cuenta_activa import get_cuenta_activa_port
from src.shared.frameworks.db import SessionDep
from src.shared.frameworks.reloj import RelojDelSistema
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer
from src.shared.interface_adapters.security.get_current_user import build_get_current_user
from src.shared.interface_adapters.security.require_rol import require_rol
from src.trabajos_practicos.frameworks.adapters.fabricas import (
    crear_adaptador_de_comisiones,
    crear_adaptador_de_inscripciones,
    crear_adaptador_de_materias,
    crear_adaptador_de_participantes,
)
from src.trabajos_practicos.frameworks.repositories.evaluacion_repository import (
    SQLAlchemyEvaluacionRepository,
    SQLAlchemyTodasLasEvaluaciones,
)
from src.trabajos_practicos.frameworks.repositories.final_repository import (
    SQLAlchemyFinalRepository,
)
from src.trabajos_practicos.frameworks.repositories.grupo_repository import (
    SQLAlchemyGrupoRepository,
)
from src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository import (
    SQLAlchemyTrabajoPracticoRepository,
)
from src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller import (
    AplicacionesController,
)
from src.trabajos_practicos.interface_adapters.controllers.entregas_controller import (
    EntregasController,
)
from src.trabajos_practicos.interface_adapters.controllers.evaluaciones_controller import (
    EvaluacionesController,
)
from src.trabajos_practicos.interface_adapters.controllers.final_controller import (
    CargaFinalController,
    FinalController,
)
from src.trabajos_practicos.interface_adapters.controllers.grupos_controller import (
    GruposController,
)
from src.trabajos_practicos.interface_adapters.controllers.mis_trabajos_controller import (
    MisTrabajosController,
)
from src.trabajos_practicos.interface_adapters.controllers.reparto_controller import (
    RepartoController,
)
from src.trabajos_practicos.interface_adapters.controllers.resumen_controller import (
    ResumenController,
)
from src.trabajos_practicos.interface_adapters.controllers.revision_controller import (
    RevisionController,
)
from src.trabajos_practicos.interface_adapters.controllers.tablero_controller import (
    TableroController,
)
from src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller import (
    TrabajosPracticosController,
)
from src.trabajos_practicos.use_cases.anular_entrega import AnularEntregaUseCase
from src.trabajos_practicos.use_cases.armar_grupos import (
    ArmarGrupoUseCase,
    CambiarDeGrupoUseCase,
    ConsultarGruposUseCase,
    SumarEstudiantesUseCase,
)
from src.trabajos_practicos.use_cases.cambiar_trabajo_practico import CambiarTrabajoPracticoUseCase
from src.trabajos_practicos.use_cases.cerrar_entrega import (
    CerrarEntregaUseCase,
    ConsultarRevisionUseCase,
    ReabrirEntregaUseCase,
)
from src.trabajos_practicos.use_cases.cerrar_final import (
    CerrarFinalUseCase,
    ConsultarFinalUseCase,
    ConsultarTableroFinalUseCase,
    ReabrirFinalUseCase,
)
from src.trabajos_practicos.use_cases.consultar_resumen import (
    ConsultarPendientesUseCase,
    ConsultarResumenUseCase,
)
from src.trabajos_practicos.use_cases.consultar_tablero import ConsultarTableroUseCase
from src.trabajos_practicos.use_cases.consultar_trabajos_practicos import (
    ListarTrabajosPracticosUseCase,
    ObtenerTrabajoPracticoUseCase,
)
from src.trabajos_practicos.use_cases.definir_entregas import (
    AgregarEntregaUseCase,
    CambiarEntregaUseCase,
)
from src.trabajos_practicos.use_cases.definir_trabajo_practico import DefinirTrabajoPracticoUseCase
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajoService
from src.trabajos_practicos.use_cases.evaluaciones_service import EvaluacionesService
from src.trabajos_practicos.use_cases.evaluar import (
    AnotarObservacionUseCase,
    ConfirmarEvaluacionUseCase,
    ConsultarEvaluacionUseCase,
    MarcarCriterioUseCase,
)
from src.trabajos_practicos.use_cases.evaluar_final import (
    EvaluarMaterialUseCase,
    MarcarAusenciaUseCase,
    PonerOralUseCase,
)
from src.trabajos_practicos.use_cases.finales_service import FinalesService
from src.trabajos_practicos.use_cases.grupos_service import GruposService
from src.trabajos_practicos.use_cases.guarda_de_nota_final import GuardaDeNotaFinal
from src.trabajos_practicos.use_cases.mis_trabajos import (
    GrupoDelEstudianteService,
    ListarMisTrabajosUseCase,
    VerMiTrabajoUseCase,
)
from src.trabajos_practicos.use_cases.permisos import PermisosDeComision, PermisosDeTrabajo
from src.trabajos_practicos.use_cases.repartir_grupos import (
    AsignarDocentesUseCase,
    QuitarCambioDeDocentesUseCase,
)
from src.trabajos_practicos.use_cases.usar_en_otra_comision import (
    AplicarAComisionUseCase,
    CopiarTrabajoPracticoUseCase,
)


def _permisos_de_comision(session: SessionDep) -> PermisosDeComision:
    """Permisos según las comisiones del docente."""
    return PermisosDeComision(crear_adaptador_de_comisiones(session))


def _permisos_de_trabajo(session: SessionDep) -> PermisosDeTrabajo:
    """Permisos sobre un trabajo ya definido."""
    return PermisosDeTrabajo(
        SQLAlchemyTrabajoPracticoRepository(session), _permisos_de_comision(session)
    )


def _detalle(session: SessionDep) -> DetalleDeTrabajoService:
    """Completa un trabajo con los datos de Banco e Identidad."""
    return DetalleDeTrabajoService(
        crear_adaptador_de_materias(session), crear_adaptador_de_comisiones(session)
    )


def _guarda(session: SessionDep) -> GuardaDeNotaFinal:
    """Impide lo que afecte una nota final cerrada."""
    return GuardaDeNotaFinal(
        SQLAlchemyFinalRepository(session), crear_adaptador_de_comisiones(session)
    )


def get_trabajos_practicos_controller(session: SessionDep) -> TrabajosPracticosController:
    """Arma el controller del trabajo con sus dependencias concretas."""
    repositorio = SQLAlchemyTrabajoPracticoRepository(session)
    permisos = _permisos_de_trabajo(session)
    comisiones = _permisos_de_comision(session)
    return TrabajosPracticosController(
        DefinirTrabajoPracticoUseCase(repositorio, comisiones, RelojDelSistema()),
        ListarTrabajosPracticosUseCase(repositorio, comisiones),
        ObtenerTrabajoPracticoUseCase(permisos),
        CambiarTrabajoPracticoUseCase(repositorio, permisos, _guarda(session)),
        _detalle(session),
    )


def get_entregas_controller(session: SessionDep) -> EntregasController:
    """Arma el controller de las entregas con sus dependencias concretas."""
    repositorio = SQLAlchemyTrabajoPracticoRepository(session)
    permisos = _permisos_de_trabajo(session)
    return EntregasController(
        AgregarEntregaUseCase(repositorio, permisos, _guarda(session)),
        CambiarEntregaUseCase(repositorio, permisos),
        _detalle(session),
    )


def get_aplicaciones_controller(session: SessionDep) -> AplicacionesController:
    """Arma el controller de las comisiones del trabajo con sus dependencias concretas."""
    repositorio = SQLAlchemyTrabajoPracticoRepository(session)
    permisos = _permisos_de_trabajo(session)
    reloj = RelojDelSistema()
    return AplicacionesController(
        AplicarAComisionUseCase(repositorio, permisos),
        CopiarTrabajoPracticoUseCase(repositorio, permisos, reloj),
        AnularEntregaUseCase(repositorio, permisos, _guarda(session), reloj),
        _detalle(session),
    )


def _grupos(session: SessionDep) -> GruposService:
    """Abre y guarda los grupos de una comisión."""
    return GruposService(
        _permisos_de_trabajo(session),
        SQLAlchemyGrupoRepository(session),
        crear_adaptador_de_participantes(session),
        RelojDelSistema(),
    )


def get_grupos_controller(session: SessionDep) -> GruposController:
    """Arma el controller de los integrantes con sus dependencias concretas."""
    grupos, guarda = _grupos(session), _guarda(session)
    return GruposController(
        ConsultarGruposUseCase(grupos),
        ArmarGrupoUseCase(grupos),
        SumarEstudiantesUseCase(grupos, guarda),
        CambiarDeGrupoUseCase(grupos, SQLAlchemyFinalRepository(session), guarda),
    )


def get_reparto_controller(session: SessionDep) -> RepartoController:
    """Arma el controller de los docentes de cada grupo con sus dependencias concretas."""
    grupos, evaluaciones = _grupos(session), SQLAlchemyEvaluacionRepository(session)
    return RepartoController(
        AsignarDocentesUseCase(grupos, evaluaciones),
        QuitarCambioDeDocentesUseCase(grupos, evaluaciones),
    )


def get_tablero_controller(session: SessionDep) -> TableroController:
    """Arma el controller del tablero con sus dependencias concretas."""
    return TableroController(
        ConsultarTableroUseCase(_grupos(session), SQLAlchemyEvaluacionRepository(session))
    )


def get_evaluaciones_controller(session: SessionDep) -> EvaluacionesController:
    """Arma el controller de la evaluación de un docente con sus dependencias concretas."""
    evaluaciones = EvaluacionesService(_grupos(session), SQLAlchemyEvaluacionRepository(session))
    return EvaluacionesController(
        ConsultarEvaluacionUseCase(evaluaciones),
        MarcarCriterioUseCase(evaluaciones),
        AnotarObservacionUseCase(evaluaciones),
        ConfirmarEvaluacionUseCase(evaluaciones, SQLAlchemyTrabajoPracticoRepository(session)),
    )


def get_revision_controller(session: SessionDep) -> RevisionController:
    """Arma el controller de la nota de un grupo con sus dependencias concretas."""
    repositorio = SQLAlchemyEvaluacionRepository(session)
    evaluaciones = EvaluacionesService(_grupos(session), repositorio)
    return RevisionController(
        ConsultarRevisionUseCase(
            evaluaciones, repositorio, crear_adaptador_de_participantes(session)
        ),
        CerrarEntregaUseCase(evaluaciones),
        ReabrirEntregaUseCase(evaluaciones, repositorio, _guarda(session)),
    )


def _finales(session: SessionDep) -> FinalesService:
    """Abre y guarda las evaluaciones finales."""
    return FinalesService(
        _grupos(session),
        SQLAlchemyTodasLasEvaluaciones(session),
        SQLAlchemyFinalRepository(session),
    )


def _consultar_final(session: SessionDep) -> ConsultarFinalUseCase:
    """La evaluación final de un grupo con su historial."""
    return ConsultarFinalUseCase(
        _finales(session),
        SQLAlchemyFinalRepository(session),
        crear_adaptador_de_participantes(session),
    )


def get_final_controller(session: SessionDep) -> FinalController:
    """Arma el controller de la nota final con sus dependencias concretas."""
    finales = _finales(session)
    return FinalController(
        _consultar_final(session),
        ConsultarTableroFinalUseCase(finales),
        CerrarFinalUseCase(finales),
        ReabrirFinalUseCase(finales),
    )


def get_carga_final_controller(session: SessionDep) -> CargaFinalController:
    """Arma el controller que carga la entrega final con sus dependencias concretas."""
    finales = _finales(session)
    return CargaFinalController(
        _consultar_final(session),
        EvaluarMaterialUseCase(finales),
        PonerOralUseCase(finales),
        MarcarAusenciaUseCase(finales),
    )


def get_resumen_controller(session: SessionDep) -> ResumenController:
    """Arma el controller del resumen de la comisión con sus dependencias concretas."""
    finales = _finales(session)
    return ResumenController(
        ConsultarResumenUseCase(finales),
        ConsultarPendientesUseCase(
            _permisos_de_comision(session), SQLAlchemyTrabajoPracticoRepository(session), finales
        ),
        _detalle(session),
    )


def get_mis_trabajos_controller(session: SessionDep) -> MisTrabajosController:
    """Arma el controller del estudiante con sus dependencias concretas."""
    listar = ListarMisTrabajosUseCase(
        crear_adaptador_de_inscripciones(session), SQLAlchemyTrabajoPracticoRepository(session)
    )
    return MisTrabajosController(
        listar,
        VerMiTrabajoUseCase(
            listar,
            SQLAlchemyGrupoRepository(session),
            SQLAlchemyTodasLasEvaluaciones(session),
            GrupoDelEstudianteService(
                crear_adaptador_de_participantes(session), SQLAlchemyFinalRepository(session)
            ),
        ),
        _detalle(session),
    )


def get_jwt_issuer() -> JWTIssuerPort:
    """Provee la implementación de emisor de JWT a usar."""
    return PyJWTIssuer()


get_current_user = build_get_current_user(get_jwt_issuer(), get_cuenta_activa_port)
"""Dependency FastAPI que resuelve el usuario autenticado a partir del JWT recibido."""

require_docente = require_rol([TipoPerfil.DOCENTE], get_current_user)
"""Dependency que exige rol `docente`: los trabajos prácticos los gestionan solo los docentes."""

require_estudiante = require_rol([TipoPerfil.ESTUDIANTE], get_current_user)
"""Dependency que exige rol `estudiante`, para ver sus propias notas."""
