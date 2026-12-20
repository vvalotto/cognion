"""Proveedores de dependencias FastAPI (DI) del BC Identidad."""

from __future__ import annotations

from datetime import timedelta

from src.identidad.entities.ports.canal_recuperacion_port import CanalRecuperacionPort
from src.identidad.entities.ports.notificador_port import NotificadorPort
from src.identidad.entities.ports.password_hasher_port import PasswordHasherPort
from src.identidad.frameworks.adapters.canal_recuperacion_port_in_process import (
    crear_canal_de_recuperacion,
)
from src.identidad.frameworks.conexiones import EVALUACIONES, MATERIAS
from src.identidad.frameworks.limite_de_recuperacion_en_memoria import (
    obtener_limite_de_recuperacion,
)
from src.identidad.frameworks.repositories.comision_query_repository import (
    SQLAlchemyComisionQueryRepository,
)
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.comisiones_abiertas_repository import (
    SQLAlchemyComisionesAbiertasRepository,
)
from src.identidad.frameworks.repositories.conflicto_de_apertura_repository import (
    SQLAlchemyConflictoDeAperturaRepository,
)
from src.identidad.frameworks.repositories.cuenta_query_repository import (
    SQLAlchemyCuentaQueryRepository,
)
from src.identidad.frameworks.repositories.cursadas_anteriores_repository import (
    SQLAlchemyCursadasAnterioresRepository,
)
from src.identidad.frameworks.repositories.inscripcion_repository import (
    SQLAlchemyInscripcionRepository,
)
from src.identidad.frameworks.repositories.invitacion_repository import (
    SQLAlchemyInvitacionRepository,
)
from src.identidad.frameworks.repositories.nombre_usuario_query_repository import (
    SQLAlchemyNombreUsuarioQueryRepository,
)
from src.identidad.frameworks.repositories.token_recuperacion_password_repository import (
    SQLAlchemyTokenRecuperacionPasswordRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.identidad.frameworks.smtp.notificador_smtp import SmtpNotificador
from src.identidad.interface_adapters.controllers.auth_controller import AuthController
from src.identidad.interface_adapters.controllers.autoregistro_controller import (
    AutoregistroController,
)
from src.identidad.interface_adapters.controllers.baja_de_estudiante_controller import (
    BajaDeEstudianteController,
)
from src.identidad.interface_adapters.controllers.cambio_de_inscripcion_controller import (
    CambioDeInscripcionController,
)
from src.identidad.interface_adapters.controllers.comision_cierre_controller import (
    ComisionCierreController,
)
from src.identidad.interface_adapters.controllers.comisiones_controller import ComisionesController
from src.identidad.interface_adapters.controllers.comisiones_query_controller import (
    ComisionesQueryController,
)
from src.identidad.interface_adapters.controllers.cuentas_controller import CuentasController
from src.identidad.interface_adapters.controllers.estudiante_controller import (
    EstudianteController,
)
from src.identidad.interface_adapters.controllers.inscripcion_controller import (
    InscripcionController,
)
from src.identidad.interface_adapters.controllers.inscripciones_de_cuenta_controller import (
    InscripcionesDeCuentaController,
)
from src.identidad.interface_adapters.controllers.invitaciones_controller import (
    InvitacionesController,
)
from src.identidad.interface_adapters.controllers.invitaciones_grupales_controller import (
    InvitacionesGrupalesController,
)
from src.identidad.interface_adapters.controllers.perfil_controller import PerfilController
from src.identidad.interface_adapters.controllers.recuperacion_password_controller import (
    RecuperacionPasswordController,
)
from src.identidad.interface_adapters.controllers.registro_controller import RegistroController
from src.identidad.interface_adapters.controllers.usuarios_controller import UsuariosController
from src.identidad.use_cases.activar_comision import ActivarComisionUseCase
from src.identidad.use_cases.activar_cuenta import ActivarCuentaUseCase
from src.identidad.use_cases.alta_de_estudiante import AltaDeEstudiante
from src.identidad.use_cases.anotarse_en_comision import AnotarseEnComisionUseCase
from src.identidad.use_cases.asignar_docente_a_comision import AsignarDocenteAComisionUseCase
from src.identidad.use_cases.autoregistrar_docente import AutoregistrarDocenteUseCase
from src.identidad.use_cases.autoregistrar_estudiante import AutoregistrarEstudianteUseCase
from src.identidad.use_cases.cambiar_de_comision import CambiarDeComisionUseCase
from src.identidad.use_cases.cambiar_password import CambiarPasswordUseCase
from src.identidad.use_cases.cambiar_por_administrador import CambiarPorAdministradorUseCase
from src.identidad.use_cases.cerrar_comision import CerrarComisionUseCase
from src.identidad.use_cases.confirmar_nueva_password import ConfirmarNuevaPasswordUseCase
from src.identidad.use_cases.crear_comision import CrearComisionUseCase
from src.identidad.use_cases.crear_usuario import CrearUsuarioUseCase
from src.identidad.use_cases.dar_de_baja_estudiante import DarDeBajaEstudianteUseCase
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase
from src.identidad.use_cases.dejar_la_materia import DejarLaMateriaUseCase
from src.identidad.use_cases.editar_comision import EditarComisionUseCase
from src.identidad.use_cases.editar_cuenta import EditarCuentaUseCase
from src.identidad.use_cases.eliminar_comision import EliminarComisionUseCase
from src.identidad.use_cases.eliminar_cuenta import EliminarCuentaUseCase
from src.identidad.use_cases.generar_invitacion import GenerarInvitacionUseCase
from src.identidad.use_cases.generar_invitacion_grupal import GenerarInvitacionGrupalUseCase
from src.identidad.use_cases.iniciar_sesion import IniciarSesionUseCase
from src.identidad.use_cases.inscribir import InscribirUseCase
from src.identidad.use_cases.inscribir_por_administrador import InscribirPorAdministradorUseCase
from src.identidad.use_cases.listar_comisiones_de_cuenta import ListarComisionesDeCuentaUseCase
from src.identidad.use_cases.listar_comisiones_de_materia import ListarComisionesDeMateriaUseCase
from src.identidad.use_cases.listar_comisiones_para_estudiante import (
    ListarComisionesParaEstudianteUseCase,
)
from src.identidad.use_cases.listar_cuentas import ListarCuentasUseCase
from src.identidad.use_cases.listar_estudiantes_de_comision import (
    ListarEstudiantesDeComisionUseCase,
)
from src.identidad.use_cases.listar_materias_del_estudiante import (
    ListarMateriasDelEstudianteUseCase,
)
from src.identidad.use_cases.obtener_comision import ObtenerComisionUseCase
from src.identidad.use_cases.obtener_cuenta import ObtenerCuentaUseCase
from src.identidad.use_cases.obtener_invitacion import ObtenerInvitacionUseCase
from src.identidad.use_cases.obtener_ultima_invitacion_grupal import (
    ObtenerUltimaInvitacionGrupalUseCase,
)
from src.identidad.use_cases.reabrir_comision import ReabrirComisionUseCase
from src.identidad.use_cases.registrar_estudiante import RegistrarEstudianteUseCase
from src.identidad.use_cases.registrar_estudiante_con_materia import (
    RegistrarEstudianteConMateriaUseCase,
)
from src.identidad.use_cases.resetear_password import ResetearPasswordUseCase
from src.identidad.use_cases.revocar_invitacion_grupal import RevocarInvitacionGrupalUseCase
from src.identidad.use_cases.solicitar_recuperacion_password import (
    SolicitarRecuperacionPasswordUseCase,
)
from src.settings import settings
from src.shared.entities.ports.jwt_issuer_port import JWTIssuerPort
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.cuenta_activa import get_cuenta_activa_port
from src.shared.frameworks.db import SessionDep
from src.shared.frameworks.reloj import RelojDelSistema
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer
from src.shared.interface_adapters.security.get_current_user import build_get_current_user
from src.shared.interface_adapters.security.require_rol import require_rol


def get_password_hasher() -> PasswordHasherPort:
    """Provee la implementación de hasher de contraseñas a usar."""
    return BcryptPasswordHasher()


def get_usuarios_controller(session: SessionDep) -> UsuariosController:
    """Arma el `UsuariosController` con sus dependencias concretas."""
    repo = SQLAlchemyUsuarioRepository(session)
    hasher = get_password_hasher()
    return UsuariosController(CrearUsuarioUseCase(repo, hasher))


def get_comisiones_controller(session: SessionDep) -> ComisionesController:
    """Arma el `ComisionesController` con sus dependencias concretas."""
    comision_repo = SQLAlchemyComisionRepository(session)
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    materia_port = MATERIAS.obtener(session)
    comision_query = SQLAlchemyComisionQueryRepository(session)
    return ComisionesController(
        CrearComisionUseCase(comision_repo, materia_port),
        AsignarDocenteAComisionUseCase(comision_repo, usuario_repo),
        EditarComisionUseCase(comision_repo),
        EliminarComisionUseCase(
            comision_repo,
            comision_query,
            SQLAlchemyInvitacionRepository(session),
            EVALUACIONES.obtener(session),
        ),
        ActivarComisionUseCase(comision_repo, SQLAlchemyConflictoDeAperturaRepository(session)),
    )


def get_comision_cierre_controller(session: SessionDep) -> ComisionCierreController:
    """Arma el `ComisionCierreController` con sus dependencias concretas (`US-MF-04a`)."""
    comision_repo = SQLAlchemyComisionRepository(session)
    nombres = SQLAlchemyNombreUsuarioQueryRepository(session)
    return ComisionCierreController(
        CerrarComisionUseCase(
            comision_repo,
            SQLAlchemyComisionQueryRepository(session),
            EVALUACIONES.obtener(session),
            nombres,
            RelojDelSistema(),
        ),
        ReabrirComisionUseCase(
            comision_repo,
            nombres,
            RelojDelSistema(),
            SQLAlchemyConflictoDeAperturaRepository(session),
        ),
    )


def get_comisiones_query_controller(session: SessionDep) -> ComisionesQueryController:
    """Arma el `ComisionesQueryController` con sus dependencias concretas."""
    comision_query = SQLAlchemyComisionQueryRepository(session)
    materia_port = MATERIAS.obtener(session)
    comision_repo = SQLAlchemyComisionRepository(session)
    return ComisionesQueryController(
        ListarComisionesDeMateriaUseCase(comision_query, materia_port),
        ListarEstudiantesDeComisionUseCase(comision_repo, comision_query),
        ObtenerComisionUseCase(comision_repo, SQLAlchemyNombreUsuarioQueryRepository(session)),
    )


def get_notificador() -> NotificadorPort:
    """Provee la implementación de notificador de email a usar."""
    return SmtpNotificador()


def get_invitaciones_controller(session: SessionDep) -> InvitacionesController:
    """Arma el `InvitacionesController` con sus dependencias concretas."""
    comision_repo = SQLAlchemyComisionRepository(session)
    invitacion_repo = SQLAlchemyInvitacionRepository(session)
    notificador = get_notificador()
    materia_port = MATERIAS.obtener(session)
    return InvitacionesController(
        GenerarInvitacionUseCase(comision_repo, invitacion_repo, notificador),
        ObtenerInvitacionUseCase(invitacion_repo, comision_repo, materia_port),
    )


def get_invitaciones_grupales_controller(session: SessionDep) -> InvitacionesGrupalesController:
    """Arma el `InvitacionesGrupalesController` con sus dependencias concretas (`US-ADJ-67`)."""
    comision_repo = SQLAlchemyComisionRepository(session)
    invitacion_repo = SQLAlchemyInvitacionRepository(session)
    return InvitacionesGrupalesController(
        GenerarInvitacionGrupalUseCase(comision_repo, invitacion_repo),
        RevocarInvitacionGrupalUseCase(comision_repo, invitacion_repo),
        ObtenerUltimaInvitacionGrupalUseCase(comision_repo, invitacion_repo),
    )


def get_registro_controller(session: SessionDep) -> RegistroController:
    """Arma el `RegistroController` con sus dependencias concretas."""
    invitacion_repo = SQLAlchemyInvitacionRepository(session)
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    comision_repo = SQLAlchemyComisionRepository(session)
    hasher = get_password_hasher()
    materia_port = MATERIAS.obtener(session)
    return RegistroController(
        RegistrarEstudianteConMateriaUseCase(
            RegistrarEstudianteUseCase(
                invitacion_repo,
                usuario_repo,
                hasher,
                comision_repo,
                AltaDeEstudiante(usuario_repo, SQLAlchemyInscripcionRepository(session)),
            ),
            comision_repo,
            materia_port,
        )
    )


def get_autoregistro_controller(session: SessionDep) -> AutoregistroController:
    """Arma el `AutoregistroController` con sus dependencias concretas."""
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    hasher = get_password_hasher()
    return AutoregistroController(
        AutoregistrarDocenteUseCase(usuario_repo, hasher),
        AutoregistrarEstudianteUseCase(usuario_repo, hasher),
    )


def get_jwt_issuer() -> JWTIssuerPort:
    """Provee la implementación de emisor de JWT a usar."""
    return PyJWTIssuer()


def get_cuentas_controller(session: SessionDep) -> CuentasController:
    """Arma el `CuentasController` con sus dependencias concretas."""
    cuenta_query = SQLAlchemyCuentaQueryRepository(session)
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    comision_query = SQLAlchemyComisionQueryRepository(session)
    evaluacion_consulta = EVALUACIONES.obtener(session)
    token_recuperacion_repo = SQLAlchemyTokenRecuperacionPasswordRepository(session)
    hasher = get_password_hasher()
    return CuentasController(
        ListarCuentasUseCase(cuenta_query),
        ObtenerCuentaUseCase(usuario_repo),
        ResetearPasswordUseCase(usuario_repo, hasher),
        EditarCuentaUseCase(usuario_repo),
        EliminarCuentaUseCase(
            usuario_repo, comision_query, evaluacion_consulta, token_recuperacion_repo
        ),
        ActivarCuentaUseCase(usuario_repo),
    )


def get_estudiante_controller(session: SessionDep) -> EstudianteController:
    """Arma el `EstudianteController` con sus dependencias concretas."""
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    materia_port = MATERIAS.obtener(session)
    return EstudianteController(
        ListarMateriasDelEstudianteUseCase(
            usuario_repo, SQLAlchemyInscripcionRepository(session), materia_port
        )
    )


def get_inscripcion_controller(session: SessionDep) -> InscripcionController:
    """Arma el `InscripcionController` con sus dependencias concretas (`US-13.2.2`)."""
    comisiones = SQLAlchemyComisionRepository(session)
    materias = MATERIAS.obtener(session)
    return InscripcionController(
        ListarComisionesParaEstudianteUseCase(
            SQLAlchemyComisionesAbiertasRepository(session),
            SQLAlchemyCursadasAnterioresRepository(session),
            materias,
        ),
        AnotarseEnComisionUseCase(
            comisiones,
            materias,
            InscribirUseCase(
                comisiones, SQLAlchemyInscripcionRepository(session), RelojDelSistema()
            ),
        ),
    )


def get_inscripciones_de_cuenta_controller(
    session: SessionDep,
) -> InscripcionesDeCuentaController:
    """Arma el `InscripcionesDeCuentaController` con sus dependencias concretas (`US-13.3.2`)."""
    usuarios = SQLAlchemyUsuarioRepository(session)
    comisiones = SQLAlchemyComisionRepository(session)
    materias = MATERIAS.obtener(session)
    inscripciones = SQLAlchemyInscripcionRepository(session)
    reloj = RelojDelSistema()
    return InscripcionesDeCuentaController(
        ListarComisionesDeCuentaUseCase(
            usuarios,
            ListarComisionesParaEstudianteUseCase(
                SQLAlchemyComisionesAbiertasRepository(session),
                SQLAlchemyCursadasAnterioresRepository(session),
                materias,
            ),
        ),
        InscribirPorAdministradorUseCase(
            usuarios,
            AnotarseEnComisionUseCase(
                comisiones, materias, InscribirUseCase(comisiones, inscripciones, reloj)
            ),
        ),
        CambiarPorAdministradorUseCase(
            usuarios,
            CambiarDeComisionUseCase(
                comisiones, materias, inscripciones, EVALUACIONES.obtener(session), reloj
            ),
        ),
    )


def get_baja_de_estudiante_controller(session: SessionDep) -> BajaDeEstudianteController:
    """Arma el `BajaDeEstudianteController` con sus dependencias concretas (`US-13.3.1`)."""
    return BajaDeEstudianteController(
        DarDeBajaEstudianteUseCase(
            SQLAlchemyComisionRepository(session),
            EVALUACIONES.obtener(session),
            DarDeBajaInscripcionUseCase(
                SQLAlchemyInscripcionRepository(session), RelojDelSistema()
            ),
        )
    )


def get_cambio_de_inscripcion_controller(session: SessionDep) -> CambioDeInscripcionController:
    """Arma el `CambioDeInscripcionController` con sus dependencias concretas (`US-13.2.3`)."""
    comisiones = SQLAlchemyComisionRepository(session)
    inscripciones = SQLAlchemyInscripcionRepository(session)
    evaluaciones = EVALUACIONES.obtener(session)
    reloj = RelojDelSistema()
    return CambioDeInscripcionController(
        DejarLaMateriaUseCase(
            comisiones, evaluaciones, DarDeBajaInscripcionUseCase(inscripciones, reloj)
        ),
        CambiarDeComisionUseCase(
            comisiones, MATERIAS.obtener(session), inscripciones, evaluaciones, reloj
        ),
    )


def get_perfil_controller(session: SessionDep) -> PerfilController:
    """Arma el `PerfilController` con sus dependencias concretas."""
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    hasher = get_password_hasher()
    return PerfilController(
        CambiarPasswordUseCase(usuario_repo, hasher, _duracion_bloqueo_temporal())
    )


def _duracion_bloqueo_temporal() -> timedelta:
    """Duración del bloqueo temporal del último Administrador operativo (INV-ID-21)."""
    return timedelta(minutes=settings.administrador_bloqueo_temporal_minutos)


def get_auth_controller(session: SessionDep) -> AuthController:
    """Arma el `AuthController` con sus dependencias concretas."""
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    hasher = get_password_hasher()
    jwt_issuer = get_jwt_issuer()
    return AuthController(
        IniciarSesionUseCase(usuario_repo, hasher, jwt_issuer, _duracion_bloqueo_temporal())
    )


def get_canal_recuperacion() -> CanalRecuperacionPort:
    """Provee la implementación del canal de envío de recuperación de contraseña a usar."""
    return crear_canal_de_recuperacion()


def get_recuperacion_password_controller(session: SessionDep) -> RecuperacionPasswordController:
    """Arma el `RecuperacionPasswordController` con sus dependencias concretas."""
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    token_repo = SQLAlchemyTokenRecuperacionPasswordRepository(session)
    canal_recuperacion = get_canal_recuperacion()
    hasher = get_password_hasher()
    return RecuperacionPasswordController(
        SolicitarRecuperacionPasswordUseCase(
            usuario_repo, token_repo, canal_recuperacion, obtener_limite_de_recuperacion()
        ),
        ConfirmarNuevaPasswordUseCase(usuario_repo, token_repo, hasher),
    )


get_current_user = build_get_current_user(get_jwt_issuer(), get_cuenta_activa_port)
"""Dependency FastAPI que resuelve el `Usuario` autenticado a partir del JWT recibido."""

require_administrador = require_rol([TipoPerfil.ADMINISTRADOR], get_current_user)
"""Dependency que exige rol `administrador` — endpoints de administración de cuentas (RF-02)."""

require_docente = require_rol([TipoPerfil.DOCENTE], get_current_user)
"""Dependency que exige rol `docente` — endpoints de gestión de invitaciones (RF-02)."""

require_docente_o_administrador = require_rol(
    [TipoPerfil.DOCENTE, TipoPerfil.ADMINISTRADOR], get_current_user
)
"""Dependency que exige rol `docente` o `administrador` — consultas de Comisiones que ambos
roles necesitan (selector de Analytics del Docente, gestión de Comisiones del Administrador,
`US-ADJ-23`)."""

require_estudiante = require_rol([TipoPerfil.ESTUDIANTE], get_current_user)
"""Dependency que exige rol `estudiante` — endpoints de autoservicio del Estudiante (RF-11)."""
