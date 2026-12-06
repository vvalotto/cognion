"""Resuelve los nombres de quien cerró y reabrió una comisión (`US-MF-04a`)."""

from __future__ import annotations

from src.identidad.entities.comision import Comision
from src.identidad.entities.comision_con_nombres import ComisionConNombres
from src.identidad.entities.ports.nombre_usuario_query_port import NombreUsuarioQueryPort


async def con_nombres(
    comision: Comision, nombre_query: NombreUsuarioQueryPort
) -> ComisionConNombres:
    """Devuelve la comisión con los nombres de sus responsables, en una sola consulta."""
    ids = [i for i in (comision.cerrada_por, comision.reabierta_por) if i is not None]
    nombres = await nombre_query.obtener_nombres(ids)
    return ComisionConNombres(
        comision=comision,
        cerrada_por_nombre=nombres.get(comision.cerrada_por) if comision.cerrada_por else None,
        reabierta_por_nombre=(
            nombres.get(comision.reabierta_por) if comision.reabierta_por else None
        ),
    )
