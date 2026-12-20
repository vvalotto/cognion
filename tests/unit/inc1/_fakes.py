from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from src.identidad.entities.bloqueo_cuenta import es_administrador_operativo
from src.identidad.entities.comision import Comision
from src.identidad.entities.conflicto_de_apertura import EstudianteEnOtraComision
from src.identidad.entities.inscripcion import Inscripcion
from src.identidad.entities.invitacion import Invitacion
from src.identidad.entities.ports.canal_recuperacion_port import CanalRecuperacionPort
from src.identidad.entities.ports.comision_query_port import (
    ComisionQueryPort,
    EstudianteConEmail,
    EstudianteResumen,
)
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.conflicto_de_apertura_port import ConflictoDeAperturaPort
from src.identidad.entities.ports.cuenta_query_port import CuentaQueryPort
from src.identidad.entities.ports.evaluacion_consulta_port import (
    EvaluacionConsultaPort,
    TrabajoEnCurso,
)
from src.identidad.entities.ports.inscripcion_repository_port import InscripcionRepositoryPort
from src.identidad.entities.ports.invitacion_repository_port import InvitacionRepositoryPort
from src.identidad.entities.ports.limite_de_recuperacion_port import LimiteDeRecuperacionPort
from src.identidad.entities.ports.materia_port import MateriaDTO, MateriaPort
from src.identidad.entities.ports.nombre_usuario_query_port import NombreUsuarioQueryPort
from src.identidad.entities.ports.notificador_port import NotificadorPort
from src.identidad.entities.ports.password_hasher_port import PasswordHasherPort
from src.identidad.entities.ports.token_recuperacion_password_repository_port import (
    TokenRecuperacionPasswordRepositoryPort,
)
from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.entities.resultado_paginado_cuentas import ResultadoPaginadoCuentas
from src.identidad.entities.token_recuperacion_password import TokenRecuperacionPassword
from src.identidad.entities.usuario import Usuario
from src.shared.entities.errors import JWTInvalido
from src.shared.entities.jwt import JWT, JWTPayload
from src.shared.entities.ports.jwt_issuer_port import JWTIssuerPort
from src.shared.entities.tipo_perfil import TipoPerfil


class FakeUsuarioRepository(UsuarioRepositoryPort):
    def __init__(self) -> None:
        self.usuarios: dict[UUID, Usuario] = {}

    async def existe_email(self, email: str) -> bool:
        return any(u.email == email.strip().lower() for u in self.usuarios.values())

    async def guardar(self, usuario: Usuario) -> None:
        self.usuarios[usuario.id] = usuario

    async def obtener_por_id(self, usuario_id: UUID) -> Usuario | None:
        return self.usuarios.get(usuario_id)

    async def obtener_por_email(self, email: str) -> Usuario | None:
        return next((u for u in self.usuarios.values() if u.email == email.strip().lower()), None)

    async def actualizar(self, usuario: Usuario) -> None:
        self.usuarios[usuario.id] = usuario

    async def incrementar_intentos_login(self, usuario_id: UUID) -> int:
        guardado = self.usuarios[usuario_id]
        guardado.intentos_fallidos_login += 1
        return guardado.intentos_fallidos_login

    async def incrementar_intentos_password(self, usuario_id: UUID) -> int:
        guardado = self.usuarios[usuario_id]
        guardado.intentos_fallidos_password += 1
        return guardado.intentos_fallidos_password

    async def eliminar(self, usuario_id: UUID) -> None:
        self.usuarios.pop(usuario_id, None)

    async def contar_administradores_operativos(self, excluyendo: UUID | None = None) -> int:
        return sum(
            1
            for u in self.usuarios.values()
            if u.id != excluyendo and es_administrador_operativo(u)
        )


class FakeCuentaQueryRepository(CuentaQueryPort):
    def __init__(self) -> None:
        self.usuarios: dict[UUID, Usuario] = {}

    async def listar(
        self,
        rol: TipoPerfil | None,
        estado: str | None,
        busqueda: str | None,
        pagina: int = 1,
        tamanio_pagina: int = 20,
        incluir_inactivas: bool = False,
    ) -> ResultadoPaginadoCuentas:
        resultado = list(self.usuarios.values())
        if not incluir_inactivas:
            resultado = [u for u in resultado if not u.deshabilitada]
        if rol is not None:
            resultado = [u for u in resultado if u.tipo_perfil == rol]
        if estado == "activa":
            resultado = [u for u in resultado if not u.bloqueada and not u.deshabilitada]
        elif estado == "bloqueada":
            resultado = [u for u in resultado if u.bloqueada and not u.deshabilitada]
        elif estado == "inactiva":
            resultado = [u for u in resultado if u.deshabilitada]
        if busqueda:
            patron = busqueda.lower()
            resultado = [
                u for u in resultado if patron in u.nombre.lower() or patron in u.email.lower()
            ]
        resultado.sort(key=lambda u: (u.creado_en, str(u.id)))
        total = len(resultado)
        inicio = (pagina - 1) * tamanio_pagina
        pagina_resultado = resultado[inicio : inicio + tamanio_pagina]
        return ResultadoPaginadoCuentas(cuentas=pagina_resultado, total=total)


