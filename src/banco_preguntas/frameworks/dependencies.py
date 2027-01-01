"""Proveedores de dependencias FastAPI (DI) del BC Banco de Preguntas."""

from __future__ import annotations

from src.banco_preguntas.frameworks.adapters.comision_consulta_port_in_process import (
    crear_adaptador_de_comisiones,
)
from src.banco_preguntas.frameworks.conexiones import USO_DE_MATERIA, USO_DE_PREGUNTAS
from src.banco_preguntas.frameworks.repositories.banco_repository import (
    SQLAlchemyBancoRepository,
)
from src.banco_preguntas.frameworks.repositories.materia_repository import (
    SQLAlchemyMateriaRepository,
)
from src.banco_preguntas.frameworks.repositories.pregunta_repository import (
    SQLAlchemyPreguntaRepository,
)
from src.banco_preguntas.interface_adapters.controllers.bancos_controller import (
    BancosController,
)
from src.banco_preguntas.interface_adapters.controllers.importacion_controller import (
    ImportacionController,
)
from src.banco_preguntas.interface_adapters.controllers.materias_controller import (
    MateriasController,
)
from src.banco_preguntas.interface_adapters.controllers.preguntas_controller import (
    PreguntasController,
)
from src.banco_preguntas.interface_adapters.controllers.preguntas_edicion_controller import (
    PreguntasEdicionController,
)
from src.banco_preguntas.interface_adapters.controllers.vista_previa_importacion_controller import (
    VistaPreviaImportacionController,
)
from src.banco_preguntas.use_cases.activar_materia import ActivarMateriaUseCase
from src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple import (
    CargarPreguntaOpcionMultipleUseCase,
)
from src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso import (
    CargarPreguntaVerdaderoFalsoUseCase,
)
from src.banco_preguntas.use_cases.crear_materia import CrearMateriaUseCase
from src.banco_preguntas.use_cases.editar_materia import EditarMateriaUseCase
from src.banco_preguntas.use_cases.editar_pregunta import EditarPreguntaUseCase
from src.banco_preguntas.use_cases.eliminar_materia import EliminarMateriaUseCase
from src.banco_preguntas.use_cases.eliminar_pregunta import EliminarPreguntaUseCase
from src.banco_preguntas.use_cases.filtrar_banco import FiltrarBancoUseCase
from src.banco_preguntas.use_cases.importar_preguntas import ImportarPreguntasUseCase
from src.banco_preguntas.use_cases.listar_materias import ListarMateriasUseCase
from src.banco_preguntas.use_cases.previsualizar_importacion import (
    PrevisualizarImportacionUseCase,
)
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)
from src.banco_preguntas.use_cases.verificar_pregunta_en_uso import VerificarPreguntaEnUsoService
from src.shared.entities.ports.jwt_issuer_port import JWTIssuerPort
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.cuenta_activa import get_cuenta_activa_port
from src.shared.frameworks.db import SessionDep
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer
from src.shared.interface_adapters.security.get_current_user import build_get_current_user
from src.shared.interface_adapters.security.require_rol import require_rol


def _verificador_de_materia(session: SessionDep) -> VerificarAutorizacionMateriaService:
    """El único servicio de autorización por materia de Banco (`US-RT-10`)."""
    return VerificarAutorizacionMateriaService(
        SQLAlchemyBancoRepository(session),
        crear_adaptador_de_comisiones(session),
        SQLAlchemyMateriaRepository(session),
    )


def get_materias_controller(session: SessionDep) -> MateriasController:
    """Arma el `MateriasController` con sus dependencias concretas."""
    materia_repo = SQLAlchemyMateriaRepository(session)
    banco_repo = SQLAlchemyBancoRepository(session)
    pregunta_repo = SQLAlchemyPreguntaRepository(session)
    comision_consulta = crear_adaptador_de_comisiones(session)
    return MateriasController(
        CrearMateriaUseCase(materia_repo, banco_repo),
        ListarMateriasUseCase(materia_repo, banco_repo, pregunta_repo, comision_consulta),
        EditarMateriaUseCase(materia_repo),
        EliminarMateriaUseCase(
            materia_repo,
            banco_repo,
            pregunta_repo,
            comision_consulta,
            USO_DE_MATERIA.obtener(session),
        ),
        ActivarMateriaUseCase(materia_repo),
    )


