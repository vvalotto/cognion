"""`US-RT-07`: editar un verdadero/falso exige decir cuál es su respuesta correcta (`BAN-DI-02`)."""

from __future__ import annotations

import pytest

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import RespuestaCorrectaFaltante
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.shared.entities.errors import ReglaViolada
from tests.unit.inc2._fakes import DOCENTE_DE_PRUEBA, FakeBancoRepository, FakePreguntaRepository
from tests.unit.inc2.test_editar_pregunta_use_case import _caso, _con_banco, _pregunta_vf

pytestmark = pytest.mark.historia("US-RT-07")


def _metadatos(texto: str = "El sol es una estrella grande.") -> MetadatosPregunta:
    return MetadatosPregunta(
        texto=texto,
        unidad_tematica="Unidad 1",
        tema="Astronomía",
        dificultad=Dificultad.MEDIO,
        importancia=Importancia.ALTO,
    )


async def _preparar():
    repo, bancos = FakePreguntaRepository(), FakeBancoRepository()
    pregunta = _pregunta_vf()
    await _con_banco(pregunta, bancos)
    await repo.guardar(pregunta)
    return repo, _caso(repo, bancos), pregunta


async def test_reproduccion_ban_di_02_editar_el_texto_sin_respuesta_no_la_pasa_a_falso():
    repo, caso, pregunta = await _preparar()

    with pytest.raises(RespuestaCorrectaFaltante):
        await caso.execute(
            pregunta_id=pregunta.id, metadatos=_metadatos(), docente_id=DOCENTE_DE_PRUEBA
        )

    assert len(repo.preguntas) == 1  # no se creó ninguna versión
    assert repo.preguntas[pregunta.id].activa is True
    assert repo.preguntas[pregunta.id].respuesta_correcta is True


async def test_la_falta_de_respuesta_es_una_regla_violada_con_mensaje_claro():
    _, caso, pregunta = await _preparar()

    with pytest.raises(ReglaViolada, match="respuesta correcta"):
        await caso.execute(
            pregunta_id=pregunta.id,
            metadatos=_metadatos(),
            respuesta_correcta=None,
            docente_id=DOCENTE_DE_PRUEBA,
        )


async def test_mandar_la_respuesta_crea_la_version_con_ella():
    repo, caso, pregunta = await _preparar()

    editada, _ = await caso.execute(
        pregunta_id=pregunta.id,
        metadatos=_metadatos(),
        respuesta_correcta=True,
        docente_id=DOCENTE_DE_PRUEBA,
    )

    assert editada.respuesta_correcta is True
    assert editada.id != pregunta.id
    assert repo.preguntas[pregunta.id].activa is False


async def test_falso_explicito_es_una_respuesta_valida():
    _, caso, pregunta = await _preparar()

    editada, _ = await caso.execute(
        pregunta_id=pregunta.id,
        metadatos=_metadatos(),
        respuesta_correcta=False,
        docente_id=DOCENTE_DE_PRUEBA,
    )

    assert editada.respuesta_correcta is False
