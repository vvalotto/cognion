"""Despachador de envíos fuera del request (`US-RT-09`, `NOT-DI-03`)."""

import asyncio
import logging

from src.shared.frameworks.despachador_de_envios import DespachadorDeEnvios


async def test_despachar_no_espera_al_envio():
    despachador = DespachadorDeEnvios("segundo_plano", 5)
    salio = asyncio.Event()

    async def envio_lento() -> None:
        await asyncio.sleep(0.2)
        salio.set()

    await despachador.despachar(envio_lento, "un correo")

    assert not salio.is_set()
    await despachador.esperar_pendientes(2)
    assert salio.is_set()


async def test_no_hay_mas_envios_simultaneos_que_la_concurrencia():
    despachador = DespachadorDeEnvios("segundo_plano", 3)
    en_curso = maximo = 0

    async def envio() -> None:
        nonlocal en_curso, maximo
        en_curso += 1
        maximo = max(maximo, en_curso)
        await asyncio.sleep(0.02)
        en_curso -= 1

    for _ in range(12):
        await despachador.despachar(envio, "un correo")
    await despachador.esperar_pendientes(5)

    assert maximo == 3


async def test_un_envio_que_falla_se_registra_y_no_corta_a_los_demas(caplog):
    despachador = DespachadorDeEnvios("segundo_plano", 5)
    enviados: list[int] = []

    async def falla() -> None:
        raise RuntimeError("SMTP caído")

    async def sale() -> None:
        enviados.append(1)

    with caplog.at_level(logging.WARNING):
        await despachador.despachar(falla, "el correo uno")
        await despachador.despachar(sale, "el correo dos")
        await despachador.esperar_pendientes(2)

    assert enviados == [1]
    assert "Fallo al enviar el correo uno" in caplog.text


async def test_al_apagar_se_cancela_lo_que_no_termina_y_se_registra(caplog):
    despachador = DespachadorDeEnvios("segundo_plano", 5)

    async def eterno() -> None:
        await asyncio.sleep(60)

    await despachador.despachar(eterno, "un correo")
    with caplog.at_level(logging.WARNING):
        await despachador.esperar_pendientes(0.05)

    assert "Se cancelaron 1 envíos" in caplog.text
    assert not despachador._pendientes


async def test_esperar_sin_pendientes_vuelve_enseguida():
    await DespachadorDeEnvios("segundo_plano", 5).esperar_pendientes(10)


async def test_en_modo_inmediato_el_envio_se_hace_en_el_momento_y_no_lanza(caplog):
    despachador = DespachadorDeEnvios("inmediato", 5)
    enviados: list[int] = []

    async def sale() -> None:
        enviados.append(1)

    async def falla() -> None:
        raise RuntimeError("x")

    await despachador.despachar(sale, "un correo")
    with caplog.at_level(logging.WARNING):
        await despachador.despachar(falla, "otro correo")

    assert enviados == [1]
    assert "Fallo al enviar otro correo" in caplog.text