def get_preguntas_controller(session: SessionDep) -> PreguntasController:
    """Arma el `PreguntasController` con sus dependencias concretas."""
    pregunta_repo = SQLAlchemyPreguntaRepository(session)
    verificador = _verificador_de_materia(session)
    return PreguntasController(
        CargarPreguntaOpcionMultipleUseCase(pregunta_repo, verificador),
        CargarPreguntaVerdaderoFalsoUseCase(pregunta_repo, verificador),
    )


def get_preguntas_edicion_controller(session: SessionDep) -> PreguntasEdicionController:
    """Arma el `PreguntasEdicionController` (edición y baja) con sus dependencias concretas."""
    banco_repo = SQLAlchemyBancoRepository(session)
    pregunta_repo = SQLAlchemyPreguntaRepository(session)
    verificador_autorizacion = _verificador_de_materia(session)
    verificador_uso = VerificarPreguntaEnUsoService(
        USO_DE_PREGUNTAS.obtener(session), pregunta_repo, banco_repo
    )
    return PreguntasEdicionController(
        EditarPreguntaUseCase(pregunta_repo, verificador_autorizacion, verificador_uso),
        EliminarPreguntaUseCase(pregunta_repo, verificador_autorizacion, verificador_uso),
    )


def get_bancos_controller(session: SessionDep) -> BancosController:
    """Arma el `BancosController` con sus dependencias concretas."""
    pregunta_repo = SQLAlchemyPreguntaRepository(session)
    return BancosController(FiltrarBancoUseCase(pregunta_repo, _verificador_de_materia(session)))


def _previsualizar_importacion(session: SessionDep) -> PrevisualizarImportacionUseCase:
    """El análisis de la importación, que comparten la vista previa y la confirmación."""
    return PrevisualizarImportacionUseCase(
        SQLAlchemyPreguntaRepository(session), _verificador_de_materia(session)
    )


def get_vista_previa_importacion_controller(
    session: SessionDep,
) -> VistaPreviaImportacionController:
    """Arma el controller de la vista previa de una importación."""
    return VistaPreviaImportacionController(_previsualizar_importacion(session))


def get_importacion_controller(session: SessionDep) -> ImportacionController:
    """Arma el `ImportacionController` con sus dependencias concretas."""
    return ImportacionController(
        ImportarPreguntasUseCase(
            _previsualizar_importacion(session),
            SQLAlchemyPreguntaRepository(session),
            _verificador_de_materia(session),
        )
    )


def get_jwt_issuer() -> JWTIssuerPort:
    """Provee la implementación de emisor de JWT a usar."""
    return PyJWTIssuer()


get_current_user = build_get_current_user(get_jwt_issuer(), get_cuenta_activa_port)
"""Dependency FastAPI que resuelve el usuario autenticado a partir del JWT recibido."""

require_docente = require_rol([TipoPerfil.DOCENTE], get_current_user)
"""Dependency que exige rol `docente` — endpoints de gestión del banco de preguntas (RF-02)."""

require_docente_o_administrador = require_rol(
    [TipoPerfil.DOCENTE, TipoPerfil.ADMINISTRADOR], get_current_user
)
"""Dependency que exige rol `docente` o `administrador` — `GET /materias` (lectura) lo
necesita para ambos roles: el Administrador (selector de la pantalla de Comisiones,
`US-ADJ-23`) y el Docente (selector de Banco de Preguntas)."""

require_administrador = require_rol([TipoPerfil.ADMINISTRADOR], get_current_user)
"""Dependency que exige rol `administrador` — alta/edición/baja de Materia (unificación con
Comisión: el Administrador arma la estructura Materia→Comisión→Docente, el Docente consume,
no crea)."""
