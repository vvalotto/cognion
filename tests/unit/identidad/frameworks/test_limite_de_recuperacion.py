"""Límite de pedidos de recuperación de contraseña (`US-RT-09`, `IDE-DI-11`)."""

from src.identidad.frameworks.limite_de_recuperacion_en_memoria import (
    LimiteDeRecuperacionEnMemoria,
)

VENTANA = 15 * 60.0


class _Reloj:
    def __init__(self) -> None:
        self.ahora = 1000.0

    def __call__(self) -> float:
        return self.ahora


def _limite(reloj: _Reloj, por_correo: int = 3, por_origen: int = 10):
    return LimiteDeRecuperacionEnMemoria(por_correo, por_origen, VENTANA, reloj)


def test_el_cuarto_pedido_de_un_correo_no_entra():
    limite = _limite(_Reloj())
    assert [limite.admitir("a@x.com", f"10.0.0.{i}") for i in range(4)] == [True] * 3 + [False]


def test_el_correo_se_cuenta_sin_distinguir_mayusculas_ni_espacios():
    limite = _limite(_Reloj(), por_correo=2)
    assert limite.admitir("A@x.com", "1") and limite.admitir(" a@X.com ", "2")
    assert not limite.admitir("a@x.com", "3")


def test_un_origen_no_puede_recorrer_correos():
    limite = _limite(_Reloj())
    assert all(limite.admitir(f"u{i}@x.com", "10.0.0.1") for i in range(10))
    assert not limite.admitir("nuevo@x.com", "10.0.0.1")
    assert limite.admitir("nuevo@x.com", "10.0.0.2")


def test_un_pedido_rechazado_no_consume_cupo():
    reloj = _Reloj()
    limite = _limite(reloj, por_origen=3)
    assert limite.admitir("a@x.com", "o1") and limite.admitir("a@x.com", "o1")
    assert limite.admitir("a@x.com", "o1")
    assert not limite.admitir("a@x.com", "o1")  # tope por correo: no cuenta contra el origen
    assert not limite.admitir("b@x.com", "o1")  # el origen ya llegó a 3 por los admitidos
    assert limite.admitir("b@x.com", "o2")


def test_pasada_la_ventana_se_puede_volver_a_pedir():
    reloj = _Reloj()
    limite = _limite(reloj)
    assert [limite.admitir("a@x.com", "o") for _ in range(3)] == [True] * 3
    assert not limite.admitir("a@x.com", "o")
    reloj.ahora += VENTANA
    assert limite.admitir("a@x.com", "o")


def test_la_ventana_es_deslizante():
    reloj = _Reloj()
    limite = _limite(reloj, por_correo=2)
    assert limite.admitir("a@x.com", "o")
    reloj.ahora += VENTANA / 2
    assert limite.admitir("a@x.com", "o")
    assert not limite.admitir("a@x.com", "o")
    reloj.ahora += VENTANA / 2  # vence solo el primero
    assert limite.admitir("a@x.com", "o")
    assert not limite.admitir("a@x.com", "o")


def test_las_claves_vencidas_se_barren_y_la_memoria_no_crece():
    reloj = _Reloj()
    limite = _limite(reloj, por_origen=1000)
    for i in range(500):
        limite.admitir(f"u{i}@x.com", f"o{i}")
    reloj.ahora += VENTANA + 61
    limite.admitir("otro@x.com", "otro")
    assert len(limite._por_correo) == 1 and len(limite._por_origen) == 1
