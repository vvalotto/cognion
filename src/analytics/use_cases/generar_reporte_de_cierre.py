"""Caso de uso: reporte PDF del resultado final de una comisión cerrada (`US-MF-04b`, `ADR-037`)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.analytics.entities.ports.reporte_de_cierre_pdf_port import ReporteDeCierrePdfPort
from src.analytics.use_cases.obtener_resultado_de_cierre import ObtenerResultadoDeCierreUseCase
from src.shared.entities.hora_argentina import hora_argentina
from src.shared.entities.ports.reloj import Reloj


@dataclass(frozen=True)
class ReporteDeCierre:
    """El PDF ya dibujado y el nombre con el que se descarga."""

    contenido: bytes
    nombre_archivo: str


class GenerarReporteDeCierreUseCase:
    """Dibuja la foto del cierre en un PDF; no calcula ni guarda nada propio."""

    def __init__(
        self,
        obtener_resultado: ObtenerResultadoDeCierreUseCase,
        pdf: ReporteDeCierrePdfPort,
        reloj: Reloj,
    ) -> None:
        """Recibe el caso de uso que entrega la foto, el puerto del PDF y el reloj."""
        self._obtener_resultado = obtener_resultado
        self._pdf = pdf
        self._reloj = reloj

    async def execute(self, comision_id: UUID, docente_id: UUID) -> ReporteDeCierre:
        """PDF de la foto vigente del cierre; las mismas reglas de acceso que el resultado."""
        resultado = await self._obtener_resultado.execute(comision_id, docente_id)
        contenido = await self._pdf.generar(resultado, hora_argentina(self._reloj.ahora()))
        return ReporteDeCierre(contenido, _nombre_de_archivo(resultado.encabezado.horario))


def _nombre_de_archivo(horario: str) -> str:
    """`reporte-comision-{horario}.pdf`, con el horario reducido a letras, números y guiones."""
    limpio = "".join(c if c.isalnum() else "-" for c in horario.lower())
    return f"reporte-comision-{'-'.join(p for p in limpio.split('-') if p)}.pdf"
