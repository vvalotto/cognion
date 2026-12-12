"""Redacción del correo de un aviso de actividad (`US-RT-06`)."""

from __future__ import annotations

from datetime import datetime

from src.notificaciones.entities.aviso_de_actividad import AvisoDeActividad, TipoDeAviso
from src.shared.entities.hora_argentina import hora_argentina


def redactar(aviso: AvisoDeActividad, ahora: datetime) -> tuple[str, str]:
    """Asunto y cuerpo del correo; las fechas van en hora de Argentina.

    El correo no lleva el id de la actividad (solo el log). Una apertura con fecha futura se
    redacta como «programada», porque todavía no se puede rendir.
    """
    datos = f"Materia: {aviso.materia_nombre}\nTítulo: {aviso.titulo}\n"
    if aviso.tipo is TipoDeAviso.CIERRE:
        return (
            f"Actividad cerrada: {aviso.titulo}",
            "Se cerró la siguiente actividad de evaluación. Ya no está disponible para "
            f"rendir.\n\n{datos}",
        )
    if aviso.tipo is TipoDeAviso.ELIMINACION:
        return (
            f"Actividad eliminada: {aviso.titulo}",
            "Se eliminó la siguiente actividad de evaluación. No hace falta que la rindas."
            f"\n\n{datos}",
        )
    fechas = (
        f"Apertura: {hora_argentina(aviso.fecha_apertura)}\n"
        f"Cierre: {hora_argentina(aviso.fecha_cierre)}\n"
    )
    if aviso.fecha_apertura is not None and aviso.fecha_apertura > ahora:
        return (
            f"Nueva actividad programada: {aviso.titulo}",
            "Se programó una nueva actividad de evaluación. Todavía no se puede rendir: abre "
            f"el {hora_argentina(aviso.fecha_apertura)}.\n\n{datos}{fechas}",
        )
    return (
        f"Nueva actividad disponible: {aviso.titulo}",
        f"Se abrió una nueva actividad de evaluación.\n\n{datos}{fechas}",
    )
