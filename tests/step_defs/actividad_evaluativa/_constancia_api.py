"""Apoyo para los tests de la constancia en PDF contra la API y la base (`US-MF-03`)."""

from __future__ import annotations

import io
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from httpx import Response
from pypdf import PdfReader
from sqlalchemy import text

from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.inc6._helpers import (
    crear_estudiante,
    headers_de,
    headers_docente_de_comision,
    preparar_sesion,
)
from tests.step_defs.actividad_evaluativa._eliminacion_api import limpiar, pedir

__all__ = ["Aula", "limpiar", "pedir"]


@dataclass
class Aula:
    """Materia con preguntas de Verdadero/Falso (la correcta es «Verdadero»), comisión y estudiantes."""

    materia_id: str
    comision_id: str
    docente: dict[str, str]
    estudiantes: list[tuple[str, dict[str, str]]]
    sesion_id: str = ""

    @property
    def estudiante(self) -> dict[str, str]:
        """Headers del primer estudiante."""
        return self.estudiantes[0][1]

    @property
    def otro_estudiante(self) -> dict[str, str]:
        """Headers del segundo estudiante."""
        return self.estudiantes[1][1]


async def preparar_aula(preguntas: int = 3) -> Aula:
    """Arma el aula por la API real, con dos estudiantes."""
    sesion_id, comision_id = await preparar_sesion(cantidad_preguntas=preguntas)
    async with unidad_de_trabajo() as session:
        fila = await session.execute(
            text("SELECT materia_id FROM comision WHERE id = :id"), {"id": comision_id}
        )
        materia_id = str(fila.scalar_one())
    return Aula(
        materia_id=materia_id,
        comision_id=comision_id,
        docente=await headers_docente_de_comision(comision_id),
        estudiantes=[await crear_estudiante(comision_id) for _ in range(2)],
        sesion_id=sesion_id,
    )


async def crear_actividad(aula: Aula, preguntas: int, titulo: str = "Parcial 1") -> str:
    """Crea una actividad de período abierto en curso con `preguntas` preguntas."""
    ahora = datetime.now(UTC)
    creada = await pedir(
        "POST",
        "/actividades",
        aula.docente,
        json={
            "materia_id": aula.materia_id,
            "fecha_apertura": (ahora - timedelta(days=1)).isoformat(),
            "fecha_cierre": (ahora + timedelta(days=1)).isoformat(),
            "cantidad_preguntas": preguntas,
            "cantidad_intentos_permitidos": 1,
            "titulo": titulo,
            "comisiones_ids": [aula.comision_id],
        },
    )
    assert creada.status_code == 201, creada.text
    return creada.json()["id"]


async def iniciar(headers: dict[str, str], actividad_id: str) -> dict:
    """Inicia la evaluación del estudiante y devuelve su representación."""
    respuesta = await pedir("POST", "/evaluaciones", headers, json={"actividad_id": actividad_id})
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


async def responder(headers: dict[str, str], evaluacion: dict, indice: int, valor: bool) -> None:
    """Responde Verdadero/Falso la pregunta `indice` de la evaluación."""
    pregunta_id = evaluacion["preguntas_asignadas"][indice]["pregunta_id"]
    respuesta = await pedir(
        "POST",
        f"/evaluaciones/{evaluacion['id']}/respuestas",
        headers,
        json={"pregunta_id": pregunta_id, "contenido": {"valor": valor}},
    )
    assert respuesta.status_code == 201, respuesta.text


async def finalizar(headers: dict[str, str], evaluacion_id: str) -> None:
    """Finaliza la evaluación como estudiante."""
    respuesta = await pedir("POST", f"/evaluaciones/{evaluacion_id}/finalizar", headers)
    assert respuesta.status_code == 200, respuesta.text


async def evaluacion_finalizada(
    aula: Aula, respuestas: list[bool | None], titulo: str = "Parcial 1"
) -> dict:
    """Una evaluación del primer estudiante, respondida como se indica (`None`: sin responder) y finalizada."""
    actividad_id = await crear_actividad(aula, len(respuestas), titulo)
    evaluacion = await iniciar(aula.estudiante, actividad_id)
    for indice, valor in enumerate(respuestas):
        if valor is not None:
            await responder(aula.estudiante, evaluacion, indice, valor)
    await finalizar(aula.estudiante, evaluacion["id"])
    return {**evaluacion, "actividad_id": actividad_id}


async def pedir_constancia(headers: dict[str, str], evaluacion_id: str | uuid.UUID) -> Response:
    """`GET /evaluaciones/{id}/constancia`."""
    return await pedir("GET", f"/evaluaciones/{evaluacion_id}/constancia", headers)


def docente_ajeno() -> dict[str, str]:
    """Un docente cualquiera (sin comisión)."""
    from src.shared.entities.tipo_perfil import TipoPerfil

    return headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)


def leer_pdf(contenido: bytes) -> tuple[int, str]:
    """`(cantidad de páginas, texto)` de un PDF."""
    lector = PdfReader(io.BytesIO(contenido))
    return len(lector.pages), "\n".join(pagina.extract_text() for pagina in lector.pages)
