"""Caso de uso: alta de una `ActividadEvaluativaEnVivo` (US-6.1.2, RF-08)."""

from __future__ import annotations

import random
from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
)
from src.actividad_evaluativa.entities.errors import (
    ComisionNoExiste,
    PreguntasInsuficientes,
)
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import PreguntaConsultaPort
from src.actividad_evaluativa.use_cases._autorizacion_docente import (
    exigir_docente_de_comision,
)
from src.actividad_evaluativa.use_cases._comision_abierta import exigir_comision_abierta
from src.actividad_evaluativa.use_cases._materia_activa import exigir_materia_activa
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from src.shared.entities.ports.reloj import Reloj


class CrearSesionEnVivoUseCase:
    """Orquesta la creación de la sesión y su persistencia en el event store del BC."""

    def __init__(
        self,
        comision_consulta: ComisionConsultaPort,
        pregunta_consulta: PreguntaConsultaPort,
        materia_consulta: MateriaConsultaPort,
        sesiones: SesionesEnVivo,
        reloj: Reloj,
    ) -> None:
        """Recibe las consultas a Identidad y a Banco de Preguntas y el acceso a las sesiones."""
        self._comision_consulta = comision_consulta
        self._materia_consulta = materia_consulta
        self._pregunta_consulta = pregunta_consulta
        self._sesiones = sesiones
        self._reloj = reloj

    async def execute(
        self,
        comision_id: UUID,
        cantidad_preguntas: int,
        tiempo_limite_por_pregunta_segundos: int,
        unidad_tematica: str | None = None,
        tema: str | None = None,
        *,
        docente_id: UUID,
    ) -> ActividadEvaluativaEnVivo:
        """Crea la sesión validando INV-AEV-01/02 y la persiste como primer evento del stream.

        Levanta `ComisionNoExiste` si `comision_id` no corresponde a ninguna Comisión,
        `ComisionNoAutorizada` (403) si `docente_id` no está asignado a esa Comisión,
        `ComisionCerrada` (422) si está cerrada (`US-MF-04a`), `PreguntasInsuficientes` si
        `cantidad_preguntas` excede las preguntas activas del banco de la materia de esa
        Comisión (filtradas por `unidad_tematica`/`tema` si se eligieron, combinados con AND).
        `TiempoLimiteInvalido` se valida en el aggregate (INV-AEV-02).

        El set de preguntas se sampleá y fija acá, al crear (no al iniciar la sesión) — todos
        los estudiantes que se unan reciben el mismo set (RF-08).
        """
        materia_id = await self._comision_consulta.obtener_materia_id(comision_id)
        if materia_id is None:
            raise ComisionNoExiste(comision_id)
        await exigir_docente_de_comision(self._comision_consulta, docente_id, comision_id)
        await exigir_comision_abierta(self._comision_consulta, comision_id)
        await exigir_materia_activa(self._materia_consulta, materia_id)

        ids_disponibles = await self._pregunta_consulta.listar_ids_activas_por_materia(
            materia_id, unidad_tematica, tema
        )
        if cantidad_preguntas > len(ids_disponibles):
            raise PreguntasInsuficientes(cantidad_preguntas, len(ids_disponibles))

        muestra = random.sample(ids_disponibles, k=cantidad_preguntas)
        sesion, evento = ActividadEvaluativaEnVivo.crear(
            comision_id=comision_id,
            materia_id=materia_id,
            preguntas=Evaluacion.armar_preguntas_asignadas(muestra),
            tiempo_limite_por_pregunta_segundos=tiempo_limite_por_pregunta_segundos,
            unidad_tematica=unidad_tematica,
            tema=tema,
            ahora=self._reloj.ahora(),
        )

        await self._sesiones.guardar(sesion.id, 0, evento)

        return sesion
