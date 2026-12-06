"""Presentador de la constancia en PDF (`US-MF-03`, `ADR-031`)."""

from __future__ import annotations

from dataclasses import dataclass

from src.actividad_evaluativa.entities.constancia import ConstanciaGenerada


@dataclass(frozen=True)
class ConstanciaSalida:
    """El PDF y el nombre con el que el navegador lo guarda."""

    contenido: bytes
    nombre_archivo: str


def presentar_constancia(constancia: ConstanciaGenerada) -> ConstanciaSalida:
    """Arma la salida de la constancia a partir de lo que generó el caso de uso."""
    return ConstanciaSalida(
        contenido=constancia.contenido, nombre_archivo=constancia.nombre_archivo
    )
