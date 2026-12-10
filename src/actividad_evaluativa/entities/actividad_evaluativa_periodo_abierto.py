"""Aggregate `ActividadEvaluativaPeriodoAbierto` (`BC-actividad-evaluativa-modelo.md` §5)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from src.actividad_evaluativa.entities.errors import (
    ActividadYaCerrada,
    CantidadIntentosInvalida,
    ComisionesRequeridas,
    ComisionesYaAsignadas,
    NoSePuedeAcortarConEvaluacionesActivas,
    PeriodoInvalido,
)
from src.actividad_evaluativa.entities.eventos import (
    ActividadEvaluativaCerrada,
    ActividadEvaluativaCreada,
    ComisionesAsignadas,
    PeriodoDisponibilidadModificado,
    TituloActividadModificado,
)
from src.actividad_evaluativa.entities.eventos_base import EventoDeDominio
from src.actividad_evaluativa.entities.vigencia import rechazar_actividad_eliminada


@dataclass
class ActividadEvaluativaPeriodoAbierto:
    """Ventana de disponibilidad administrada por el Docente (`ADR-015`).

    Primer evento de su propio stream en el event store (`US-3.1.1`) — no crece con la
    cantidad de estudiantes ni de respuestas (esas viven en `Evaluacion`, `US-3.1.3`).
    """

    id: UUID
    materia_id: UUID
    fecha_apertura: datetime
    fecha_cierre: datetime
    cantidad_preguntas: int
    cantidad_intentos_permitidos: int
    cerrada_manualmente: bool = field(default=False)
    titulo: str = field(default="")
    comisiones_ids: frozenset[UUID] = field(default_factory=frozenset)
    """Comisiones cuyos estudiantes pueden ver y rendir la actividad (`US-RT-02`). Una actividad
    creada hoy siempre tiene al menos una; sin comisiones no es de ninguna."""
    unidad_tematica: str | None = field(default=None)
    """Unidad temática del banco de preguntas de la que sale el set aleatorio — `None`
    (default) significa "cualquier unidad", combinable con `tema` (AND, mismo criterio que el
    filtro del banco en `Banco.tsx`)."""
    tema: str | None = field(default=None)
    """Tema del banco de preguntas del que sale el set aleatorio, combinado con
    `unidad_tematica` — `None` (default) significa "cualquier tema", mismo criterio de "vacío
    = sin restricción" que `comisiones_ids`."""

    @staticmethod
    def crear(
        materia_id: UUID,
        fecha_apertura: datetime,
        fecha_cierre: datetime,
        cantidad_preguntas: int,
        cantidad_intentos_permitidos: int,
        titulo: str = "",
        comisiones_ids: frozenset[UUID] | None = None,
        unidad_tematica: str | None = None,
        tema: str | None = None,
        *,
        ahora: datetime,
    ) -> tuple[ActividadEvaluativaPeriodoAbierto, ActividadEvaluativaCreada]:
        """Crea la actividad validando INV-AE-02/03 y emite `ActividadEvaluativaCreada`.

        INV-AE-01 (preguntas suficientes en el banco de la materia, filtradas por
        `unidad_tematica`/`tema` si se eligieron) no se valida acá — requiere consultar a BC
        Banco de Preguntas vía puerto, responsabilidad del Use Case
        (`CrearActividadPeriodoAbiertoUseCase`).
        """
        if not comisiones_ids:
            raise ComisionesRequeridas
        if fecha_apertura >= fecha_cierre:
            raise PeriodoInvalido(fecha_apertura, fecha_cierre)
        if cantidad_intentos_permitidos < 1:
            raise CantidadIntentosInvalida(cantidad_intentos_permitidos)

        evento = ActividadEvaluativaCreada(
            actividad_id=uuid4(),
            materia_id=materia_id,
            fecha_apertura=fecha_apertura,
            fecha_cierre=fecha_cierre,
            cantidad_preguntas=cantidad_preguntas,
            cantidad_intentos_permitidos=cantidad_intentos_permitidos,
            titulo=titulo,
            comisiones_ids=comisiones_ids,
            unidad_tematica=unidad_tematica or None,
            tema=tema or None,
            ocurrido_en=ahora,
        )
        return _desde_creacion(evento), evento

    @staticmethod
    def reconstruir(eventos: list[EventoDeDominio]) -> ActividadEvaluativaPeriodoAbierto:
        """Reconstruye la actividad reproduciendo su stream completo (replay, `ADR-002`).

        El primer evento es siempre `ActividadEvaluativaCreada`; los siguientes se aplican con la
        misma función que usa cada operación al emitirlos.

        Levanta `ActividadNoExiste` si la actividad fue eliminada (`US-MF-02`): quien lee muchas
        actividades a la vez las descarta antes con `vigencia.fue_eliminada`.
        """
        primero = eventos[0]
        assert isinstance(primero, ActividadEvaluativaCreada)
        rechazar_actividad_eliminada(eventos, primero.actividad_id)
        actividad = _desde_creacion(primero)
        for evento in eventos[1:]:
            _aplicar_evento(actividad, evento)
        return actividad

    def es_de_comision(self, comision_id: UUID | None) -> bool:
        """Si `comision_id` es una de las comisiones de la actividad; sin comisión, nunca (`US-RT-02`)."""
        return comision_id is not None and comision_id in self.comisiones_ids

    def esta_abierta(self, ahora: datetime) -> bool:
        """Si `ahora` cae en la ventana vigente y la actividad no se cerró a mano."""
        return not self.cerrada_manualmente and self.fecha_apertura <= ahora <= self.fecha_cierre

    def asignar_comisiones(
        self, comisiones_ids: frozenset[UUID], ahora: datetime
    ) -> ComisionesAsignadas:
        """Completa las comisiones de una actividad que no tenía ninguna (`US-RT-02`)."""
        if self.comisiones_ids:
            raise ComisionesYaAsignadas(self.id)
        if not comisiones_ids:
            raise ComisionesRequeridas
        evento = ComisionesAsignadas(
            actividad_id=self.id, comisiones_ids=comisiones_ids, ocurrido_en=ahora
        )
        _aplicar_evento(self, evento)
        return evento

    def modificar_periodo(
        self, nueva_fecha_cierre: datetime, hay_evaluaciones_activas: bool, ahora: datetime
    ) -> PeriodoDisponibilidadModificado:
        """Extiende o acorta `fecha_cierre` (INV-AE-02/04/04b) y devuelve el evento emitido."""
        self.validar_para_modificar_periodo(nueva_fecha_cierre, hay_evaluaciones_activas)
        evento = PeriodoDisponibilidadModificado(
            actividad_id=self.id, nueva_fecha_cierre=nueva_fecha_cierre, ocurrido_en=ahora
        )
        _aplicar_evento(self, evento)
        return evento

    def modificar_titulo(self, nuevo_titulo: str, ahora: datetime) -> TituloActividadModificado:
        """Edita `titulo`, sin invariantes, y devuelve el evento emitido."""
        evento = TituloActividadModificado(
            actividad_id=self.id, nuevo_titulo=nuevo_titulo, ocurrido_en=ahora
        )
        _aplicar_evento(self, evento)
        return evento

    def cerrar(self, ahora: datetime) -> ActividadEvaluativaCerrada:
        """Cierra la actividad de forma terminal (INV-AE-04b) y devuelve el evento emitido."""
        self.validar_para_cerrar()
        evento = ActividadEvaluativaCerrada(actividad_id=self.id, ocurrido_en=ahora)
        _aplicar_evento(self, evento)
        return evento

    def validar_para_modificar_periodo(
        self, nueva_fecha_cierre: datetime, hay_evaluaciones_activas: bool
    ) -> None:
        """Valida INV-AE-02/04/04b antes de emitir `PeriodoDisponibilidadModificado`, sin mutar."""
        if self.cerrada_manualmente:
            raise ActividadYaCerrada(self.id)
        if nueva_fecha_cierre <= self.fecha_apertura:
            raise PeriodoInvalido(self.fecha_apertura, nueva_fecha_cierre)
        acorta = nueva_fecha_cierre < self.fecha_cierre
        if acorta and hay_evaluaciones_activas:
            raise NoSePuedeAcortarConEvaluacionesActivas(self.id)

    def validar_para_cerrar(self) -> None:
        """Valida INV-AE-04b antes de emitir `ActividadEvaluativaCerrada`.

        Sin otra restricción: cerrar con `Evaluacion` activas es justamente el caso de uso
        (Regla 3 del `VerificadorDeVencimientos`, cascada síncrona a cargo del Use Case).
        """
        if self.cerrada_manualmente:
            raise ActividadYaCerrada(self.id)


