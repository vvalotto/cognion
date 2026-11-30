"""El adaptador de Banco delega en la regla de la pregunta y traduce sus errores (`US-12.3.3`)."""

from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.errors import PreguntaNoAsignada, RespuestaConFormaInvalida
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import Correccion
from src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process import (
    PreguntaConsultaPortInProcess,
)
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.pregunta_plantilla import PreguntaPlantillaOpcionMultiple

METADATOS = MetadatosPregunta("Enunciado", "Unidad", "Tema", Dificultad.MEDIO, Importancia.ALTO)
PREGUNTA = PreguntaPlantillaOpcionMultiple.crear(
    uuid4(), METADATOS, [Opcion("A", False), Opcion("B", True)]
)


class _Repositorio:
    async def obtener_por_id(self, pregunta_id):
        return PREGUNTA if pregunta_id == PREGUNTA.id else None


def _adaptador() -> PreguntaConsultaPortInProcess:
    adaptador = PreguntaConsultaPortInProcess(None)
    adaptador._pregunta_repositorio = _Repositorio()
    return adaptador


async def test_corrige_y_da_la_clave_del_histograma() -> None:
    correccion = await _adaptador().corregir(PREGUNTA.id, {"opcion_indice": 1})

    assert correccion == Correccion(es_correcta=True, clave_de_histograma="1")


async def test_traduce_la_forma_invalida_con_el_mensaje_de_banco() -> None:
    with pytest.raises(RespuestaConFormaInvalida, match="opcion_indice"):
        await _adaptador().corregir(PREGUNTA.id, {"valor": True})


async def test_el_contenido_lleva_el_tipo_y_las_opciones() -> None:
    contenido = await _adaptador().obtener_contenido(PREGUNTA.id)
    detalle = await _adaptador().obtener_detalle_correccion(PREGUNTA.id)

    assert (contenido.tipo, contenido.opciones) == ("opcion_multiple", ["A", "B"])
    assert detalle.contenido_correcto == {"opcion_indice": 1}


async def test_una_pregunta_que_no_existe_se_informa_como_no_asignada() -> None:
    with pytest.raises(PreguntaNoAsignada):
        await _adaptador().corregir(uuid4(), {"opcion_indice": 1})
