"""La migración que retira las invitaciones, en los dos sentidos (`US-13.3.4`).

Corre `alembic` real sobre una base descartable propia: no toca la de `DATABASE_URL`.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from tests.unit.inc9._base_descartable import BaseDescartable

ANTERIOR = "d5e7a9c1b3f6"
RETIRO = "e6f8a0b2c4d7"

COLUMNAS = {
    "id",
    "comision_id",
    "docente_id",
    "token",
    "generada_en",
    "expira_en",
    "usada_en",
    "grupal",
    "usos",
    "revocada_en",
}


@pytest.fixture
def base() -> Iterator[BaseDescartable]:
    """Una base descartable ya migrada hasta la revisión anterior al retiro."""
    base = BaseDescartable()
    base.crear()
    try:
        resultado = base.alembic("upgrade", ANTERIOR)
        assert resultado.returncode == 0, resultado.stderr[-800:]
        yield base
    finally:
        base.borrar()


def test_subir_borra_la_tabla_y_bajar_la_vuelve_a_crear_vacia(base: BaseDescartable) -> None:
    """Subir quita `invitacion`; bajar la deja con sus diez columnas y sin filas."""
    assert base.consulta("SELECT to_regclass('public.invitacion')") == "invitacion"

    assert base.alembic("upgrade", RETIRO).returncode == 0
    assert base.consulta("SELECT to_regclass('public.invitacion')") == ""
    assert base.revision_actual() == RETIRO

    assert base.alembic("downgrade", ANTERIOR).returncode == 0
    assert base.revision_actual() == ANTERIOR
    columnas = base.consulta(
        "SELECT column_name FROM information_schema.columns WHERE table_name = 'invitacion'"
    )
    assert set(columnas.splitlines()) == COLUMNAS
    assert base.consulta("SELECT count(*) FROM invitacion") == "0"