class FakeComisionRepository(ComisionRepositoryPort):
    def __init__(self) -> None:
        self.comisiones: dict[UUID, Comision] = {}

    async def guardar(self, comision: Comision) -> None:
        self.comisiones[comision.id] = comision

    async def obtener_por_id(self, comision_id: UUID) -> Comision | None:
        return self.comisiones.get(comision_id)

    async def actualizar(self, comision: Comision) -> None:
        self.comisiones[comision.id] = comision

    async def eliminar(self, comision_id: UUID) -> None:
        self.comisiones.pop(comision_id, None)


def comision_repo_para(*comision_ids: UUID) -> FakeComisionRepository:
    """Un repositorio con una comisión activa y abierta por cada id (`US-RT-05`)."""
    repo = FakeComisionRepository()
    for comision_id in comision_ids:
        comision = Comision.crear(uuid4(), "Lu 10-12", uuid4())
        comision.id = comision_id
        repo.comisiones[comision_id] = comision
    return repo


class FakeInscripcionRepository(InscripcionRepositoryPort):
    """Inscripciones en memoria (`US-13.1.1`)."""

    def __init__(self, comisiones: FakeComisionRepository | None = None) -> None:
        """Con `comisiones` puede resolver si un estudiante cursa una materia."""
        self.inscripciones: dict[tuple[UUID, UUID], Inscripcion] = {}
        self.estudiantes_inexistentes: set[UUID] = set()
        self._comisiones = comisiones or FakeComisionRepository()

    async def bloquear_estudiante(self, estudiante_id: UUID) -> bool:
        return estudiante_id not in self.estudiantes_inexistentes

    async def obtener(self, estudiante_id: UUID, comision_id: UUID) -> Inscripcion | None:
        return self.inscripciones.get((estudiante_id, comision_id))

    async def materias_activas(self, estudiante_id: UUID) -> list[UUID]:
        materias = [
            self._comisiones.comisiones[comision_id].materia_id
            for (estudiante, comision_id), inscripcion in self.inscripciones.items()
            if estudiante == estudiante_id and inscripcion.esta_activa
        ]
        return list(dict.fromkeys(materias))

    async def comision_que_cursa(self, estudiante_id: UUID, materia_id: UUID) -> UUID | None:
        for (estudiante, comision_id), inscripcion in self.inscripciones.items():
            comision = self._comisiones.comisiones.get(comision_id)
            if (
                estudiante == estudiante_id
                and inscripcion.esta_activa
                and comision is not None
                and comision.materia_id == materia_id
                and comision.activa
                and not comision.cerrada
            ):
                return comision_id
        return None

    async def guardar(self, inscripcion: Inscripcion) -> None:
        clave = (inscripcion.estudiante_id, inscripcion.comision_id)
        self.inscripciones[clave] = inscripcion


class FakeComisionQueryRepository(ComisionQueryPort):
    def __init__(self) -> None:
        self.comisiones_por_materia: dict[UUID, list[Comision]] = {}
        self.estudiantes_por_comision: dict[UUID, list[EstudianteResumen]] = {}
        self.estudiantes_con_email_por_comision: dict[UUID, list[EstudianteConEmail]] = {}
        self.docentes_con_comisiones: set[UUID] = set()

    def agregar_comision(self, comision: Comision) -> None:
        self.comisiones_por_materia.setdefault(comision.materia_id, []).append(comision)

    async def listar_comisiones_por_materia(
        self, materia_id: UUID, incluir_inactivas: bool = False
    ) -> list[Comision]:
        comisiones = self.comisiones_por_materia.get(materia_id, [])
        if incluir_inactivas:
            return comisiones
        return [comision for comision in comisiones if comision.activa]

    async def listar_estudiantes(self, comision_id: UUID) -> list[EstudianteResumen]:
        return self.estudiantes_por_comision.get(comision_id, [])

    async def tiene_inscripciones(self, comision_id: UUID) -> bool:
        return bool(self.estudiantes_por_comision.get(comision_id))

    async def listar_estudiantes_con_email(self, comision_id: UUID) -> list[EstudianteConEmail]:
        return self.estudiantes_con_email_por_comision.get(comision_id, [])

    async def tiene_comisiones_asignadas(self, docente_id: UUID) -> bool:
        return docente_id in self.docentes_con_comisiones

    async def docente_pertenece_a_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        for comisiones in self.comisiones_por_materia.values():
            for comision in comisiones:
                if comision.id == comision_id:
                    return docente_id in comision.docentes_asignados
        return False

    async def docente_tiene_comision_en_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        return any(
            docente_id in comision.docentes_asignados
            for comision in self.comisiones_por_materia.get(materia_id, [])
        )

    async def existe_comision_en_materia(self, materia_id: UUID) -> bool:
        return bool(self.comisiones_por_materia.get(materia_id))


