"""Lectura de lo que el resultado final necesita de una comisión cerrada (`US-MF-04b`, `ADR-038`).

Reúne, con consultas por varios estudiantes a la vez (`ADR-032`), el roster, las actividades de
período abierto, las evaluaciones finalizadas y los puntos de las sesiones en vivo. No calcula nada:
devuelve los datos para el motor puro.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.analytics.entities.calculo.resultado import DatosDeCierre
from src.analytics.entities.errors import ComisionSinEstudiantes
from src.analytics.entities.ports.comision_consulta_port import (
    CierreDeComision,
    ComisionConsultaPort,
)
from src.analytics.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port import (
    SesionEnVivoDesempenoConsultaPort,
)
from src.analytics.entities.resultado_de_cierre import ActividadConsiderada, SesionConsiderada
from src.analytics.use_cases._periodo_abierto_de_cierre import LectorDePeriodoAbierto


@dataclass(frozen=True)
class LecturaDeCierre:
    """Datos para el motor, más lo que el reporte cita de la comisión."""

    datos: DatosDeCierre
    materia_nombre: str
    actividades: tuple[ActividadConsiderada, ...]
    sesiones: tuple[SesionConsiderada, ...]


class LectorDeDatosDeCierre:
    """Lee de los puertos de consulta lo que el cálculo de una comisión necesita."""

    def __init__(
        self,
        comision_consulta: ComisionConsultaPort,
        periodo_abierto: LectorDePeriodoAbierto,
        sesion_consulta: SesionEnVivoDesempenoConsultaPort,
        materia_consulta: MateriaConsultaPort,
    ) -> None:
        """Recibe el roster, el lector de período abierto, las sesiones y las materias."""
        self._comision = comision_consulta
        self._periodo_abierto = periodo_abierto
        self._sesiones = sesion_consulta
        self._materias = materia_consulta

    async def leer(self, cierre: CierreDeComision) -> LecturaDeCierre:
        """Reúne el roster, las actividades, las evaluaciones y las sesiones de la comisión.

        Sin estudiantes no hay nada que calcular: `ComisionSinEstudiantes`.
        """
        comision_id = cierre.comision_id
        estudiantes = await self._comision.listar_estudiantes(comision_id)
        if not estudiantes:
            raise ComisionSinEstudiantes(comision_id)
        periodo = await self._periodo_abierto.leer(cierre, [e.id for e in estudiantes])
        sesiones = await self._sesiones.listar_puntajes_de_comision(comision_id)
        materia_nombre = await self._materias.nombre_de(cierre.materia_id)
        return LecturaDeCierre(
            datos=DatosDeCierre(
                estudiantes=[(e.id, e.nombre) for e in estudiantes],
                actividades=[actividad.id for actividad in periodo.actividades],
                realizadas=periodo.realizadas,
                puntos_por_sesion=[sesion.puntos for sesion in sesiones],
            ),
            materia_nombre=materia_nombre or "—",
            actividades=periodo.actividades,
            sesiones=tuple(SesionConsiderada(s.sesion_id, s.finalizada_en) for s in sesiones),
        )
