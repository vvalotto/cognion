"""Las métricas del proceso ubican las historias del plan de mejoras (`US-MF-NN`)."""

import importlib.util
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location(
    "metricas_de_proceso", RAIZ / "scripts" / "metricas_de_proceso.py"
)
assert _spec is not None and _spec.loader is not None
metricas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(metricas)

pytestmark = pytest.mark.historia("US-MF-02")


def test_una_historia_de_mejoras_no_pertenece_a_un_incremento():
    etiqueta, iteracion = metricas.ubicar("US-MF-02", {})

    assert (etiqueta, iteracion) == ("Mejoras", "Mejoras-v1.2.0")
    assert metricas.numero_de_incremento(etiqueta) == metricas.GRUPO_MEJORAS


@pytest.mark.parametrize(
    ("us_id", "iteracion"),
    [
        ("US-RT-04", "Correctiva-v1.2.1"),
        ("US-RT-05", "Correctiva-v1.2.2"),
        ("US-RT-10", "Correctiva-v1.2.3"),
        ("US-RT-09", "Correctiva-v1.3.0"),
        ("US-RT-99", "Correctiva"),
    ],
)
def test_una_correctiva_lleva_la_version_en_que_salio(us_id: str, iteracion: str):
    assert metricas.ubicar(us_id, {}) == ("Correctiva", iteracion)


def test_el_informe_las_agrupa_al_final_con_su_nombre():
    base = {"points": 1, "seconds": 600, "start": "2026-12-05", "parcial": False}
    historias = [
        {**base, "id": "US-MF-02", "inc": "Mejoras"},
        {**base, "id": "US-12.1.1", "inc": "Inc12"},
    ]
    sin_ajustes = {"incremento": 12, "especificaciones": 1, "ajustes": 0, "defectos": 0}
    sin_ajustes |= {causa: 0 for causa in metricas.CAUSAS}

    texto = metricas.informe(historias, [sin_ajustes])

    assert texto.index("| 12 | 1 |") < texto.index("| Mejoras | 1 |")
