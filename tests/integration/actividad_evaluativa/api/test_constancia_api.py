"""`GET /evaluaciones/{id}/constancia` contra la API y la base (`US-MF-03`)."""

import uuid

import pytest

from tests.step_defs.actividad_evaluativa._constancia_api import (
    crear_actividad,
    docente_ajeno,
    evaluacion_finalizada,
    iniciar,
    leer_pdf,
    limpiar,
    pedir,
    pedir_constancia,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-MF-03")


@pytest.fixture(autouse=True)
async def base_limpia():
    await limpiar()
    yield
    await limpiar()


async def test_el_estudiante_descarga_su_constancia():
    aula = await preparar_aula()
    evaluacion = await evaluacion_finalizada(
        aula, [True, True, False], "Autoevaluación: Unidad 1 (Ñandú)"
    )

    respuesta = await pedir_constancia(aula.estudiante, evaluacion["id"])

    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"] == "application/pdf"
    assert (
        'filename="evaluacion-autoevaluacion-unidad-1-nandu.pdf"'
        in respuesta.headers["content-disposition"]
    )
    paginas, texto = leer_pdf(respuesta.content)
    assert paginas == 1
    for esperado in (
        "Estudiante",
        "lu 10-12",
        "Autoevaluación: Unidad 1 (Ñandú)",
        "2 de 3 correctas",
        evaluacion["id"],
    ):
        assert esperado in texto


async def test_la_respuesta_correcta_solo_se_imprime_si_fallo():
    aula = await preparar_aula()
    evaluacion = await evaluacion_finalizada(aula, [True, False, None])

    _, texto = leer_pdf((await pedir_constancia(aula.estudiante, evaluacion["id"])).content)

    assert texto.count("Respuesta correcta") == 2
    assert "Sin responder" in texto


async def test_una_evaluacion_cerrada_por_el_sistema_tambien_se_exporta():
    aula = await preparar_aula()
    actividad_id = await crear_actividad(aula, 3)
    evaluacion = await iniciar(aula.estudiante, actividad_id)
    cerrada = await pedir("POST", f"/actividades/{actividad_id}/cerrar", aula.docente)
    assert cerrada.status_code == 200, cerrada.text

    respuesta = await pedir_constancia(aula.estudiante, evaluacion["id"])

    assert respuesta.status_code == 200
    assert respuesta.content.startswith(b"%PDF")


async def test_una_evaluacion_sin_finalizar_se_rechaza():
    aula = await preparar_aula()
    evaluacion = await iniciar(aula.estudiante, await crear_actividad(aula, 3))

    assert (await pedir_constancia(aula.estudiante, evaluacion["id"])).status_code == 422
    await pedir("POST", f"/evaluaciones/{evaluacion['id']}/suspender", aula.estudiante)
    assert (await pedir_constancia(aula.estudiante, evaluacion["id"])).status_code == 422


async def test_la_evaluacion_de_otro_estudiante_no_existe():
    aula = await preparar_aula()
    evaluacion = await evaluacion_finalizada(aula, [True, True, True])

    assert (await pedir_constancia(aula.otro_estudiante, evaluacion["id"])).status_code == 404


async def test_una_evaluacion_inexistente_no_existe():
    aula = await preparar_aula()

    assert (await pedir_constancia(aula.estudiante, uuid.uuid4())).status_code == 404


async def test_el_docente_no_exporta():
    aula = await preparar_aula()
    evaluacion = await evaluacion_finalizada(aula, [True, True, True])

    assert (await pedir_constancia(aula.docente, evaluacion["id"])).status_code == 403
    assert (await pedir_constancia(docente_ajeno(), evaluacion["id"])).status_code == 403


async def test_sin_autenticacion_se_rechaza():
    assert (await pedir_constancia({}, uuid.uuid4())).status_code == 401


async def test_una_evaluacion_larga_ocupa_mas_de_una_hoja():
    aula = await preparar_aula(preguntas=50)
    evaluacion = await evaluacion_finalizada(aula, [True, False] * 25)

    respuesta = await pedir_constancia(aula.estudiante, evaluacion["id"])

    assert respuesta.status_code == 200
    paginas, texto = leer_pdf(respuesta.content)
    assert paginas > 1
    assert "25 de 50 correctas" in texto
