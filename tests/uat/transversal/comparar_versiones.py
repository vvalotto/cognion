"""UAT de `BL-019` (H5 y H6): los mismos datos servidos por dos versiones, y los eventos anteriores.

Pide todas las consultas a dos servidores (la versión anterior y la nueva) sobre dos copias de la misma
base y compara código y cuerpo. Además reconstruye cada agregado guardado con el código actual. Solo lee
(salvo lo que el propio servidor haga al arrancar). Para bases descartables: firma sus propios tokens con la
`SECRET_KEY` del entorno, que tiene que ser la de ambos servidores. Las URL llevan `/api`: sin eso, el servidor
de despliegue responde la página del frontend a todo y la comparación pasa sin haber comparado nada.

Uso:  SECRET_KEY=... DATABASE_URL=<copia nueva> UAT_URL_ANTES=http://localhost:8020/api \
      UAT_URL_DESPUES=http://localhost:8021/api .venv/bin/python -m tests.uat.transversal.comparar_versiones
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from uuid import UUID

import httpx
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import ActividadEvaluativaEnVivo
from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.eventos_registro import historia
from src.actividad_evaluativa.entities.participacion_en_vivo import ParticipacionEnVivo
from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer

ANTES = os.environ["UAT_URL_ANTES"].rstrip("/")
DESPUES = os.environ["UAT_URL_DESPUES"].rstrip("/")
SALIDA = os.environ.get("UAT_SALIDA", "quality/reports/uat/inc12/bl019/comparacion-versiones.json")
AGREGADOS = {
    c.__name__: c
    for c in (
        ActividadEvaluativaEnVivo,
        ActividadEvaluativaPeriodoAbierto,
        Evaluacion,
        ParticipacionEnVivo,
    )
}


async def filas(motor, sql: str) -> list:
    """Resultado de una consulta de solo lectura."""
    async with motor.connect() as conexion:
        return list((await conexion.execute(text(sql))).mappings())


async def reconstruir_todo(motor) -> tuple[int, list[str]]:
    """H6: reconstruye cada agregado guardado; devuelve cuántos y los errores."""
    streams: dict[tuple[str, UUID], list[EventoAlmacenado]] = {}
    for f in await filas(
        motor, "select * from events order by aggregate_type, aggregate_id, sequence_number"
    ):
        streams.setdefault((f["aggregate_type"], f["aggregate_id"]), []).append(
            EventoAlmacenado(
                f["sequence_number"],
                f["event_type"],
                f["payload"],
                f["occurred_at"],
                f["schema_version"],
            )
        )
    errores = []
    for (tipo, aid), registros in streams.items():
        try:
            AGREGADOS[tipo].reconstruir(historia(registros))
        except Exception as error:  # se informa cualquiera
            errores.append(f"{tipo} {aid}: {type(error).__name__}: {error}")
    return len(streams), errores


async def consultas(motor) -> list[tuple[TipoPerfil, UUID, str]]:
    """Todas las consultas a comparar, con quién las pide."""
    ids = lambda t: filas(motor, f"select id from {t}")  # noqa: E731
    admins = [f["id"] for f in await ids("administrador")]
    docentes = [f["id"] for f in await ids("docente")]
    estudiantes = await filas(
        motor, "select estudiante_id as id, comision_id from inscripcion where estado = 'activa'"
    )
    materias = [f["id"] for f in await ids("materia")]
    comisiones = await filas(motor, "select id, materia_id from comision")
    asignados = await filas(motor, "select comision_id, docente_id from comision_docentes")
    bancos = [f["id"] for f in await ids("banco")]
    actividades = await filas(
        motor,
        "select distinct aggregate_id as id from events where aggregate_type='ActividadEvaluativaPeriodoAbierto'",
    )
    sesiones = await filas(
        motor,
        "select aggregate_id as id, payload->>'comision_id' as comision_id from events "
        "where event_type='SesionEnVivoCreada'",
    )
    evaluaciones = await filas(
        motor,
        "select aggregate_id as id, payload->>'estudiante_id' as estudiante_id from events "
        "where event_type='EvaluacionIniciada'",
    )
    c: list[tuple[TipoPerfil, UUID, str]] = []
    admin = admins[0]
    como_admin, como_doc, como_est = (
        TipoPerfil.ADMINISTRADOR,
        TipoPerfil.DOCENTE,
        TipoPerfil.ESTUDIANTE,
    )
    c += [(como_admin, admin, "/materias"), (como_admin, admin, "/usuarios?tamanio_pagina=500")]
    c += [(como_admin, admin, f"/materias/{m}/comisiones") for m in materias]
    for com in comisiones:
        c += [
            (como_admin, admin, f"/comisiones/{com['id']}"),
            (como_admin, admin, f"/comisiones/{com['id']}/estudiantes"),
        ]
    materia_de = {str(x["id"]): x["materia_id"] for x in comisiones}
    for d in docentes:
        c += [(como_doc, d, "/actividades"), (como_doc, d, "/sesiones-en-vivo")]
        c += [(como_doc, d, f"/bancos/{b}/preguntas") for b in bancos]
        c += [(como_doc, d, f"/actividades/{a['id']}") for a in actividades]
        c += [(como_doc, d, f"/analytics/actividades/{a['id']}/completitud") for a in actividades]
        for m in materias:
            c += [
                (como_doc, d, f"/analytics/materias/{m}/{r}")
                for r in ("ranking-preguntas-falladas", "tasa-error-por-tema")
            ]
    for a in asignados:
        d, com, m = a["docente_id"], a["comision_id"], materia_de[str(a["comision_id"])]
        c += [
            (como_doc, d, f"/analytics/materias/{m}/comisiones/{com}/{r}")
            for r in ("desempeno", "evolucion-temporal")
        ]
        for e in (x for x in estudiantes if x["comision_id"] == com):
            c += [
                (como_doc, d, f"/analytics/materias/{m}/estudiantes/{e['id']}/{r}")
                for r in ("desempeno", "evolucion-temporal")
            ]
        for s in (x for x in sesiones if x["comision_id"] == str(com)):
            c += [
                (como_doc, d, f"/sesiones-en-vivo/{s['id']}{r}")
                for r in ("", "/ranking", "/participantes")
            ]
    for e in estudiantes:
        m = materia_de[str(e["comision_id"])]
        c += [
            (como_est, e["id"], "/actividades/mis-actividades"),
            (como_est, e["id"], "/identidad/estudiante/materias"),
        ]
        c += [(como_est, e["id"], f"/analytics/materias/{m}/mi-desempeno")]
        for s in (x for x in sesiones if x["comision_id"] == str(e["comision_id"])):
            c += [(como_est, e["id"], f"/sesiones-en-vivo/{s['id']}{r}") for r in ("", "/ranking")]
    c += [
        (como_est, UUID(ev["estudiante_id"]), f"/evaluaciones/{ev['id']}/revision")
        for ev in evaluaciones
    ]
    return c


def pedir(base: str, token: str, ruta: str) -> tuple[int, object]:
    """Código y cuerpo de un GET."""
    r = httpx.get(base + ruta, headers={"Authorization": f"Bearer {token}"}, timeout=120)
    try:
        return r.status_code, r.json()
    except ValueError:
        return r.status_code, r.text


async def main() -> int:
    """Corre H6 y H5; devuelve 0 si no hay errores ni diferencias."""
    motor = create_async_engine(os.environ["DATABASE_URL"])
    streams, errores = await reconstruir_todo(motor)
    print(f"H6: {streams} agregados reconstruidos, {len(errores)} errores")
    lista = await consultas(motor)
    await motor.dispose()
    emisor = PyJWTIssuer()
    diferencias, codigos = [], {}
    for rol, usuario, ruta in lista:
        token = emisor.emitir(usuario, rol).token
        a, d = pedir(ANTES, token, ruta), pedir(DESPUES, token, ruta)
        codigos[a[0]] = codigos.get(a[0], 0) + 1
        if a != d:
            diferencias.append({"rol": rol.value, "ruta": ruta, "antes": a, "despues": d})
    print(f"H5: {len(lista)} consultas, códigos (antes) {codigos}, {len(diferencias)} diferencias")
    for x in errores[:10]:
        print("  ", x)
    for x in diferencias[:10]:
        print(
            "  ",
            x["rol"],
            x["ruta"],
            json.dumps(x["antes"], default=str)[:200],
            "=>",
            json.dumps(x["despues"], default=str)[:200],
        )
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(
            {
                "agregados_reconstruidos": streams,
                "errores_de_reconstruccion": errores,
                "consultas": len(lista),
                "codigos": codigos,
                "diferencias": [
                    {
                        "rol": x["rol"],
                        "ruta": x["ruta"],
                        "antes": x["antes"][0],
                        "despues": x["despues"][0],
                    }
                    for x in diferencias
                ],
            },
            f,
            ensure_ascii=False,
            indent=1,
        )
    return 1 if errores or diferencias else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
