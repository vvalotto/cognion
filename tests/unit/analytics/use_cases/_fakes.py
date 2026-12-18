"""Fakes en memoria de los puertos de Analytics para el resultado final (`US-MF-04b`)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.ports.actividades_de_comision_consulta_port import (
    ActividadDeComision,
    ActividadesDeComisionConsultaPort,
)
from src.analytics.entities.ports.comision_consulta_port import (
    CierreDeComision,
    ComisionConsultaPort,
    ComisionResumen,
    EstudianteResumen,
)
from src.analytics.entities.ports.evaluacion_desempeno_consulta_port import (
    ActividadResumen,
    EvaluacionDesempenoConsultaPort,
    EvaluacionDesempenoResumen,
    RespuestaVigente,
)
from src.analytics.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.analytics.entities.ports.parametros_de_calculo_repository_port import (
    ParametrosDeCalculoRepositoryPort,
    ParametrosGuardados,
)
from src.analytics.entities.ports.reporte_de_cierre_pdf_port import ReporteDeCierrePdfPort
from src.analytics.entities.ports.resultado_de_cierre_repository_port import (
    ResultadoDeCierreRepositoryPort,
)
from src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port import (
    SesionDeComision,
    SesionEnVivoDesempenoConsultaPort,
    SesionEnVivoDesempenoResumen,
)
from src.analytics.entities.resultado_de_cierre import ResultadoDeCierre
from src.shared.entities.ports.reloj import Reloj

CERRADA_EN = datetime(2026, 12, 3, 21, 42, tzinfo=UTC)
AHORA = datetime(2026, 12, 7, 13, 15, tzinfo=UTC)


class RelojFijo(Reloj):
    """Reloj que siempre devuelve el mismo instante."""

    def ahora(self) -> datetime:
        return AHORA


class FakeComisiones(ComisionConsultaPort):
    """Una comisión con su roster; `asignados` son los docentes autorizados."""

    def __init__(
        self,
        comision_id: UUID,
        materia_id: UUID,
        estudiantes: list[EstudianteResumen],
        asignados: set[UUID],
        cerrada_en: datetime | None = CERRADA_EN,
        existe: bool = True,
    ) -> None:
        self.comision_id = comision_id
        self.materia_id = materia_id
        self.estudiantes = estudiantes
        self.asignados = asignados
        self.cerrada_en = cerrada_en
        self.existe = existe

    async def listar_comisiones_por_materia(self, materia_id: UUID) -> list[ComisionResumen]:
        return [ComisionResumen(self.comision_id, "Lunes 18:00")]

    async def listar_estudiantes(self, comision_id: UUID) -> list[EstudianteResumen]:
        return list(self.estudiantes)

    async def comisiones_del_docente(self, docente_id, materia_id):
        if not await self.esta_asignado_a_materia(docente_id, materia_id):
            return frozenset()
        comisiones = await self.listar_comisiones_por_materia(materia_id)
        return frozenset(c.id for c in comisiones) or frozenset({materia_id})

    async def estudiante_estuvo_en(self, estudiante_id, comision_id):
        return True

    async def esta_asignado_a_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        return docente_id in self.asignados

    async def esta_asignado_a_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        return docente_id in self.asignados

    async def obtener_cierre(self, comision_id: UUID) -> CierreDeComision | None:
        if not self.existe:
            return None
        return CierreDeComision(
            self.comision_id,
            self.materia_id,
            "Lunes 18:00",
            self.cerrada_en,
            "Víctor Valotto" if self.cerrada_en else None,
        )


class FakeEvaluaciones(EvaluacionDesempenoConsultaPort, ActividadesDeComisionConsultaPort):
    """Actividades de la comisión y evaluaciones finalizadas ya armadas."""

    def __init__(
        self,
        actividades: list[ActividadDeComision],
        finalizadas: list[EvaluacionDesempenoResumen],
    ) -> None:
        self.actividades = actividades
        self.ahora_pedida: datetime | None = None
        self.finalizadas = finalizadas
        self.pedidos = 0

    def acotado_a(self, comisiones):
        return self

    async def obtener_nombres_de_actividades(self, actividad_ids):
        return {}

    async def listar_evaluaciones_finalizadas(
        self, estudiante_ids: list[UUID], materia_id: UUID | None, comisiones=None
    ) -> list[EvaluacionDesempenoResumen]:
        self.pedidos += 1
        return [f for f in self.finalizadas if f.estudiante_id in estudiante_ids]

    async def listar_respuestas_vigentes_de_materia(
        self, materia_id: UUID, estudiante_ids: list[UUID] | None, comisiones=None
    ) -> list[RespuestaVigente]:
        return []

    async def listar_actividades_abiertas(self, materia_id: UUID, comision_id: UUID) -> list[UUID]:
        return []

    async def listar_actividades_de_comision(
        self, materia_id: UUID, comision_id: UUID, ahora: datetime
    ) -> list[ActividadDeComision]:
        self.ahora_pedida = ahora
        return list(self.actividades)

    async def obtener_titulos_actividades(self, actividad_ids: list[UUID]) -> dict[UUID, str]:
        return {}

    async def obtener_actividad_resumen(self, actividad_id: UUID) -> ActividadResumen | None:
        return None

    async def listar_estados_de_actividad(
        self, actividad_id: UUID, estudiante_ids: list[UUID]
    ) -> dict[UUID, str]:
        return {}


class FakeSesiones(SesionEnVivoDesempenoConsultaPort):
    """Sesiones en vivo de la comisión con el puntaje de cada participante."""

    def __init__(self, sesiones: list[SesionDeComision]) -> None:
        self.sesiones = sesiones

    async def listar_sesiones_finalizadas(
        self, estudiante_id: UUID, materia_id: UUID | None
    ) -> list[SesionEnVivoDesempenoResumen]:
        return []

    async def listar_puntajes_de_comision(self, comision_id: UUID) -> list[SesionDeComision]:
        return list(self.sesiones)


class FakeMaterias(MateriaConsultaPort):
    """Una materia con nombre fijo."""

    async def nombre_de(self, materia_id: UUID) -> str | None:
        return "Ingeniería de Software"


class FakeFotos(ResultadoDeCierreRepositoryPort):
    """Repositorio en memoria; `guardar` respeta la unicidad por cierre."""

    def __init__(self) -> None:
        self.fotos: dict[tuple[UUID, datetime], ResultadoDeCierre] = {}
        self.guardadas = 0

    async def obtener(self, comision_id: UUID, cerrada_en: datetime) -> ResultadoDeCierre | None:
        return self.fotos.get((comision_id, cerrada_en))

    async def guardar(self, resultado: ResultadoDeCierre) -> ResultadoDeCierre:
        self.guardadas += 1
        return self.fotos.setdefault((resultado.comision_id, resultado.cerrada_en), resultado)


class FakeParametros(ParametrosDeCalculoRepositoryPort):
    """Parámetros por comisión en memoria."""

    def __init__(self) -> None:
        self.guardados: dict[UUID, ParametrosGuardados] = {}

    async def obtener(self, comision_id: UUID) -> ParametrosDeCalculo | None:
        guardado = self.guardados.get(comision_id)
        return guardado.parametros if guardado else None

    async def guardar(self, guardados: ParametrosGuardados) -> None:
        self.guardados[guardados.comision_id] = guardados


class FakePdf(ReporteDeCierrePdfPort):
    """Guarda lo que le pidieron dibujar y devuelve bytes fijos."""

    def __init__(self) -> None:
        self.recibido: tuple[ResultadoDeCierre, str] | None = None

    async def generar(self, resultado: ResultadoDeCierre, generado_en_local: str) -> bytes:
        self.recibido = (resultado, generado_en_local)
        return b"%PDF-falso"


def finalizada(
    estudiante_id: UUID, actividad_id: UUID, correctas: int, incorrectas: int, asignadas: int = 0
) -> EvaluacionDesempenoResumen:
    """Resumen de una evaluación finalizada."""
    return EvaluacionDesempenoResumen(
        evaluacion_id=uuid4(),
        estudiante_id=estudiante_id,
        actividad_id=actividad_id,
        materia_id=uuid4(),
        finalizada_en=AHORA,
        cantidad_correctas=correctas,
        cantidad_incorrectas=incorrectas,
        cantidad_asignadas=asignadas,
    )