class FakeEvaluacionConsultaPort(EvaluacionConsultaPort):
    def __init__(self) -> None:
        self.estudiantes_con_evaluaciones: set[UUID] = set()
        self.estudiantes_en_vivo: set[UUID] = set()
        self.comisiones_con_actividad: set[UUID] = set()
        self.trabajo = TrabajoEnCurso(evaluaciones=0, sesiones=0, actividades=0)
        self.consultas_de_trabajo: list[tuple[UUID, UUID, list[UUID], datetime]] = []
        self.sin_terminar: dict[tuple[UUID, UUID], list[str]] = {}

    async def titulos_sin_terminar(
        self, estudiante_id: UUID, comision_id: UUID, materia_id: UUID
    ) -> list[str]:
        return self.sin_terminar.get((estudiante_id, comision_id), [])

    async def tiene_evaluaciones(self, estudiante_id: UUID) -> bool:
        return estudiante_id in self.estudiantes_con_evaluaciones

    async def tiene_participaciones_en_vivo(self, estudiante_id: UUID) -> bool:
        return estudiante_id in self.estudiantes_en_vivo

    async def comision_tiene_actividad(self, comision_id: UUID, materia_id: UUID) -> bool:
        return comision_id in self.comisiones_con_actividad

    async def trabajo_en_curso(
        self, comision_id: UUID, materia_id: UUID, estudiantes_ids: list[UUID], ahora: datetime
    ) -> TrabajoEnCurso:
        self.consultas_de_trabajo.append((comision_id, materia_id, estudiantes_ids, ahora))
        return self.trabajo


class FakeNombreUsuarioQuery(NombreUsuarioQueryPort):
    """Nombres de usuario en memoria (`US-MF-04a`)."""

    def __init__(self, nombres: dict[UUID, str] | None = None) -> None:
        """Arranca con los nombres dados."""
        self.nombres = nombres or {}

    async def obtener_nombres(self, ids: list[UUID]) -> dict[UUID, str]:
        """Devuelve los nombres conocidos entre los ids pedidos."""
        return {i: self.nombres[i] for i in ids if i in self.nombres}


class FakeMateriaPort(MateriaPort):
    def __init__(self) -> None:
        self.materias: dict[UUID, MateriaDTO] = {}

    def agregar(self, materia_id: UUID, nombre: str) -> None:
        self.materias[materia_id] = MateriaDTO(id=materia_id, nombre=nombre)

    async def obtener(self, materia_id: UUID) -> MateriaDTO | None:
        return self.materias.get(materia_id)


class FakePasswordHasher(PasswordHasherPort):
    def hash(self, password: str) -> str:
        return f"hashed:{password}"

    def verificar(self, password: str, password_hash: str) -> bool:
        return password_hash == f"hashed:{password}"

    async def hash_async(self, password: str) -> str:
        return self.hash(password)

    async def verificar_async(self, password: str, password_hash: str) -> bool:
        return self.verificar(password, password_hash)


class FakeInvitacionRepository(InvitacionRepositoryPort):
    def __init__(self) -> None:
        self.invitaciones: dict[UUID, Invitacion] = {}

    async def guardar(self, invitacion: Invitacion) -> None:
        self.invitaciones[invitacion.id] = invitacion

    async def obtener_por_token(self, token: str) -> Invitacion | None:
        return next((i for i in self.invitaciones.values() if i.token == token), None)

    async def actualizar(self, invitacion: Invitacion) -> None:
        self.invitaciones[invitacion.id] = invitacion

    async def obtener_por_id(self, invitacion_id: UUID) -> Invitacion | None:
        return self.invitaciones.get(invitacion_id)

    async def obtener_grupal_vigente(self, comision_id: UUID, ahora: datetime) -> Invitacion | None:
        return next(
            (
                i
                for i in self.invitaciones.values()
                if i.comision_id == comision_id and i.grupal and i.es_vigente(ahora)
            ),
            None,
        )

    async def obtener_ultima_grupal(self, comision_id: UUID) -> Invitacion | None:
        grupales = [
            i for i in self.invitaciones.values() if i.comision_id == comision_id and i.grupal
        ]
        return max(grupales, key=lambda i: i.generada_en, default=None)

    async def reemplazar(self, anterior: Invitacion | None, nueva: Invitacion) -> None:
        if anterior is not None:
            self.invitaciones[anterior.id] = anterior
        self.invitaciones[nueva.id] = nueva

    async def incrementar_usos(self, invitacion_id: UUID) -> None:
        self.invitaciones[invitacion_id].usos += 1

    async def obtener_individual_bloqueada(self, invitacion_id: UUID) -> Invitacion | None:
        return self.invitaciones.get(invitacion_id)

    async def existe_de_comision(self, comision_id: UUID) -> bool:
        return any(i.comision_id == comision_id for i in self.invitaciones.values())


