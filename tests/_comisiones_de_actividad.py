"""Completa las comisiones de las actividades que los tests anteriores a `US-RT-02` crean sin ellas.

Desde `US-RT-02` una actividad exige al menos una comisión y solo la rinden sus estudiantes. Los tests
viejos (`incN/`) crean la actividad por la API sin `comisiones_ids` con la intención de «que la vea
cualquiera»: este parche, que se activa solo si el cuerpo no menciona `comisiones_ids`, la deja en las
comisiones de la materia y en las que ya tienen estudiantes, y asigna al docente que la crea. Los tests
de `US-RT-02` y los nuevos mandan `comisiones_ids` y no pasan por acá.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from typing import Any

from sqlalchemy import text

_RUTA = "/actividades"


async def _comisiones_para(materia_id: str) -> list[str]:
    from src.shared.frameworks.db import unidad_de_trabajo

    async with unidad_de_trabajo() as session:
        filas = await session.execute(
            text(
                "SELECT id FROM comision WHERE materia_id = CAST(:m AS uuid) "
                "UNION SELECT comision_id FROM inscripcion"
            ),
            {"m": materia_id},
        )
        return [str(fila[0]) for fila in filas]


async def _asignar_docente(comisiones: list[str], headers: dict[str, str] | None) -> None:
    from src.shared.entities.tipo_perfil import TipoPerfil
    from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer
    from tests.integration.conftest import asignar_docente_a_comision_existente

    if not headers or "Authorization" not in headers:
        return
    token = PyJWTIssuer().verificar(headers["Authorization"].removeprefix("Bearer "))
    if token.rol != TipoPerfil.DOCENTE:
        return
    for comision_id in comisiones:
        await asignar_docente_a_comision_existente(comision_id, headers)


def parchear_post(post_original: Callable[..., Any]) -> Callable[..., Any]:
    """Devuelve un `post` que completa `comisiones_ids` al crear una actividad sin ellas."""

    async def post(self: Any, url: Any, *args: Any, **kwargs: Any) -> Any:
        cuerpo = kwargs.get("json")
        if str(url) == _RUTA and isinstance(cuerpo, dict) and "comisiones_ids" not in cuerpo:
            materia = str(cuerpo.get("materia_id", uuid.uuid4()))
            comisiones = await _comisiones_para(materia)
            if comisiones:
                await _asignar_docente(comisiones, kwargs.get("headers"))
                kwargs["json"] = {**cuerpo, "comisiones_ids": comisiones}
        return await post_original(self, url, *args, **kwargs)

    return post
