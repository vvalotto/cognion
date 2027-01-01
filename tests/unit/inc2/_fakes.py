"""Fakes en memoria de los puertos del BC Banco de Preguntas, para tests unitarios."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.errors import PreguntaInactiva
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.entities.ports.banco_repository_port import BancoRepositoryPort
from src.banco_preguntas.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.banco_preguntas.entities.ports.materia_repository_port import MateriaRepositoryPort
from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort
from src.banco_preguntas.entities.ports.uso_de_materia_port import UsoDeMateriaPort
from src.banco_preguntas.entities.ports.uso_de_preguntas_port import (
    ActividadQueSortea,
    SesionEnVivoSinTerminar,
    UsoDePreguntasPort,
)
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)
from src.banco_preguntas.entities.resultado_paginado_preguntas import (
    ResultadoPaginadoPreguntas,
)
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)


class FakeMateriaRepository(MateriaRepositoryPort):
    """Repositorio de materias en memoria."""

    def __init__(self) -> None:
        """Inicializa el almacenamiento en memoria."""
        self.materias: dict[UUID, Materia] = {}

    async def guardar(self, materia: Materia) -> None:
        """Guarda una materia nueva."""
        self.materias[materia.id] = materia

    async def obtener_por_nombre(self, nombre: str) -> Materia | None:
        """Busca una materia por nombre, o `None` si no existe."""
        for materia in self.materias.values():
            if materia.nombre == nombre:
                return materia
        return None

    async def obtener_por_id(self, materia_id: UUID) -> Materia | None:
        """Busca una materia por id, o `None` si no existe."""
        return self.materias.get(materia_id)

    async def actualizar(self, materia: Materia) -> None:
        """Guarda cambios sobre una materia existente."""
        self.materias[materia.id] = materia

    async def eliminar(self, materia_id: UUID) -> None:
        """Borra físicamente una materia."""
        self.materias.pop(materia_id, None)

    async def listar(self, incluir_inactivas: bool = False) -> list[Materia]:
        """Lista las materias activas; con `incluir_inactivas=True`, también las deshabilitadas."""
        if incluir_inactivas:
            return list(self.materias.values())
        return [m for m in self.materias.values() if m.activa]


DOCENTE_DE_PRUEBA = UUID(int=8)
"""Docente asignado a toda materia: para los tests que no tratan de la autorización (`US-RT-10`)."""


class FakeUsoDeMateria(UsoDeMateriaPort):
    """Materias con trabajos prácticos, en memoria (`US-14.1.1`)."""

    def __init__(self) -> None:
        """Empieza sin ninguna."""
        self.con_trabajos: set[UUID] = set()

    async def tiene_trabajos_practicos(self, materia_id: UUID) -> bool:
        """Si la materia está en el conjunto."""
        return materia_id in self.con_trabajos


class FakeComisionConsultaPort(ComisionConsultaPort):
    """Puerto de consulta de Comisión en memoria (Banco de Preguntas → Identidad)."""

    def __init__(self) -> None:
        """Inicializa el conjunto de materias con Comisiones asociadas."""
        self.materias_con_comisiones: set[UUID] = set()
        self.docentes_asignados_por_materia: dict[UUID, set[UUID]] = {}

    async def tiene_comisiones(self, materia_id: UUID) -> bool:
        """Indica si existe alguna comisión que referencie esta materia."""
        return materia_id in self.materias_con_comisiones

    async def esta_asignado_a_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Indica si el docente tiene al menos una comisión asignada en esa materia (`US-ADJ-57`)."""
        return docente_id == DOCENTE_DE_PRUEBA or docente_id in (
            self.docentes_asignados_por_materia.get(materia_id, set())
        )


class FakeBancoRepository(BancoRepositoryPort):
    """Repositorio de bancos en memoria."""

    def __init__(self) -> None:
        """Inicializa el almacenamiento en memoria."""
        self.bancos: dict[UUID, Banco] = {}

    async def guardar(self, banco: Banco) -> None:
        """Guarda un banco nuevo."""
        self.bancos[banco.id] = banco

    async def obtener_por_id(self, banco_id: UUID) -> Banco | None:
        """Busca un banco por id, o `None` si no existe."""
        return self.bancos.get(banco_id)

    async def obtener_por_materia_id(self, materia_id: UUID) -> Banco | None:
        """Busca el banco de una materia, o `None` si no existe."""
        for banco in self.bancos.values():
            if banco.materia_id == materia_id:
                return banco
        return None


