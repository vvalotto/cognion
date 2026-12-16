"""Fakes en memoria de los puertos del BC Actividad Evaluativa, para tests unitarios."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from src.actividad_evaluativa.entities.errors import (
    ConcurrenciaOptimistaError,
    RespuestaConFormaInvalida,
)
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.entities.inscripciones_del_estudiante import (
    InscripcionEnComision,
    InscripcionesDelEstudiante,
)
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    DatosEstudiante,
    EstudianteConsultaPort,
)
from src.actividad_evaluativa.entities.ports.event_store_port import (
    EventoAlmacenado,
    EventoParaAlmacenar,
    EventStorePort,
)
from src.actividad_evaluativa.entities.ports.materia_consulta_port import (
    MateriaConsultaPort,
    MateriaDTO,
)
from src.actividad_evaluativa.entities.ports.notificacion_port import NotificacionPort
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import (
    ContenidoPregunta,
    Correccion,
    DetalleCorreccionPregunta,
    PreguntaConsultaPort,
)
from src.actividad_evaluativa.entities.puntaje_en_vivo import NivelesDePregunta, NivelPregunta

COMISION_DE_PRUEBA = UUID("00000000-0000-4000-8000-0000000000c1")
"""Comisión a la que pertenecen, por defecto, los estudiantes precargados y las actividades armadas a
mano en los tests (`US-RT-02`: una actividad solo la rinden los de sus comisiones)."""


DOCENTE_DE_PRUEBA = UUID(int=8)
"""Docente asignado a toda comisión y materia (`US-RT-08`: el `docente_id` ya no se omite)."""


class FakeEstudianteConsultaPort(EstudianteConsultaPort):
    """Consulta de estudiantes en memoria — devuelve lo que se le precarga en `estudiantes`."""

    def __init__(self) -> None:
        """Inicializa el almacenamiento en memoria."""
        self.estudiantes: set[UUID] = set()
        self.comisiones_por_estudiante: dict[UUID, UUID] = {}
        self.nombres_por_estudiante: dict[UUID, str] = {}
        self.datos_por_estudiante: dict[UUID, DatosEstudiante] = {}
        self.estudiantes_sin_comision: set[UUID] = set()
        """Estudiantes que no pertenecen a ninguna comisión (`US-RT-02`)."""
        self.estudiantes_con_comision_cerrada: set[UUID] = set()
        """Estudiantes cuya comisión está cerrada (`US-MF-04a`)."""
        self.comision_por_defecto: UUID = COMISION_DE_PRUEBA
        """Comisión de los estudiantes sin nada precargado."""
        self.inscripciones_por_estudiante: dict[UUID, list[InscripcionEnComision]] = {}
        """Inscripciones explícitas, para quien tiene más de una (`US-13.1.2`)."""

    async def existe(self, estudiante_id: UUID) -> bool:
        """Indica si el estudiante fue precargado como válido."""
        return estudiante_id in self.estudiantes

    async def inscripciones(self, estudiante_id: UUID) -> InscripcionesDelEstudiante:
        """Lo precargado en `inscripciones_por_estudiante`, o una sola inscripción activa.

        Sin precarga, el estudiante tiene una inscripción en `comisiones_por_estudiante` (o en
        `COMISION_DE_PRUEBA`), salvo que esté en `estudiantes_sin_comision`.
        """
        if estudiante_id in self.inscripciones_por_estudiante:
            return InscripcionesDelEstudiante(
                tuple(self.inscripciones_por_estudiante[estudiante_id])
            )
        if estudiante_id in self.estudiantes_sin_comision:
            return InscripcionesDelEstudiante()
        comision_id = self.comisiones_por_estudiante.get(estudiante_id, self.comision_por_defecto)
        abierta = estudiante_id not in self.estudiantes_con_comision_cerrada
        return InscripcionesDelEstudiante((InscripcionEnComision(comision_id, True, abierta),))

    async def obtener_nombres(self, ids: list[UUID]) -> dict[UUID, str]:
        """Devuelve los nombres precargados en `nombres_por_estudiante` (`US-6.3.1`).

        Ids sin nombre precargado simplemente no aparecen en el resultado, igual que el
        adapter real.
        """
        return {
            estudiante_id: self.nombres_por_estudiante[estudiante_id]
            for estudiante_id in ids
            if estudiante_id in self.nombres_por_estudiante
        }

    async def obtener_datos(self, estudiante_id: UUID) -> DatosEstudiante | None:
        """Devuelve los datos precargados en `datos_por_estudiante` (`US-MF-03`), si hay."""
        return self.datos_por_estudiante.get(estudiante_id)


class FakeComisionConsultaPort(ComisionConsultaPort):
    """Consulta de comisiones en memoria — pertenencia Docente↔Comisión (`US-ADJ-57`).

    Compartido entre `inc3` (actividades de período abierto) e `inc6` (sesiones en vivo,
    reexportado desde `tests/unit/inc6/_fakes.py`) — mismo puerto, mismos dos niveles de
    autorización.
    """

    def __init__(self) -> None:
        """Inicializa el almacenamiento en memoria."""
        self.materias: dict[UUID, UUID] = {}
        """`comision_id` → `materia_id` (para `obtener_materia_id`, `US-6.1.1`)."""
        self.asignaciones: set[tuple[UUID, UUID]] = set()
        """Pares `(docente_id, comision_id)` asignados — precargar antes de ejercitar el
        chequeo de pertenencia; vacío = ningún Docente asignado a nada."""
        self.horarios: dict[UUID, str] = {}
        """`comision_id` → horario (para `obtener_horario`, `US-MF-03`)."""
        self.cerradas: set[UUID] = set()
        """Comisiones cerradas (para `esta_cerrada`, `US-MF-04a`)."""

    async def obtener_materia_id(self, comision_id: UUID) -> UUID | None:
        """Devuelve el `materia_id` precargado, o `None` si la comisión no fue precargada."""
        return self.materias.get(comision_id)

    async def obtener_horario(self, comision_id: UUID) -> str | None:
        """Devuelve el horario precargado en `horarios`, o `None` (`US-MF-03`)."""
        return self.horarios.get(comision_id)

    async def esta_cerrada(self, comision_id: UUID) -> bool:
        """Indica si la comisión fue precargada en `cerradas` (`US-MF-04a`)."""
        return comision_id in self.cerradas

    async def esta_asignado_a_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        """Indica si `(docente_id, comision_id)` fue precargado en `asignaciones`.

        `DOCENTE_DE_PRUEBA` está asignado a todo: lo usan los tests que no tratan de autorización.
        """
        return docente_id == DOCENTE_DE_PRUEBA or (docente_id, comision_id) in self.asignaciones

    async def esta_asignado_a_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Indica si el docente tiene alguna comisión asignada cuyo `materia_id` coincida."""
        return docente_id == DOCENTE_DE_PRUEBA or any(
            docente == docente_id and self.materias.get(comision) == materia_id
            for docente, comision in self.asignaciones
        )