def _desde_creacion(evento: ActividadEvaluativaCreada) -> ActividadEvaluativaPeriodoAbierto:
    """Estado inicial que fija el primer evento del stream."""
    return ActividadEvaluativaPeriodoAbierto(
        id=evento.actividad_id,
        materia_id=evento.materia_id,
        fecha_apertura=evento.fecha_apertura,
        fecha_cierre=evento.fecha_cierre,
        cantidad_preguntas=evento.cantidad_preguntas,
        cantidad_intentos_permitidos=evento.cantidad_intentos_permitidos,
        titulo=evento.titulo,
        comisiones_ids=evento.comisiones_ids,
        unidad_tematica=evento.unidad_tematica,
        tema=evento.tema,
    )


def _aplicar_evento(actividad: ActividadEvaluativaPeriodoAbierto, evento: EventoDeDominio) -> None:
    """Cambia el estado según el evento: la usan las operaciones al emitir y `reconstruir`."""
    if isinstance(evento, ComisionesAsignadas):
        actividad.comisiones_ids = evento.comisiones_ids
    elif isinstance(evento, PeriodoDisponibilidadModificado):
        actividad.fecha_cierre = evento.nueva_fecha_cierre
    elif isinstance(evento, ActividadEvaluativaCerrada):
        actividad.cerrada_manualmente = True
    elif isinstance(evento, TituloActividadModificado):
        actividad.titulo = evento.nuevo_titulo
