"""Reglas de la eliminación de actividades y sesiones, y la baja en la reconstrucción."""

from datetime import timedelta
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
    EstadoSesionEnVivo,
)
from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.eliminacion import (
    admite_aviso_de_eliminacion,
    eliminar_actividad,
    eliminar_sesion,
)
from src.actividad_evaluativa.entities.errors import (
    ActividadConEvaluaciones,
    ActividadNoExiste,
    SesionNoExiste,
    SesionYaIniciada,
)
from src.actividad_evaluativa.entities.vigencia import fue_eliminada
from tests._reloj import RelojDePrueba

pytestmark = pytest.mark.historia("US-MF-02")

AHORA = RelojDePrueba().ahora()


def _actividad(desde_dias: int = -1, hasta_dias: int = 1):
    return ActividadEvaluativaPeriodoAbierto.crear(
        uuid4(),
        AHORA + timedelta(days=desde_dias),
        AHORA + timedelta(days=hasta_dias),
        5,
        1,
        comisiones_ids=frozenset({uuid4()}),
        ahora=AHORA,
    )


class _Sesion:
    """Lo único que mira `eliminar_sesion`."""

    def __init__(self, estado: EstadoSesionEnVivo) -> None:
        self.id = uuid4()
        self.estado = estado


class TestPeriodoAbierto:
    def test_sin_evaluaciones_emite_la_eliminacion(self):
        actividad, _ = _actividad()

        evento = eliminar_actividad(actividad, 0, AHORA)

        assert (evento.actividad_id, evento.ocurrido_en) == (actividad.id, AHORA)

    def test_con_una_evaluacion_se_rechaza(self):
        actividad, _ = _actividad()

        with pytest.raises(ActividadConEvaluaciones):
            eliminar_actividad(actividad, 1, AHORA)

    def test_una_eliminada_no_se_reconstruye(self):
        actividad, creada = _actividad()
        eventos = [creada, eliminar_actividad(actividad, 0, AHORA)]

        assert fue_eliminada(eventos)
        assert not fue_eliminada(eventos[:1])
        with pytest.raises(ActividadNoExiste):
            ActividadEvaluativaPeriodoAbierto.reconstruir(eventos)

    @pytest.mark.parametrize(("desde", "hasta"), [(-1, 1), (1, 2)])
    def test_admite_aviso_si_esta_en_curso_o_programada(self, desde, hasta):
        actividad, _ = _actividad(desde, hasta)

        assert admite_aviso_de_eliminacion(actividad, AHORA)

    def test_no_admite_aviso_vencida(self):
        actividad, _ = _actividad(-2, -1)

        assert not admite_aviso_de_eliminacion(actividad, AHORA)

    def test_no_admite_aviso_cerrada(self):
        actividad, _ = _actividad()
        actividad.cerrar(AHORA)

        assert not admite_aviso_de_eliminacion(actividad, AHORA)


class TestSesionEnVivo:
    @pytest.mark.parametrize("estado", [EstadoSesionEnVivo.EN_ESPERA, EstadoSesionEnVivo.CANCELADA])
    def test_sin_iniciar_se_elimina(self, estado):
        sesion = _Sesion(estado)

        assert eliminar_sesion(sesion, AHORA).sesion_id == sesion.id

    @pytest.mark.parametrize("estado", [EstadoSesionEnVivo.EN_CURSO, EstadoSesionEnVivo.FINALIZADA])
    def test_iniciada_se_rechaza(self, estado):
        with pytest.raises(SesionYaIniciada):
            eliminar_sesion(_Sesion(estado), AHORA)

    def test_una_eliminada_no_se_reconstruye(self):
        sesion, creada = ActividadEvaluativaEnVivo.crear(uuid4(), uuid4(), [], 30, ahora=AHORA)

        with pytest.raises(SesionNoExiste):
            ActividadEvaluativaEnVivo.reconstruir([creada, eliminar_sesion(sesion, AHORA)])
