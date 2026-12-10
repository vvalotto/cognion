"""Historia sembrada para el resultado final (`US-MF-04b`): la usan integración y los pasos BDD."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from httpx import ASGITransport, AsyncClient, Response
from sqlalchemy import insert, text

from src.actividad_evaluativa.entities import eventos, eventos_en_vivo
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada
from src.actividad_evaluativa.frameworks.db.models import EventoModel, RankingPorSesionModel
from src.app import app
from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import (
    SQLAlchemyUsuarioRepository,
)
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import SessionLocal, unidad_de_trabajo
from tests.integration.inc6._helpers import headers_de

PASADO = datetime(2020, 3, 1, 10, tzinfo=UTC)
PREGUNTAS = [uuid.uuid4() for _ in range(40)]


async def vaciar() -> None:
    async with SessionLocal() as sesion:
        for tabla in (
            "events",
            "ranking_por_sesion",
            "resultado_de_cierre",
            "parametros_de_calculo",
        ):
            await sesion.execute(text(f"DELETE FROM {tabla}"))
        await sesion.commit()


def filas_de_eventos(tipo: str, agregado: uuid.UUID, hechos: list[Any]) -> list[dict[str, Any]]:
    filas = []
    for numero, hecho in enumerate(hechos, start=1):
        guardado = para_almacenar(hecho)
        filas.append(
            {
                "id": uuid.uuid4(),
                "aggregate_type": tipo,
                "aggregate_id": agregado,
                "sequence_number": numero,
                "event_type": guardado.event_type,
                "payload": guardado.payload,
                "occurred_at": guardado.ocurrido_en,
                "schema_version": guardado.schema_version,
            }
        )
    return filas


def actividad_cerrada(
    materia_id: uuid.UUID, titulo: str, comision_id: uuid.UUID
) -> tuple[uuid.UUID, list[dict[str, Any]]]:
    actividad_id = uuid.uuid4()
    creada = eventos.ActividadEvaluativaCreada(
        actividad_id=actividad_id,
        materia_id=materia_id,
        fecha_apertura=PASADO - timedelta(days=30),
        fecha_cierre=PASADO,
        cantidad_preguntas=len(PREGUNTAS),
        cantidad_intentos_permitidos=1,
        titulo=titulo,
        comisiones_ids=frozenset({comision_id}),
        ocurrido_en=PASADO - timedelta(days=30),
    )
    return actividad_id, filas_de_eventos(
        "ActividadEvaluativaPeriodoAbierto", actividad_id, [creada]
    )


def evaluacion_finalizada(
    actividad_id: uuid.UUID,
    estudiante: str,
    correctas: int,
    total: int = 4,
    sin_responder: int = 0,
) -> list[dict[str, Any]]:
    """Una evaluación finalizada: `correctas` bien, `sin_responder` en blanco y el resto mal."""
    evaluacion_id = uuid.uuid4()
    cuando = PASADO - timedelta(days=10)
    hechos: list[Any] = [
        eventos.EvaluacionIniciada(
            evaluacion_id=evaluacion_id,
            actividad_id=actividad_id,
            estudiante_id=uuid.UUID(estudiante),
            preguntas_asignadas=[PreguntaAsignada(p, i) for i, p in enumerate(PREGUNTAS[:total])],
            ocurrido_en=cuando,
        )
    ]
    hechos += [
        eventos.RespuestaRegistrada(
            respuesta_id=uuid.uuid4(),
            evaluacion_id=evaluacion_id,
            pregunta_id=pregunta,
            numero_intento=1,
            contenido={"valor": True},
            es_correcta=numero < correctas,
            ocurrido_en=cuando + timedelta(minutes=numero),
        )
        for numero, pregunta in enumerate(PREGUNTAS[: total - sin_responder])
    ]
    hechos.append(
        eventos.EvaluacionFinalizada(
            evaluacion_id=evaluacion_id, actor="estudiante", ocurrido_en=cuando + timedelta(hours=1)
        )
    )
    return filas_de_eventos("Evaluacion", evaluacion_id, hechos)


def sesion_finalizada(
    comision_id: uuid.UUID, materia_id: uuid.UUID, puntos: dict[str, int]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    sesion_id = uuid.uuid4()
    cuando = PASADO - timedelta(days=2)
    filas = filas_de_eventos(
        "ActividadEvaluativaEnVivo",
        sesion_id,
        [
            eventos_en_vivo.SesionEnVivoCreada(
                sesion_id=sesion_id,
                comision_id=comision_id,
                materia_id=materia_id,
                preguntas=[PreguntaAsignada(PREGUNTAS[0], 0)],
                tiempo_limite_por_pregunta_segundos=30,
                ocurrido_en=cuando,
            ),
            eventos_en_vivo.SesionEnVivoFinalizada(
                sesion_id=sesion_id, ocurrido_en=cuando + timedelta(hours=1)
            ),
        ],
    )
    ranking = [
        {
            "sesion_id": sesion_id,
            "estudiante_id": uuid.UUID(estudiante),
            "puntaje_acumulado": puntaje,
            "ultima_actualizacion": cuando,
        }
        for estudiante, puntaje in puntos.items()
    ]
    return filas, ranking


async def sembrar(filas: list[dict[str, Any]], ranking: list[dict[str, Any]]) -> None:
    async with SessionLocal() as sesion:
        await sesion.execute(insert(EventoModel), filas)
        if ranking:
            await sesion.execute(insert(RankingPorSesionModel), ranking)
        await sesion.commit()


async def pedir(
    metodo: str, ruta: str, headers: dict[str, str], cuerpo: dict[str, Any] | None = None
) -> Response:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as cliente:
        return await cliente.request(metodo, ruta, headers=headers, json=cuerpo)


async def comision_con_docente() -> tuple[uuid.UUID, uuid.UUID, dict[str, str]]:
    """Materia y comisión reales con su docente; devuelve `(comision_id, materia_id, headers)`."""
    admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as cliente:
        creada = await cliente.post(
            "/materias", json={"nombre": "Ingeniería de Software"}, headers=admin
        )
        if creada.status_code == 409:  # el nombre quedó de un test anterior
            creada = await cliente.post(
                "/materias", json={"nombre": f"Materia {uuid.uuid4()}"}, headers=admin
            )
    materia_id = uuid.UUID(creada.json()["id"])
    hasher = BcryptPasswordHasher()
    async with unidad_de_trabajo() as sesion:
        usuarios = SQLAlchemyUsuarioRepository(sesion)
        alta = Usuario.crear(
            "Admin",
            f"admin.{uuid.uuid4()}@fiuner.edu.ar",
            hasher.hash("x"),
            TipoPerfil.ADMINISTRADOR,
        )
        docente = Usuario.crear(
            "Docente",
            f"docente.{uuid.uuid4()}@fiuner.edu.ar",
            hasher.hash("x"),
            TipoPerfil.DOCENTE,
        )
        await usuarios.guardar(alta)
        await usuarios.guardar(docente)
        comisiones = SQLAlchemyComisionRepository(sesion)
        comision = Comision.crear(materia_id, "lu 10-12", alta.id)
        await comisiones.guardar(comision)
        comision.asignar_docente(docente.id)
        await comisiones.actualizar(comision)
    return comision.id, materia_id, headers_de(docente.id, TipoPerfil.DOCENTE)


def ruta_resultado(comision_id: uuid.UUID, sufijo: str = "") -> str:
    return f"/analytics/comisiones/{comision_id}/resultado-final{sufijo}"


async def cerrar_comision(comision_id: uuid.UUID, docente: dict[str, str]) -> None:
    respuesta = await pedir("POST", f"/comisiones/{comision_id}/cerrar", docente)
    assert respuesta.status_code == 200, respuesta.text


async def cantidad_de_fotos() -> int:
    async with SessionLocal() as sesion:
        return (await sesion.execute(text("SELECT count(*) FROM resultado_de_cierre"))).scalar_one()


def ruta_parametros(comision_id: uuid.UUID) -> str:
    return f"/analytics/comisiones/{comision_id}/parametros-de-calculo"


def cuerpo_de_parametros(peso: float, cuenta_cero: bool = True) -> dict[str, Any]:
    return {"peso_evaluaciones": peso, "no_realizada_cuenta_cero": cuenta_cero}


async def parametros_de_las_fotos() -> list[dict[str, Any]]:
    """Los parámetros guardados con cada foto, en el orden de los cierres."""
    consulta = "SELECT parametros FROM resultado_de_cierre ORDER BY cerrada_en"
    async with SessionLocal() as sesion:
        return list((await sesion.execute(text(consulta))).scalars())


def evaluacion_en_curso(actividad_id: uuid.UUID, estudiante: str) -> list[dict[str, Any]]:
    """Una evaluación iniciada y sin finalizar."""
    evaluacion_id = uuid.uuid4()
    iniciada = eventos.EvaluacionIniciada(
        evaluacion_id=evaluacion_id,
        actividad_id=actividad_id,
        estudiante_id=uuid.UUID(estudiante),
        preguntas_asignadas=[PreguntaAsignada(PREGUNTAS[0], 0)],
        ocurrido_en=PASADO - timedelta(days=10),
    )
    return filas_de_eventos("Evaluacion", evaluacion_id, [iniciada])