class FakePreguntaRepository(PreguntaRepositoryPort):
    """Repositorio de preguntas en memoria."""

    def __init__(self) -> None:
        """Inicializa el almacenamiento en memoria."""
        self.preguntas: dict[
            UUID, PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso
        ] = {}

    async def guardar(
        self, pregunta: PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso
    ) -> None:
        """Guarda una pregunta nueva."""
        self.preguntas[pregunta.id] = pregunta

    async def obtener_por_id(
        self, pregunta_id: UUID
    ) -> PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso | None:
        """Busca una pregunta por id, o `None` si no existe."""
        return self.preguntas.get(pregunta_id)

    async def actualizar(
        self, pregunta: PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso
    ) -> None:
        """Persiste los cambios de una pregunta ya existente."""
        self.preguntas[pregunta.id] = pregunta

    async def reemplazar(
        self,
        anterior: PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso,
        nueva: PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso,
    ) -> None:
        """Guarda la nueva y la baja de la anterior; rechaza si la anterior no está guardada."""
        if anterior.id not in self.preguntas:
            raise PreguntaInactiva(anterior.id)
        self.preguntas[anterior.id] = anterior
        self.preguntas[nueva.id] = nueva

    async def existen_preguntas(self, banco_id: UUID) -> bool:
        """Indica si el banco tiene alguna pregunta, activa o no."""
        return any(pregunta.banco_id == banco_id for pregunta in self.preguntas.values())

    async def filtrar(
        self,
        banco_id: UUID,
        unidad: str | None = None,
        tema: str | None = None,
        dificultad: str | None = None,
        importancia: str | None = None,
        pagina: int | None = None,
        tamanio_pagina: int | None = None,
    ) -> ResultadoPaginadoPreguntas:
        """Lista en memoria las preguntas activas del banco que matchean los filtros."""
        coincidencias = sorted(
            (
                pregunta
                for pregunta in self.preguntas.values()
                if pregunta.banco_id == banco_id
                and pregunta.activa
                and (unidad is None or pregunta.unidad_tematica == unidad)
                and (tema is None or pregunta.tema == tema)
                and (dificultad is None or pregunta.dificultad.value == dificultad)
                and (importancia is None or pregunta.importancia.value == importancia)
            ),
            key=lambda pregunta: (pregunta.fecha_creacion, str(pregunta.id)),
        )
        total = len(coincidencias)
        if pagina is not None and tamanio_pagina is not None:
            inicio = (pagina - 1) * tamanio_pagina
            coincidencias = coincidencias[inicio : inicio + tamanio_pagina]
        return ResultadoPaginadoPreguntas(preguntas=coincidencias, total=total)


class FakeUsoDePreguntasPort(UsoDePreguntasPort):
    """Puerto de uso de preguntas en memoria: las listas se precargan a mano (`US-RT-01`)."""

    def __init__(self) -> None:
        """Arranca sin actividades ni sesiones que usen preguntas."""
        self.actividades: list[ActividadQueSortea] = []
        self.sesiones: list[SesionEnVivoSinTerminar] = []
        self.materias_consultadas: list[UUID] = []

    async def actividades_que_pueden_iniciarse(self, materia_id: UUID) -> list[ActividadQueSortea]:
        """Devuelve las actividades precargadas y anota la materia consultada."""
        self.materias_consultadas.append(materia_id)
        return list(self.actividades)

    async def sesiones_sin_terminar_con(self, pregunta_id: UUID) -> list[SesionEnVivoSinTerminar]:
        """Devuelve las sesiones precargadas, sin importar la pregunta."""
        return list(self.sesiones)


def crear_verificador(
    banco_repo: BancoRepositoryPort,
    comision_consulta: ComisionConsultaPort,
    materia_repo: MateriaRepositoryPort | None = None,
) -> VerificarAutorizacionMateriaService:
    """El servicio de autorización por materia armado con los dobles del test (`US-RT-10`)."""
    return VerificarAutorizacionMateriaService(
        banco_repo, comision_consulta, materia_repo or FakeMateriaRepository()
    )
