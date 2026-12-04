"""Tests unitarios del aggregate `ActividadEvaluativaEnVivo` y su evento (US-6.1.2)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
    EstadoSesionEnVivo,
    aplicar_evento,
)
from src.actividad_evaluativa.entities.conduccion_de_pregunta import ConduccionDePregunta
from src.actividad_evaluativa.entities.errors import (
    ComisionNoExiste,
    TiempoLimiteInvalido,
)
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.eventos_en_vivo import (
    SesionEnVivoCreada,
    SiguientePreguntaPresentada,
)
from src.actividad_evaluativa.entities.eventos_registro import historia
from tests._eventos import completo


def _preguntas(cantidad: int = 3):
    return Evaluacion.armar_preguntas_asignadas([uuid4() for _ in range(cantidad)])


class TestCrear:
    def test_crea_en_espera_sin_pregunta_actual(self):
        comision_id, materia_id = uuid4(), uuid4()
        preguntas = _preguntas()

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            comision_id, materia_id, preguntas, 30, ahora=datetime.now(UTC)
        )

        assert sesion.comision_id == comision_id
        assert sesion.materia_id == materia_id
        assert sesion.preguntas == preguntas
        assert sesion.tiempo_limite_por_pregunta_segundos == 30
        assert sesion.estado == EstadoSesionEnVivo.EN_ESPERA
        assert sesion.pregunta_actual_indice is None
        assert sesion.opciones_mostradas is False
        assert sesion.pregunta_actual_cerrada is False

    def test_unidad_y_tema_vacios_se_normalizan_a_none(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, unidad_tematica="", tema="", ahora=datetime.now(UTC)
        )

        assert sesion.unidad_tematica is None
        assert sesion.tema is None

    def test_conserva_unidad_y_tema(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(),
            uuid4(),
            _preguntas(),
            30,
            unidad_tematica="U1",
            tema="T1",
            ahora=datetime.now(UTC),
        )

        assert sesion.unidad_tematica == "U1"
        assert sesion.tema == "T1"

    @pytest.mark.parametrize("tiempo", [0, -5])
    def test_rechaza_tiempo_limite_no_positivo(self, tiempo):
        with pytest.raises(TiempoLimiteInvalido):
            ActividadEvaluativaEnVivo.crear(
                uuid4(), uuid4(), _preguntas(), tiempo, ahora=datetime.now(UTC)
            )[0]

    def test_cada_sesion_tiene_id_propio(self):
        a, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        b, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )

        assert a.id != b.id


class TestSesionEnVivoCreada:
    def test_crear_emite_el_evento_con_los_campos(self):
        ahora = datetime.now(UTC)
        sesion, evento = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 45, unidad_tematica="U1", tema="T1", ahora=ahora
        )

        assert isinstance(evento, SesionEnVivoCreada)
        assert evento.sesion_id == sesion.id
        assert evento.comision_id == sesion.comision_id
        assert evento.materia_id == sesion.materia_id
        assert evento.preguntas == sesion.preguntas
        assert evento.tiempo_limite_por_pregunta_segundos == 45
        assert evento.unidad_tematica == "U1"
        assert evento.tema == "T1"
        assert evento.ocurrido_en == ahora


class TestErrores:
    def test_tiempo_limite_invalido_guarda_el_valor_y_arma_mensaje(self):
        error = TiempoLimiteInvalido(0)

        assert error.tiempo_limite_segundos == 0
        assert "0" in str(error)

    def test_comision_no_existe_guarda_el_id_y_arma_mensaje(self):
        comision_id = uuid4()

        error = ComisionNoExiste(comision_id)

        assert error.comision_id == comision_id
        assert str(comision_id) in str(error)


def _evento_creada(sesion):
    from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado

    return EventoAlmacenado(
        sequence_number=1,
        event_type="SesionEnVivoCreada",
        payload={
            "sesion_id": str(sesion.id),
            "comision_id": str(sesion.comision_id),
            "materia_id": str(sesion.materia_id),
            "preguntas": [
                {"pregunta_id": str(p.pregunta_id), "orden": p.orden} for p in sesion.preguntas
            ],
            "tiempo_limite_por_pregunta_segundos": sesion.tiempo_limite_por_pregunta_segundos,
            "unidad_tematica": sesion.unidad_tematica,
            "tema": sesion.tema,
            "ocurrido_en": datetime.now(UTC).isoformat(),
        },
        occurred_at=None,
    )


def _evento(tipo: str, secuencia: int, payload: dict | None = None):
    from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado

    return EventoAlmacenado(
        sequence_number=secuencia,
        event_type=tipo,
        payload=completo(payload),
        occurred_at=datetime.now(UTC),
    )


class TestReconstruir:
    def test_reconstruye_la_sesion_recien_creada(self):
        original, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(),
            uuid4(),
            _preguntas(4),
            45,
            unidad_tematica="U1",
            tema="T1",
            ahora=datetime.now(UTC),
        )

        sesion = ActividadEvaluativaEnVivo.reconstruir(historia([_evento_creada(original)]))

        assert sesion.id == original.id
        assert sesion.comision_id == original.comision_id
        assert sesion.materia_id == original.materia_id
        assert sesion.preguntas == original.preguntas
        assert sesion.tiempo_limite_por_pregunta_segundos == 45
        assert sesion.unidad_tematica == "U1"
        assert sesion.tema == "T1"
        assert sesion.estado == EstadoSesionEnVivo.EN_ESPERA

    def test_iniciada_pasa_a_en_curso(self):
        original, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )

        sesion = ActividadEvaluativaEnVivo.reconstruir(
            historia([_evento_creada(original), _evento("SesionEnVivoIniciada", 2)])
        )

        assert sesion.estado == EstadoSesionEnVivo.EN_CURSO

    def test_finalizada_pasa_a_finalizada(self):
        original, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )

        sesion = ActividadEvaluativaEnVivo.reconstruir(
            historia(
                [
                    _evento_creada(original),
                    _evento("SesionEnVivoIniciada", 2),
                    _evento("SesionEnVivoFinalizada", 3),
                ]
            )
        )

        assert sesion.estado == EstadoSesionEnVivo.FINALIZADA

    def test_ignora_los_event_type_sin_efecto_sobre_el_estado(self):
        original, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )

        sesion = ActividadEvaluativaEnVivo.reconstruir(
            historia([_evento_creada(original), _evento("PreguntaEnVivoCerrada", 2)])
        )

        assert sesion.estado == EstadoSesionEnVivo.EN_ESPERA


class TestValidarParaUnirse:
    def test_admite_en_espera_y_en_curso(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.validar_para_unirse()

        sesion.estado = EstadoSesionEnVivo.EN_CURSO
        sesion.validar_para_unirse()

    def test_rechaza_finalizada(self):
        from src.actividad_evaluativa.entities.errors import SesionYaFinalizada

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.estado = EstadoSesionEnVivo.FINALIZADA

        with pytest.raises(SesionYaFinalizada):
            sesion.validar_para_unirse()


class TestIniciar:
    def test_pasa_a_en_curso_con_la_primera_pregunta_actual(self):
        preguntas = _preguntas(3)
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), preguntas, 30, ahora=datetime.now(UTC)
        )

        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))

        assert sesion.estado == EstadoSesionEnVivo.EN_CURSO
        assert sesion.pregunta_actual_indice == 0
        assert sesion.opciones_mostradas is False
        assert sesion.pregunta_actual_cerrada is False
        assert sesion.pregunta_actual() == preguntas[0]

    @pytest.mark.parametrize("estado", [EstadoSesionEnVivo.EN_CURSO, EstadoSesionEnVivo.FINALIZADA])
    def test_rechaza_si_ya_no_esta_en_espera(self, estado):
        from src.actividad_evaluativa.entities.errors import SesionYaIniciada

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.estado = estado

        with pytest.raises(SesionYaIniciada):
            ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))

    def test_no_muta_si_se_rechaza(self):
        from src.actividad_evaluativa.entities.errors import SesionYaIniciada

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.estado = EstadoSesionEnVivo.FINALIZADA

        with pytest.raises(SesionYaIniciada):
            ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))

        assert sesion.estado == EstadoSesionEnVivo.FINALIZADA
        assert sesion.pregunta_actual_indice is None

    def test_pregunta_actual_sin_iniciar_levanta(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )

        with pytest.raises(ValueError):
            sesion.pregunta_actual()


class TestReconstruirConInicioReal:
    def test_toma_la_pregunta_actual_del_payload(self):
        from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado

        original, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(4), 30, ahora=datetime.now(UTC)
        )
        iniciada = EventoAlmacenado(
            sequence_number=2,
            event_type="SesionEnVivoIniciada",
            payload=completo({"sesion_id": str(original.id), "pregunta_actual_indice": 0}),
            occurred_at=datetime.now(UTC),
        )

        sesion = ActividadEvaluativaEnVivo.reconstruir(
            historia([_evento_creada(original), iniciada])
        )

        assert sesion.estado == EstadoSesionEnVivo.EN_CURSO
        assert sesion.pregunta_actual_indice == 0
        assert sesion.pregunta_actual() == original.preguntas[0]

    def test_payload_minimo_sembrado_asume_la_primera_pregunta(self):
        original, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )

        sesion = ActividadEvaluativaEnVivo.reconstruir(
            historia([_evento_creada(original), _evento("SesionEnVivoIniciada", 2)])
        )

        assert sesion.pregunta_actual_indice == 0


class TestMostrarOpciones:
    def _en_curso(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))
        return sesion

    def test_marca_las_opciones_y_registra_el_instante(self):
        sesion = self._en_curso()
        ahora = datetime.now(UTC)

        ConduccionDePregunta(sesion).mostrar_opciones(None, ahora)

        assert sesion.opciones_mostradas is True
        assert sesion.opciones_mostradas_en == ahora

    @pytest.mark.parametrize(
        "estado", [EstadoSesionEnVivo.EN_ESPERA, EstadoSesionEnVivo.FINALIZADA]
    )
    def test_rechaza_si_no_esta_en_curso(self, estado):
        from src.actividad_evaluativa.entities.errors import SesionNoEnCurso

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.estado = estado

        with pytest.raises(SesionNoEnCurso):
            ConduccionDePregunta(sesion).mostrar_opciones(None, datetime.now(UTC))

        assert sesion.opciones_mostradas is False
        assert sesion.opciones_mostradas_en is None

    def test_rechaza_si_ya_estaban_mostradas_sin_pisar_el_instante(self):
        from datetime import UTC, datetime, timedelta

        from src.actividad_evaluativa.entities.errors import OpcionesYaMostradas

        sesion = self._en_curso()
        primero = datetime.now(UTC)
        ConduccionDePregunta(sesion).mostrar_opciones(None, primero)

        with pytest.raises(OpcionesYaMostradas):
            ConduccionDePregunta(sesion).mostrar_opciones(None, primero + timedelta(seconds=5))

        assert sesion.opciones_mostradas_en == primero

    def test_reconstruir_aplica_el_evento_de_opciones_mostradas(self):
        original, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        ocurrido = datetime.now(UTC)

        sesion = ActividadEvaluativaEnVivo.reconstruir(
            historia(
                [
                    _evento_creada(original),
                    _evento("SesionEnVivoIniciada", 2),
                    _evento("OpcionesEnVivoMostradas", 3, {"ocurrido_en": ocurrido.isoformat()}),
                ]
            )
        )

        assert sesion.opciones_mostradas is True
        assert sesion.opciones_mostradas_en == ocurrido


class TestEventoOpcionesMostradas:
    def test_el_evento_toma_la_pregunta_actual(self):
        ahora = datetime.now(UTC)
        sesion, _ = ActividadEvaluativaEnVivo.crear(uuid4(), uuid4(), _preguntas(), 30, ahora=ahora)
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", ahora)

        evento = ConduccionDePregunta(sesion).mostrar_opciones(["a", "b"], ahora)

        assert evento.sesion_id == sesion.id
        assert evento.pregunta_actual_indice == 0
        assert evento.pregunta_id == sesion.pregunta_actual().pregunta_id
        assert evento.opciones == ["a", "b"]
        assert evento.ocurrido_en == ahora
        assert sesion.opciones_mostradas_en == ahora


class TestCerrarPregunta:
    def _con_opciones_mostradas(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))
        ConduccionDePregunta(sesion).mostrar_opciones(None, datetime.now(UTC))
        return sesion

    def test_marca_la_pregunta_como_cerrada(self):
        sesion = self._con_opciones_mostradas()

        ConduccionDePregunta(sesion).cerrar_pregunta(datetime.now(UTC))

        assert sesion.pregunta_actual_cerrada is True

    @pytest.mark.parametrize(
        "estado", [EstadoSesionEnVivo.EN_ESPERA, EstadoSesionEnVivo.FINALIZADA]
    )
    def test_rechaza_si_no_esta_en_curso(self, estado):
        from src.actividad_evaluativa.entities.errors import SesionNoEnCurso

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.estado = estado

        with pytest.raises(SesionNoEnCurso):
            ConduccionDePregunta(sesion).cerrar_pregunta(datetime.now(UTC))

        assert sesion.pregunta_actual_cerrada is False

    def test_rechaza_si_las_opciones_no_se_mostraron(self):
        from src.actividad_evaluativa.entities.errors import OpcionesNoMostradasTodavia

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))

        with pytest.raises(OpcionesNoMostradasTodavia):
            ConduccionDePregunta(sesion).cerrar_pregunta(datetime.now(UTC))

        assert sesion.pregunta_actual_cerrada is False

    def test_rechaza_si_ya_estaba_cerrada(self):
        from src.actividad_evaluativa.entities.errors import PreguntaYaCerrada

        sesion = self._con_opciones_mostradas()
        ConduccionDePregunta(sesion).cerrar_pregunta(datetime.now(UTC))

        with pytest.raises(PreguntaYaCerrada):
            ConduccionDePregunta(sesion).cerrar_pregunta(datetime.now(UTC))

    def test_evento_toma_la_pregunta_actual(self):
        sesion = self._con_opciones_mostradas()
        ahora = datetime.now(UTC)

        evento = ConduccionDePregunta(sesion).cerrar_pregunta(ahora)

        assert evento.sesion_id == sesion.id
        assert evento.pregunta_actual_indice == 0
        assert evento.pregunta_id == sesion.pregunta_actual().pregunta_id
        assert evento.ocurrido_en == ahora


class TestAvanzar:
    def _cerrada(self, cantidad: int = 3, indice: int = 0):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(cantidad), 30, ahora=datetime.now(UTC)
        )
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))
        sesion.pregunta_actual_indice = indice
        ConduccionDePregunta(sesion).mostrar_opciones(None, datetime.now(UTC))
        ConduccionDePregunta(sesion).cerrar_pregunta(datetime.now(UTC))
        return sesion

    def test_pasa_a_la_siguiente_con_el_estado_inicial(self):
        sesion = self._cerrada()

        ConduccionDePregunta(sesion).avanzar("enunciado", "verdadero_falso", datetime.now(UTC))

        assert sesion.pregunta_actual_indice == 1
        assert sesion.opciones_mostradas is False
        assert sesion.opciones_mostradas_en is None
        assert sesion.pregunta_actual_cerrada is False

    def test_avanza_hasta_la_ultima_pregunta(self):
        sesion = self._cerrada(cantidad=5, indice=3)

        ConduccionDePregunta(sesion).avanzar("enunciado", "verdadero_falso", datetime.now(UTC))

        assert sesion.pregunta_actual_indice == 4

    @pytest.mark.parametrize(
        "estado", [EstadoSesionEnVivo.EN_ESPERA, EstadoSesionEnVivo.FINALIZADA]
    )
    def test_rechaza_si_no_esta_en_curso(self, estado):
        from src.actividad_evaluativa.entities.errors import SesionNoEnCurso

        sesion = self._cerrada()
        sesion.estado = estado

        with pytest.raises(SesionNoEnCurso):
            ConduccionDePregunta(sesion).avanzar("enunciado", "verdadero_falso", datetime.now(UTC))

        assert sesion.pregunta_actual_indice == 0

    def test_rechaza_si_la_pregunta_no_fue_cerrada_sin_mutar(self):
        from src.actividad_evaluativa.entities.errors import PreguntaActualNoCerrada

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))
        ConduccionDePregunta(sesion).mostrar_opciones(None, datetime.now(UTC))

        with pytest.raises(PreguntaActualNoCerrada):
            ConduccionDePregunta(sesion).avanzar("enunciado", "verdadero_falso", datetime.now(UTC))

        assert sesion.pregunta_actual_indice == 0
        assert sesion.opciones_mostradas is True

    def test_rechaza_en_la_ultima_pregunta_sin_mutar(self):
        from src.actividad_evaluativa.entities.errors import NoQuedanPreguntas

        sesion = self._cerrada(cantidad=3, indice=2)

        with pytest.raises(NoQuedanPreguntas):
            ConduccionDePregunta(sesion).avanzar("enunciado", "verdadero_falso", datetime.now(UTC))

        assert sesion.pregunta_actual_indice == 2
        assert sesion.pregunta_actual_cerrada is True

    def test_evento_toma_la_nueva_pregunta_actual(self):
        sesion = self._cerrada()

        evento = ConduccionDePregunta(sesion).avanzar(
            "Enunciado 2", "opcion_multiple", datetime.now(UTC)
        )

        assert evento.sesion_id == sesion.id
        assert evento.pregunta_actual_indice == 1
        assert evento.pregunta_id == sesion.preguntas[1].pregunta_id
        assert evento.enunciado == "Enunciado 2"
        assert evento.tipo == "opcion_multiple"

    def test_reconstruir_aplica_el_evento_y_resetea_el_estado_de_la_pregunta(self):
        sesion = self._cerrada()
        sesion.opciones_mostradas_en = datetime.now(UTC)
        evento = SiguientePreguntaPresentada(
            sesion_id=sesion.id,
            pregunta_actual_indice=1,
            pregunta_id=sesion.preguntas[1].pregunta_id,
            enunciado="x",
            tipo="verdadero_falso",
            ocurrido_en=datetime.now(UTC),
        )

        aplicar_evento(sesion, evento)

        assert sesion.pregunta_actual_indice == 1
        assert sesion.opciones_mostradas is False
        assert sesion.opciones_mostradas_en is None
        assert sesion.pregunta_actual_cerrada is False


class TestCancelar:
    """`cancelar()` e INV-AEV-10 (`US-ADJ-58`)."""

    def test_en_espera_pasa_a_cancelada(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )

        sesion.cancelar(datetime.now(UTC))

        assert sesion.estado == EstadoSesionEnVivo.CANCELADA

    @pytest.mark.parametrize("estado", [EstadoSesionEnVivo.EN_CURSO, EstadoSesionEnVivo.FINALIZADA])
    def test_rechaza_si_ya_se_inicio(self, estado):
        from src.actividad_evaluativa.entities.errors import SesionYaIniciada

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.estado = estado

        with pytest.raises(SesionYaIniciada):
            sesion.cancelar(datetime.now(UTC))

        assert sesion.estado == estado

    def test_rechaza_cancelar_dos_veces(self):
        from src.actividad_evaluativa.entities.errors import SesionYaCancelada

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.cancelar(datetime.now(UTC))

        with pytest.raises(SesionYaCancelada):
            sesion.cancelar(datetime.now(UTC))

    def test_cancelada_rechaza_unirse_e_iniciar(self):
        from src.actividad_evaluativa.entities.errors import SesionYaCancelada

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.cancelar(datetime.now(UTC))

        with pytest.raises(SesionYaCancelada):
            sesion.validar_para_unirse()
        with pytest.raises(SesionYaCancelada):
            ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))
        assert sesion.pregunta_actual_indice is None

    def test_cancelada_no_se_finaliza(self):
        from src.actividad_evaluativa.entities.errors import SesionNoEnCurso

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )
        sesion.cancelar(datetime.now(UTC))

        with pytest.raises(SesionNoEnCurso):
            sesion.finalizar(datetime.now(UTC))

    def test_reconstruir_aplica_la_cancelacion(self):
        original, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(), 30, ahora=datetime.now(UTC)
        )

        sesion = ActividadEvaluativaEnVivo.reconstruir(
            historia([_evento_creada(original), _evento("SesionEnVivoCancelada", 2)])
        )

        assert sesion.estado == EstadoSesionEnVivo.CANCELADA


class TestFinalizarEnCualquierEtapa:
    """INV-AEV-03 modificado (`US-ADJ-58`): finalizar no exige la pregunta cerrada."""

    def test_finaliza_sin_opciones_mostradas(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(4), 30, ahora=datetime.now(UTC)
        )
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))

        sesion.finalizar(datetime.now(UTC))

        assert sesion.estado == EstadoSesionEnVivo.FINALIZADA
        assert sesion.pregunta_actual_cerrada is False

    def test_finaliza_con_las_opciones_a_la_vista(self):
        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(4), 30, ahora=datetime.now(UTC)
        )
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))
        ConduccionDePregunta(sesion).mostrar_opciones(None, datetime.now(UTC))

        sesion.finalizar(datetime.now(UTC))

        assert sesion.estado == EstadoSesionEnVivo.FINALIZADA
        assert sesion.pregunta_actual_cerrada is False

    def test_avanzar_sigue_exigiendo_la_pregunta_cerrada(self):
        from src.actividad_evaluativa.entities.errors import PreguntaActualNoCerrada

        sesion, _ = ActividadEvaluativaEnVivo.crear(
            uuid4(), uuid4(), _preguntas(4), 30, ahora=datetime.now(UTC)
        )
        ConduccionDePregunta(sesion).iniciar("enunciado", "verdadero_falso", datetime.now(UTC))

        with pytest.raises(PreguntaActualNoCerrada):
            ConduccionDePregunta(sesion).avanzar("enunciado", "verdadero_falso", datetime.now(UTC))
