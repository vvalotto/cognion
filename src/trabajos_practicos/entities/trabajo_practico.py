"""Agregado `TrabajoPractico`: entregas con rúbrica, pesos y comisiones que lo usan (`RF-27`)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from src.trabajos_practicos.entities.errors import (
    ComisionConTrabajo,
    EntregaNoExiste,
    EntregaYaAnulada,
    NombreVacio,
    PesosInvalidos,
    RubricaFija,
    RubricaInvalida,
    TrabajoNoAplicado,
)


def _nombre_valido(nombre: str) -> str:
    """El nombre sin espacios alrededor; levanta `NombreVacio` si no queda nada."""
    limpio = nombre.strip()
    if not limpio:
        raise NombreVacio()
    return limpio


@dataclass(frozen=True)
class Pesos:
    """Cuánto pesa cada parte en la nota final, en porcentaje (INV-TP-01: suman 100)."""

    entregas: int = 70
    oral: int = 20
    material: int = 10

    def __post_init__(self) -> None:
        """Levanta `PesosInvalidos` si no suman 100 o alguno es negativo."""
        partes = (self.entregas, self.oral, self.material)
        if min(partes) < 0 or sum(partes) != 100:
            raise PesosInvalidos()


@dataclass(frozen=True)
class Criterio:
    """Un criterio de la rúbrica; todos pesan igual."""

    id: UUID
    texto: str


@dataclass(frozen=True)
class ContenidoDeEntrega:
    """Lo que el docente escribe de una entrega (INV-TP-02: al menos un criterio, ninguno vacío)."""

    nombre: str
    consigna: str
    criterios: tuple[str, ...]

    @staticmethod
    def crear(nombre: str, consigna: str, criterios: list[str]) -> ContenidoDeEntrega:
        """Quita los espacios de los bordes y valida el nombre y la rúbrica."""
        textos = tuple(texto.strip() for texto in criterios)
        if not textos or not all(textos):
            raise RubricaInvalida()
        return ContenidoDeEntrega(_nombre_valido(nombre), consigna.strip(), textos)


@dataclass
class Entrega:
    """Una presentación del trabajo práctico, con su rúbrica."""

    id: UUID
    nombre: str = ""
    consigna: str = ""
    criterios: list[Criterio] = field(default_factory=list)
    rubrica_fija: bool = False

    @staticmethod
    def crear(contenido: ContenidoDeEntrega) -> Entrega:
        """Crea una entrega nueva, con la rúbrica editable."""
        entrega = Entrega(uuid4())
        entrega.cambiar(contenido)
        return entrega

    def cambiar(self, contenido: ContenidoDeEntrega) -> None:
        """Cambia la entrega; si la rúbrica es la misma, sus criterios conservan el identificador.

        Levanta `RubricaFija` si ya se evaluó con ella (INV-TP-03).
        """
        if self.rubrica_fija:
            raise RubricaFija()
        self.nombre = contenido.nombre
        self.consigna = contenido.consigna
        if self.textos() != contenido.criterios:
            self.criterios = [Criterio(uuid4(), texto) for texto in contenido.criterios]

    def textos(self) -> tuple[str, ...]:
        """Los textos de la rúbrica, en orden."""
        return tuple(criterio.texto for criterio in self.criterios)


@dataclass(frozen=True)
class Anulacion:
    """Una entrega que dejó de contar en una comisión, con quién y cuándo lo decidió."""

    entrega_id: UUID
    docente_id: UUID
    anulada_en: datetime


@dataclass
class Aplicacion:
    """El uso del trabajo práctico en una comisión."""

    comision_id: UUID
    anulaciones: list[Anulacion] = field(default_factory=list)

    def esta_anulada(self, entrega_id: UUID) -> bool:
        """Si la entrega está anulada en esta comisión."""
        return any(anulacion.entrega_id == entrega_id for anulacion in self.anulaciones)


@dataclass
class TrabajoPractico:
    """El trabajo práctico de una materia, común a las comisiones a las que se aplica."""

    id: UUID
    materia_id: UUID
    nombre: str
    creado_por: UUID
    creado_en: datetime
    pesos: Pesos = field(default_factory=Pesos)
    entregas: list[Entrega] = field(default_factory=list)
    aplicaciones: list[Aplicacion] = field(default_factory=list)

    @staticmethod
    def definir(
        materia_id: UUID, nombre: str, docente_id: UUID, ahora: datetime
    ) -> TrabajoPractico:
        """Crea un trabajo práctico sin entregas, con los pesos 70/20/10."""
        return TrabajoPractico(
            id=uuid4(),
            materia_id=materia_id,
            nombre=_nombre_valido(nombre),
            creado_por=docente_id,
            creado_en=ahora,
        )

    def copiar(self, docente_id: UUID, ahora: datetime) -> TrabajoPractico:
        """Un trabajo nuevo con el mismo nombre, pesos, entregas, consignas y criterios.

        No lleva las comisiones, las anulaciones ni las marcas de rúbrica fija.
        """
        copia = TrabajoPractico.definir(self.materia_id, self.nombre, docente_id, ahora)
        copia.pesos = self.pesos
        copia.entregas = [
            Entrega.crear(ContenidoDeEntrega(e.nombre, e.consigna, e.textos()))
            for e in self.entregas
        ]
        return copia

    def cambiar(self, nombre: str, pesos: Pesos) -> None:
        """Cambia el nombre y los pesos."""
        self.nombre = _nombre_valido(nombre)
        self.pesos = pesos

    def agregar_entrega(self, contenido: ContenidoDeEntrega) -> Entrega:
        """Agrega una entrega al final (INV-TP-04)."""
        entrega = Entrega.crear(contenido)
        self.entregas.append(entrega)
        return entrega

    def cambiar_entrega(self, entrega_id: UUID, contenido: ContenidoDeEntrega) -> None:
        """Cambia una entrega en todas las comisiones donde se usa el trabajo."""
        _buscar_entrega(self.entregas, entrega_id).cambiar(contenido)

    def aplicar_a(self, comision_id: UUID) -> None:
        """Lo aplica a una comisión; levanta `ComisionConTrabajo` si ya estaba aplicado."""
        if any(a.comision_id == comision_id for a in self.aplicaciones):
            raise ComisionConTrabajo()
        self.aplicaciones.append(Aplicacion(comision_id))

    def anular_entrega(
        self, entrega_id: UUID, comision_id: UUID, docente_id: UUID, ahora: datetime
    ) -> None:
        """La entrega deja de contar en esa comisión; en las demás no cambia nada."""
        aplicacion = _buscar_aplicacion(self.aplicaciones, comision_id)
        entrega = _buscar_entrega(self.entregas, entrega_id)
        if aplicacion.esta_anulada(entrega.id):
            raise EntregaYaAnulada()
        aplicacion.anulaciones.append(Anulacion(entrega.id, docente_id, ahora))

    def exigir_vigente(self, entrega_id: UUID, comision_id: UUID) -> None:
        """Levanta si la entrega no es de este trabajo o está anulada en la comisión."""
        _buscar_entrega(self.entregas, entrega_id)
        if self.aplicacion_en(comision_id).esta_anulada(entrega_id):
            raise EntregaYaAnulada()

    def entrega(self, entrega_id: UUID) -> Entrega:
        """La entrega con ese id; levanta `EntregaNoExiste` si no es de este trabajo."""
        return _buscar_entrega(self.entregas, entrega_id)

    def vigentes_en(self, comision_id: UUID) -> list[Entrega]:
        """Las entregas que cuentan en esa comisión, en orden."""
        aplicacion = self.aplicacion_en(comision_id)
        return [entrega for entrega in self.entregas if not aplicacion.esta_anulada(entrega.id)]

    def aplicacion_en(self, comision_id: UUID) -> Aplicacion:
        """La aplicación en esa comisión; levanta `TrabajoNoAplicado` si no está."""
        return _buscar_aplicacion(self.aplicaciones, comision_id)


def _buscar_entrega(entregas: list[Entrega], entrega_id: UUID) -> Entrega:
    """La entrega con ese id; levanta `EntregaNoExiste` si no está."""
    for entrega in entregas:
        if entrega.id == entrega_id:
            return entrega
    raise EntregaNoExiste(entrega_id)


def _buscar_aplicacion(aplicaciones: list[Aplicacion], comision_id: UUID) -> Aplicacion:
    """La aplicación en esa comisión; levanta `TrabajoNoAplicado` si no está."""
    for aplicacion in aplicaciones:
        if aplicacion.comision_id == comision_id:
            return aplicacion
    raise TrabajoNoAplicado(comision_id)