class FakeNotificador(NotificadorPort):
    def __init__(self) -> None:
        self.enviados: list[tuple[str, str]] = []
        self.materias: list[UUID | None] = []

    async def enviar_invitacion(
        self, email_destinatario: str, token: str, materia_id: UUID | None = None
    ) -> None:
        self.enviados.append((email_destinatario, token))
        self.materias.append(materia_id)


class FakeJWTIssuer(JWTIssuerPort):
    def __init__(self) -> None:
        self.emitidos: list[tuple[UUID, TipoPerfil]] = []
        self.payload_a_devolver: JWTPayload | None = None
        self.excepcion_a_levantar: Exception | None = None

    def emitir(self, usuario_id: UUID, rol: TipoPerfil, nombre: str = "") -> JWT:
        self.emitidos.append((usuario_id, rol))
        return JWT(
            token=f"fake-token:{usuario_id}:{rol.value}",
            rol=rol,
            expira_en=datetime.now(UTC) + timedelta(minutes=60),
        )

    def verificar(self, token: str) -> JWTPayload:
        if self.excepcion_a_levantar is not None:
            raise self.excepcion_a_levantar
        if self.payload_a_devolver is not None:
            return self.payload_a_devolver
        raise JWTInvalido()


class FakeTokenRecuperacionPasswordRepository(TokenRecuperacionPasswordRepositoryPort):
    def __init__(self) -> None:
        self.tokens: dict[UUID, TokenRecuperacionPassword] = {}

    async def guardar(self, token: TokenRecuperacionPassword) -> None:
        self.tokens[token.id] = token

    async def obtener_por_token(self, token: str) -> TokenRecuperacionPassword | None:
        return next((t for t in self.tokens.values() if t.token == token), None)

    async def invalidar_activos_de(self, usuario_id: UUID, ahora: datetime) -> None:
        for token in self.tokens.values():
            if token.usuario_id == usuario_id and token.usado_en is None:
                token.usado_en = ahora

    async def actualizar(self, token: TokenRecuperacionPassword) -> None:
        self.tokens[token.id] = token

    async def eliminar_de(self, usuario_id: UUID) -> None:
        self.tokens = {
            id_: token for id_, token in self.tokens.items() if token.usuario_id != usuario_id
        }


class FakeLimiteDeRecuperacion(LimiteDeRecuperacionPort):
    """Admite todos los pedidos salvo que se le pida rechazar (`US-RT-09`)."""

    def __init__(self, admite: bool = True) -> None:
        self.admite = admite
        self.consultas: list[tuple[str, str]] = []

    def admitir(self, correo: str, origen: str) -> bool:
        self.consultas.append((correo, origen))
        return self.admite


class FakeCanalRecuperacion(CanalRecuperacionPort):
    def __init__(self, falla: bool = False) -> None:
        self.enviados: list[tuple[str, str]] = []
        self._falla = falla

    async def enviar_recuperacion(self, email_destinatario: str, token: str) -> None:
        if self._falla:
            raise RuntimeError("Fallo simulado de envío")
        self.enviados.append((email_destinatario, token))


class FakeConflictoDeApertura(ConflictoDeAperturaPort):
    """Devuelve los choques sembrados por comisión y anota a quiénes se bloqueó."""

    def __init__(self) -> None:
        self.choques: dict[UUID, list[EstudianteEnOtraComision]] = {}
        self.bloqueadas: list[UUID] = []

    async def bloquear_inscriptos(self, comision_id: UUID) -> None:
        self.bloqueadas.append(comision_id)

    async def en_otra_abierta(
        self, comision_id: UUID, materia_id: UUID
    ) -> list[EstudianteEnOtraComision]:
        return self.choques.get(comision_id, [])
