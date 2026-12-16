"""Entidad `Inscripcion`: baja y reactivación (`US-13.1.1`)."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from src.identidad.entities.errors import InscripcionNoActiva
from src.identidad.entities.inscripcion import EstadoInscripcion, Inscripcion

AHORA = datetime(2026, 12, 16, tzinfo=UTC)


def _inscripcion() -> Inscripcion:
    return Inscripcion(uuid4(), uuid4(), AHORA)


def test_nace_activa() -> None:
    """Sin más datos, la inscripción está activa y no tiene baja."""
    inscripcion = _inscripcion()
    assert inscripcion.esta_activa
    assert inscripcion.baja_en is None and inscripcion.baja_por is None


def test_la_baja_guarda_cuando_y_quien() -> None:
    """Dar de baja registra la fecha y el autor."""
    inscripcion, quien = _inscripcion(), uuid4()
    inscripcion.dar_de_baja(quien, AHORA + timedelta(days=3))
    assert inscripcion.estado is EstadoInscripcion.DE_BAJA
    assert inscripcion.baja_en == AHORA + timedelta(days=3)
    assert inscripcion.baja_por == quien


def test_no_se_da_de_baja_dos_veces() -> None:
    """La segunda baja se rechaza y no pisa los datos de la primera."""
    inscripcion, quien = _inscripcion(), uuid4()
    inscripcion.dar_de_baja(quien, AHORA)
    with pytest.raises(InscripcionNoActiva):
        inscripcion.dar_de_baja(uuid4(), AHORA + timedelta(days=1))
    assert inscripcion.baja_por == quien


def test_reactivar_limpia_la_baja() -> None:
    """Volver deja la inscripción activa desde la nueva fecha."""
    inscripcion = _inscripcion()
    inscripcion.dar_de_baja(uuid4(), AHORA)
    inscripcion.reactivar(AHORA + timedelta(days=9))
    assert inscripcion.esta_activa
    assert inscripcion.inscripta_en == AHORA + timedelta(days=9)
    assert inscripcion.baja_en is None and inscripcion.baja_por is None
