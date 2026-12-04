"""El adaptador de Banco traduce lo que dice la interfaz pública de Banco (`US-12.3.3`, `US-12.4.1`)."""

from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.errors import PreguntaNoAsignada, RespuestaConFormaInvalida
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import Correccion
from src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process import (
    PreguntaConsultaPortInProcess,
)
from src.banco_preguntas.publico import (
    ContenidoPublicado,
    CorreccionPublicada,
    DetallePublicado,
    RespuestaNoCorregible,
)

PREGUNTA = uuid4()


class _Banco:
    """La interfaz de Banco para una sola pregunta de opción múltiple."""

    async def corregir(self, pregunta_id, contenido):
        if pregunta_id != PREGUNTA:
            return None
        if "opcion_indice" not in contenido:
            raise RespuestaNoCorregible('La respuesta debe ser {"opcion_indice": entero}.')
        return CorreccionPublicada(contenido["opcion_indice"] == 1, str(contenido["opcion_indice"]))

    async def contenido(self, pregunta_id):
        return ContenidoPublicado("Enunciado", ["A", "B"], "opcion_multiple")

    async def detalle_de_correccion(self, pregunta_id):
        return DetallePublicado("Enunciado", {"opcion_indice": 1}, ["A", "B"])


def _adaptador() -> PreguntaConsultaPortInProcess:
    return PreguntaConsultaPortInProcess(_Banco())


async def test_corrige_y_da_la_clave_del_histograma() -> None:
    correccion = await _adaptador().corregir(PREGUNTA, {"opcion_indice": 1})

    assert correccion == Correccion(es_correcta=True, clave_de_histograma="1")


async def test_traduce_la_forma_invalida_con_el_mensaje_de_banco() -> None:
    with pytest.raises(RespuestaConFormaInvalida, match="opcion_indice"):
        await _adaptador().corregir(PREGUNTA, {"valor": True})


async def test_el_contenido_lleva_el_tipo_y_las_opciones() -> None:
    contenido = await _adaptador().obtener_contenido(PREGUNTA)
    detalle = await _adaptador().obtener_detalle_correccion(PREGUNTA)

    assert (contenido.tipo, contenido.opciones) == ("opcion_multiple", ["A", "B"])
    assert detalle.contenido_correcto == {"opcion_indice": 1}


async def test_una_pregunta_que_no_existe_se_informa_como_no_asignada() -> None:
    with pytest.raises(PreguntaNoAsignada):
        await _adaptador().corregir(uuid4(), {"opcion_indice": 1})
