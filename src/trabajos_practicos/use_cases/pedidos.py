"""Lo que un docente pide sobre un trabajo práctico, en un solo objeto."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_de_entrega import Valor
from src.trabajos_practicos.entities.grupo import Asignacion
from src.trabajos_practicos.entities.trabajo_practico import ContenidoDeEntrega


@dataclass(frozen=True)
class PedidoSobreTrabajo:
    """Quién pide y sobre qué trabajo."""

    docente_id: UUID
    trabajo_id: UUID


@dataclass(frozen=True)
class PedidoEnComision(PedidoSobreTrabajo):
    """Lo anterior, en una comisión."""

    comision_id: UUID


@dataclass(frozen=True)
class PedidoDeEntrega(PedidoSobreTrabajo):
    """Lo anterior, con lo que el docente escribió de la entrega."""

    nombre: str
    consigna: str
    criterios: list[str]

    def contenido(self) -> ContenidoDeEntrega:
        """El contenido validado; levanta si falta el nombre o algún criterio."""
        return ContenidoDeEntrega.crear(self.nombre, self.consigna, self.criterios)


@dataclass(frozen=True)
class PedidoSobreGrupo:
    """Quién pide y sobre qué grupo."""

    docente_id: UUID
    grupo_id: UUID


@dataclass(frozen=True)
class PedidoDeArmar(PedidoEnComision):
    """Con qué estudiantes se arma un grupo de la comisión."""

    estudiantes: list[UUID]


@dataclass(frozen=True)
class PedidoDeSumar(PedidoSobreGrupo):
    """Qué estudiantes se suman al grupo."""

    estudiantes: list[UUID]


@dataclass(frozen=True)
class PedidoDeCambioDeGrupo(PedidoSobreGrupo):
    """Qué integrante deja el grupo y a cuál pasa."""

    estudiante_id: UUID
    destino_id: UUID

    def movimiento(self) -> tuple[UUID, UUID, UUID]:
        """De qué grupo, a qué grupo y quién."""
        return self.grupo_id, self.destino_id, self.estudiante_id


@dataclass(frozen=True)
class PedidoDeDocentes(PedidoSobreGrupo):
    """Quiénes evalúan al grupo; con `entrega_id`, solo en esa entrega."""

    docentes: list[UUID]
    entrega_id: UUID | None = None

    def asignacion(self) -> Asignacion:
        """La asignación validada; levanta si es de una entrega y no trae docentes."""
        return Asignacion.crear(self.docentes, self.entrega_id)


@dataclass(frozen=True)
class PedidoDeEvaluacion(PedidoSobreGrupo):
    """Quién evalúa, a qué grupo y en qué entrega."""

    entrega_id: UUID


@dataclass(frozen=True)
class PedidoDeMarca(PedidoDeEvaluacion):
    """Con qué valor se marca un criterio."""

    criterio_id: UUID
    valor: str

    def marca(self) -> tuple[UUID, Valor]:
        """El criterio y su valor."""
        return self.criterio_id, Valor(self.valor)


@dataclass(frozen=True)
class PedidoDeObservacion(PedidoDeEvaluacion):
    """La observación, que reemplaza a la anterior."""

    texto: str


@dataclass(frozen=True)
class PedidoDeCierre(PedidoDeEvaluacion):
    """Cerrar la entrega con la nota que se vio en la pantalla."""

    nota: str

    def nota_vista(self) -> Decimal:
        """La nota, con sus dos decimales."""
        return Decimal(self.nota)


@dataclass(frozen=True)
class PedidoDeMaterial(PedidoSobreGrupo):
    """Con qué valor se califica el material del grupo."""

    valor: str

    def calificacion(self) -> Valor:
        """El valor."""
        return Valor(self.valor)


@dataclass(frozen=True)
class PedidoDeOral(PedidoSobreGrupo):
    """Qué nota le pone quien pide al oral de un estudiante."""

    estudiante_id: UUID
    nota: int


@dataclass(frozen=True)
class PedidoDeAusencia(PedidoSobreGrupo):
    """Si un estudiante faltó al oral."""

    estudiante_id: UUID
    ausente: bool


@dataclass(frozen=True)
class PedidoDeCierreFinal(PedidoSobreGrupo):
    """Cerrar la nota final con las que se vieron en la pantalla, por estudiante."""

    notas: dict[UUID, int]