class FakeMateriaConsultaPort(MateriaConsultaPort):
    """Consulta de materias en memoria — devuelve lo que se le precarga en `materias`."""

    def __init__(self) -> None:
        """Inicializa el almacenamiento en memoria."""
        self.materias: dict[UUID, MateriaDTO] = {}

    async def obtener(self, materia_id: UUID) -> MateriaDTO | None:
        """Busca una materia por id, o `None` si no existe."""
        return self.materias.get(materia_id)


class MateriaSiempreActiva(MateriaConsultaPort):
    """Toda materia existe y está activa: para los tests que no tratan de la baja de materias."""

    async def obtener(self, materia_id: UUID) -> MateriaDTO | None:
        """Devuelve una materia activa con ese id."""
        return MateriaDTO(id=materia_id, nombre="Materia de prueba", activa=True)


class FakePreguntaConsultaPort(PreguntaConsultaPort):
    """Conteo de preguntas activas en memoria — devuelve lo que se le precarga en `conteos`."""

    def __init__(self) -> None:
        """Inicializa el almacenamiento en memoria."""
        self.conteos: dict[UUID, int] = {}
        self.ids_activas: dict[UUID, list[UUID]] = {}
        self.conteos_por_tema: dict[tuple[UUID, str], int] = {}
        self.ids_activas_por_tema: dict[tuple[UUID, str], list[UUID]] = {}
        self.conteos_por_unidad_tema: dict[tuple[UUID, str, str], int] = {}
        self.ids_activas_por_unidad_tema: dict[tuple[UUID, str, str], list[UUID]] = {}
        self.correcciones: dict[UUID, bool] = {}
        self.formas_invalidas: set[UUID] = set()
        self.detalles: dict[UUID, DetalleCorreccionPregunta] = {}
        self.contenidos: dict[UUID, ContenidoPregunta] = {}
        self.niveles: dict[UUID, NivelesDePregunta] = {}

    async def contar_activas_por_materia(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> int:
        """Devuelve el conteo precargado para (materia, unidad, tema) según qué filtros se
        pasen; 0 si no se precargó nada para esa combinación.
        """
        if unidad is not None and tema is not None:
            return self.conteos_por_unidad_tema.get((materia_id, unidad, tema), 0)
        if tema is not None:
            return self.conteos_por_tema.get((materia_id, tema), 0)
        return self.conteos.get(materia_id, 0)

    async def listar_ids_activas_por_materia(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> list[UUID]:
        """Devuelve los ids precargados para (materia, unidad, tema) según qué filtros se
        pasen; lista vacía si no se precargó nada para esa combinación.
        """
        if unidad is not None and tema is not None:
            return list(self.ids_activas_por_unidad_tema.get((materia_id, unidad, tema), []))
        if tema is not None:
            return list(self.ids_activas_por_tema.get((materia_id, tema), []))
        return list(self.ids_activas.get(materia_id, []))

    async def corregir(self, pregunta_id: UUID, contenido: dict) -> Correccion:
        """Corrección precargada (o `False`) y la clave; rechaza las de `formas_invalidas`."""
        if pregunta_id in self.formas_invalidas:
            raise RespuestaConFormaInvalida("forma inválida")
        if "opcion_indice" in contenido:
            clave = str(contenido["opcion_indice"])
        else:
            clave = "verdadero" if contenido.get("valor") else "falso"
        return Correccion(self.correcciones.get(pregunta_id, False), clave)

    async def obtener_detalle_correccion(self, pregunta_id: UUID) -> DetalleCorreccionPregunta:
        """Devuelve el detalle precargado para la pregunta, o uno vacío si no se precargó."""
        return self.detalles.get(
            pregunta_id,
            DetalleCorreccionPregunta(texto="", contenido_correcto={}, opciones=None),
        )

    async def obtener_contenido(self, pregunta_id: UUID) -> ContenidoPregunta:
        """Devuelve el contenido precargado para la pregunta, o uno vacío si no se precargó."""
        return self.contenidos.get(
            pregunta_id, ContenidoPregunta(texto="", opciones=None, tipo="verdadero_falso")
        )

    async def obtener_niveles(self, pregunta_id: UUID) -> NivelesDePregunta:
        """Devuelve los niveles precargados, o `BAJO`/`BAJO` si no se precargó nada."""
        return self.niveles.get(
            pregunta_id, NivelesDePregunta(NivelPregunta.BAJO, NivelPregunta.BAJO)
        )


class FakeNotificacionPort(NotificacionPort):
    """Puerto de disparo de notificaciones en memoria — registra cada llamada recibida.

    Nunca lanza (mismo contrato que `NotificacionPortInProcess` real, `US-5.1.2`) — los tests
    de `CrearActividadPeriodoAbiertoUseCase` no necesitan simular un fallo de envío acá, ese
    comportamiento se prueba en `tests/unit/notificaciones/use_cases/test_avisar_actividad.py`.
    """

    def __init__(self) -> None:
        """Inicializa el registro de llamadas."""
        self.aperturas: list[dict] = []
        self.cierres: list[dict] = []
        self.eliminaciones: list[dict] = []

    async def notificar_apertura(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        fecha_apertura: datetime,
        fecha_cierre: datetime,
        comisiones_ids: list[UUID],
    ) -> None:
        """Registra los argumentos recibidos en `aperturas`."""
        self.aperturas.append(
            {
                "actividad_id": actividad_id,
                "materia_id": materia_id,
                "materia_nombre": materia_nombre,
                "titulo": titulo,
                "fecha_apertura": fecha_apertura,
                "fecha_cierre": fecha_cierre,
                "comisiones_ids": comisiones_ids,
            }
        )

    async def notificar_cierre(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        comisiones_ids: list[UUID],
    ) -> None:
        """Registra los argumentos recibidos en `cierres`."""
        self.cierres.append(
            {
                "actividad_id": actividad_id,
                "materia_id": materia_id,
                "materia_nombre": materia_nombre,
                "titulo": titulo,
                "comisiones_ids": comisiones_ids,
            }
        )

    async def notificar_eliminacion(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        comisiones_ids: list[UUID],
    ) -> None:
        """Registra los argumentos recibidos en `eliminaciones`."""
        self.eliminaciones.append(
            {
                "actividad_id": actividad_id,
                "materia_id": materia_id,
                "materia_nombre": materia_nombre,
                "titulo": titulo,
                "comisiones_ids": comisiones_ids,
            }
        )


class FakeEventStore(EventStorePort):
    """Event store en memoria — mismo contrato de append-only que `SQLAlchemyEventStore`."""

    def __init__(self) -> None:
        """Inicializa los streams en memoria."""
        self._streams: dict[tuple[str, UUID], list[EventoAlmacenado]] = {}

    async def append(
        self,
        aggregate_type: str,
        aggregate_id: UUID,
        expected_sequence_number: int,
        events: list[EventoParaAlmacenar],
    ) -> None:
        """Agrega `events` al stream si `expected_sequence_number` coincide con lo persistido."""
        clave = (aggregate_type, aggregate_id)
        stream = self._streams.setdefault(clave, [])
        if len(stream) != expected_sequence_number:
            raise ConcurrenciaOptimistaError(
                aggregate_type, aggregate_id, expected_sequence_number, len(stream)
            )

        for evento in events:
            stream.append(
                EventoAlmacenado(
                    sequence_number=len(stream) + 1,
                    event_type=evento.event_type,
                    payload=evento.payload,
                    occurred_at=evento.ocurrido_en or datetime.now(UTC),
                    schema_version=evento.schema_version,
                )
            )

    async def load(self, aggregate_type: str, aggregate_id: UUID) -> list[EventoAlmacenado]:
        """Devuelve el stream completo, o lista vacía si no tiene eventos todavía."""
        return list(self._streams.get((aggregate_type, aggregate_id), []))
