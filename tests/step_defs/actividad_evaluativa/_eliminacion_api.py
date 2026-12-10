"""Apoyo para los tests de la eliminación contra la API y la base (`US-MF-02`)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from httpx import ASGITransport, AsyncClient, Response
from sqlalchemy import text

from src.app import app
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.inc6._helpers import (
    crear_estudiante,
    headers_de,
    headers_docente_de_comision,
    preparar_sesion,
)

_TABLAS = (
    "events",
    "ranking_por_sesion",
    "distribucion_por_pregunta",
    "pregunta_plantilla",
    "banco",
    "comision_docentes",
    "estudiante",
    "comision",
    "materia",
    "administrador",
    "docente",
    "usuario",
)

# Desde y hasta, en días respecto de ahora, de cada estado de una actividad.
_PERIODOS = {"programada": (1, 2), "en curso": (-1, 1), "cerrada": (-1, 1), "vencida": (-2, -1)}


@dataclass
class Aula:
    """Materia con preguntas, comisión con docente y estudiantes, y una sesión en espera."""

    materia_id: str
    comision_id: str
    sesion_id: str
    docente: dict[str, str]
    estudiantes: list[tuple[str, dict[str, str]]]

    @property
    def estudiante(self) -> dict[str, str]:
        """Headers del primer estudiante de la comisión."""
        return self.estudiantes[0][1]


async def limpiar() -> None:
    """Vacía las tablas que usan estos tests."""
    async with unidad_de_trabajo() as session:
        for tabla in _TABLAS:
            await session.execute(text(f"DELETE FROM {tabla}"))


async def preparar_aula() -> Aula:
    """Arma el aula por la API real, con dos estudiantes."""
    sesion_id, comision_id = await preparar_sesion(cantidad_preguntas=3)
    async with unidad_de_trabajo() as session:
        fila = await session.execute(
            text("SELECT materia_id FROM comision WHERE id = :id"), {"id": comision_id}
        )
        materia_id = str(fila.scalar_one())
    return Aula(
        materia_id=materia_id,
        comision_id=comision_id,
        sesion_id=sesion_id,
        docente=await headers_docente_de_comision(comision_id),
        estudiantes=[await crear_estudiante(comision_id) for _ in range(2)],
    )


def docente_ajeno() -> dict[str, str]:
    """Un docente sin ninguna comisión."""
    return headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)


async def pedir(metodo: str, ruta: str, headers: dict[str, str], **kwargs: Any) -> Response:
    """Un pedido a la aplicación."""
    transporte = ASGITransport(app=app)
    async with AsyncClient(transport=transporte, base_url="http://test") as client:
        return await client.request(metodo, ruta, headers=headers, **kwargs)


async def crear_actividad(
    aula: Aula,
    estado: str = "en curso",
    titulo: str = "Parcial 1",
    comisiones: list[str] | None = None,
) -> str:
    """Crea una actividad de período abierto en el estado pedido y devuelve su id."""
    desde, hasta = _PERIODOS[estado]
    ahora = datetime.now(UTC)
    creada = await pedir(
        "POST",
        "/actividades",
        aula.docente,
        json={
            "materia_id": aula.materia_id,
            "fecha_apertura": (ahora + timedelta(days=desde)).isoformat(),
            "fecha_cierre": (ahora + timedelta(days=hasta)).isoformat(),
            "cantidad_preguntas": 1,
            "cantidad_intentos_permitidos": 1,
            "titulo": titulo,
            "comisiones_ids": comisiones or [aula.comision_id],
        },
    )
    assert creada.status_code == 201, creada.text
    actividad_id = creada.json()["id"]
    if estado == "cerrada":
        cerrada = await pedir("POST", f"/actividades/{actividad_id}/cerrar", aula.docente)
        assert cerrada.status_code == 200, cerrada.text
    return actividad_id


async def eliminar_actividad(
    actividad_id: str, headers: dict[str, str], avisar: bool = False
) -> Response:
    """`POST /actividades/{id}/eliminar`."""
    return await pedir(
        "POST",
        f"/actividades/{actividad_id}/eliminar",
        headers,
        json={"avisar_estudiantes": avisar},
    )


async def eliminar_sesion(sesion_id: str, headers: dict[str, str]) -> Response:
    """`POST /sesiones-en-vivo/{id}/eliminar`."""
    return await pedir("POST", f"/sesiones-en-vivo/{sesion_id}/eliminar", headers)


async def ids_para_el_docente(aula: Aula) -> list[str]:
    """Las actividades que lista el docente."""
    respuesta = await pedir(
        "GET", "/actividades", aula.docente, params={"materia_id": aula.materia_id}
    )
    assert respuesta.status_code == 200, respuesta.text
    return [item["id"] for item in respuesta.json()]


async def ids_para_el_estudiante(aula: Aula) -> list[str]:
    """Las actividades que ve el estudiante."""
    respuesta = await pedir(
        "GET",
        "/actividades/mis-actividades",
        aula.estudiante,
        params={"materia_id": aula.materia_id},
    )
    assert respuesta.status_code == 200, respuesta.text
    return [item.get("actividad_id", item.get("id")) for item in respuesta.json()]


async def sesiones_de_la_comision(aula: Aula) -> dict[str, str]:
    """`{sesion_id: estado}` de las sesiones que lista la comisión."""
    respuesta = await pedir(
        "GET", "/sesiones-en-vivo", aula.docente, params={"comision_id": aula.comision_id}
    )
    assert respuesta.status_code == 200, respuesta.text
    return {item["id"]: item["estado"] for item in respuesta.json()}
