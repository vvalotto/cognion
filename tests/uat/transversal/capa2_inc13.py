"""UAT Capa 2 del Incremento 13 (`v1.3.0`): un estudiante en varias materias, contra un servidor real.

Corre sobre una copia migrada de una base de `v1.2.3` (con datos de una UAT anterior). Cubre H2 a H7 de
`quality/reports/uat/inc13/design.md`. Actúa con tokens firmados con la `SECRET_KEY` del entorno, que
tiene que ser la del servidor (base descartable).

Uso:  DATABASE_URL=<copia migrada> SECRET_KEY=... UAT_URL=http://localhost:8013 \
      UAT_ANTES=<ruta a antes_por_comision.txt> .venv/bin/python tests/uat/transversal/capa2_inc13.py
"""

from __future__ import annotations

import asyncio
import json
import os
import secrets
import sys
import time
from pathlib import Path
from uuid import UUID, uuid4

import httpx
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer

BASE = os.environ.get("UAT_URL", "http://localhost:8013").rstrip("/")
SALIDA = os.environ.get("UAT_SALIDA", "quality/reports/uat/inc13/capa2-inc13.json")
SUF = f"{int(time.time()) % 100000}"
RESULTADOS: list[dict] = []
EMISOR = PyJWTIssuer()


def verificar(id_: str, descripcion: str, ok: bool, detalle: str = "") -> None:
    """Registra y muestra un resultado."""
    RESULTADOS.append({"id": id_, "descripcion": descripcion, "ok": bool(ok), "detalle": detalle})
    print(("✅" if ok else "❌"), id_, descripcion, detalle if not ok else "")


def cabecera(usuario: UUID | str, rol: TipoPerfil) -> dict:
    """Cabecera de autorización firmada para una cuenta."""
    return {"Authorization": f"Bearer {EMISOR.emitir(UUID(str(usuario)), rol).token}"}


def clave() -> str:
    """Contraseña que cumple la política."""
    return "Aa1-" + secrets.token_urlsafe(10)


async def administrador() -> str:
    """Id de un administrador existente (la copia migrada ya trae uno)."""
    motor = create_async_engine(os.environ["DATABASE_URL"])
    async with motor.connect() as c:
        fila = (await c.execute(text("select id from administrador limit 1"))).first()
    await motor.dispose()
    return str(fila[0])


def main() -> int:
    """Corre todas las verificaciones; devuelve 0 si todas pasan."""
    c = httpx.Client(base_url=BASE + "/api", timeout=60)
    admin_id = asyncio.run(administrador())
    admin = cabecera(admin_id, TipoPerfil.ADMINISTRADOR)

    # H2: las rutas retiradas ya no existen ---------------------------------------------------
    com_falsa = str(uuid4())
    retiradas = [
        ("POST", f"/comisiones/{com_falsa}/invitaciones"),
        ("POST", f"/comisiones/{com_falsa}/invitaciones-grupales"),
        ("GET", f"/comisiones/{com_falsa}/invitaciones-grupales/ultima"),
        ("POST", f"/comisiones/{com_falsa}/invitaciones-grupales/{uuid4()}/revocar"),
        ("GET", "/identidad/invitaciones/abc"),
        ("POST", "/identidad/registro"),
    ]
    for metodo, ruta in retiradas:
        r = c.request(metodo, ruta, headers=admin, json={} if metodo == "POST" else None)
        verificar(
            "H2",
            f"{metodo} {ruta.split('/')[1]}/… retirada",
            r.status_code in (404, 405),
            str(r.status_code),
        )
    esquema = c.get("/openapi.json").json()["paths"]
    verificar(
        "H2",
        "OpenAPI sin rutas de invitación ni de registro con link",
        not [p for p in esquema if "invitaci" in p or p.endswith("/registro")],
    )

    # H3: datos migrados -----------------------------------------------------------------------
    antes = dict(f.split("|") for f in Path(os.environ["UAT_ANTES"]).read_text().split("\n") if f)
    difieren = []
    for comision, cantidad in antes.items():
        r = c.get(f"/comisiones/{comision}/estudiantes", headers=admin)
        if r.status_code != 200 or len(r.json()) != int(cantidad):
            difieren.append(
                (
                    comision[:8],
                    cantidad,
                    r.status_code,
                    len(r.json()) if r.status_code == 200 else "-",
                )
            )
    verificar(
        "H3",
        f"cada una de las {len(antes)} comisiones lista a los mismos estudiantes que antes",
        not difieren,
        str(difieren[:3]),
    )
    nombres = [
        e["nombre"]
        for e in c.get(
            f"/comisiones/{max(antes, key=lambda k: int(antes[k]))}/estudiantes", headers=admin
        ).json()
    ]
    verificar(
        "H3",
        "el listado de estudiantes sale ordenado por nombre",
        nombres == sorted(nombres, key=str.casefold) or nombres == sorted(nombres),
        f"{nombres[:3]}",
    )

    async def _uno(sql: str):
        motor = create_async_engine(os.environ["DATABASE_URL"])
        async with motor.connect() as cn:
            fila = (await cn.execute(text(sql))).first()
        await motor.dispose()
        return fila

    def uno(sql: str):
        return asyncio.run(_uno(sql))

    est = uno(
        "select e.id, i.comision_id from estudiante e join inscripcion i on i.estudiante_id = e.id order by e.id limit 1"
    )
    heredado = cabecera(est[0], TipoPerfil.ESTUDIANTE)
    r = c.get("/identidad/estudiante/comisiones", headers=heredado)
    cursando = r.json()["cursando"] if r.status_code == 200 else []
    verificar(
        "H3",
        "un estudiante migrado ve su comisión como «cursando»",
        r.status_code == 200 and any(x["id"] == str(est[1]) for x in cursando),
        str(r.status_code),
    )
    materia_h = uno(f"select materia_id from comision where id = '{est[1]}'")[0]
    r = c.get(
        "/actividades/mis-actividades", headers=heredado, params={"materia_id": str(materia_h)}
    )
    verificar(
        "H3",
        "un estudiante migrado abre «Mis actividades»",
        r.status_code == 200,
        str(r.status_code),
    )
    r = c.get("/identidad/estudiante/materias", headers=heredado)
    verificar(
        "H3",
        "un estudiante migrado ve sus materias",
        r.status_code == 200 and len(r.json()) >= 1,
        str(r.status_code),
    )

    # H4: un estudiante nuevo en dos materias ---------------------------------------------------
    def materia(nombre: str) -> str:
        r = c.post("/materias", json={"nombre": f"{nombre} {SUF}"}, headers=admin)
        return r.json()["id"]

    def comision(materia_id: str, horario: str) -> str:
        r = c.post(
            "/comisiones",
            json={"materia_id": materia_id, "horario": horario, "administrador_id": admin_id},
            headers=admin,
        )
        return r.json()["id"]

    m1, m2 = materia("UAT Materia A"), materia("UAT Materia B")
    a1, a2, b1 = comision(m1, "Lu 8-10"), comision(m1, "Ma 8-10"), comision(m2, "Mi 8-10")
    docente = c.post(
        "/usuarios",
        json={
            "nombre": "Docente UAT",
            "email": f"doc.{SUF}@example.com",
            "password": clave(),
            "perfil": "docente",
        },
        headers=admin,
    ).json()
    for com in (a1, a2, b1):
        c.post(f"/comisiones/{com}/docentes", json={"docente_id": docente["id"]}, headers=admin)
    doc = cabecera(docente["id"], TipoPerfil.DOCENTE)

    r = c.post(
        "/identidad/autoregistro/estudiante",
        json={"nombre": f"Zeta UAT {SUF}", "email": f"zeta.{SUF}@example.com", "password": clave()},
    )
    verificar(
        "H4",
        "el estudiante se autoregistra sin elegir materia",
        r.status_code == 201,
        str(r.status_code),
    )
    zeta = r.json()["id"]
    est_h = cabecera(zeta, TipoPerfil.ESTUDIANTE)
    r = c.get("/identidad/estudiante/comisiones", headers=est_h)
    abiertas = {x["id"] for x in r.json()["abiertas"]}
    verificar(
        "H4",
        "al entrar no cursa nada y se le ofrecen comisiones abiertas",
        r.json()["cursando"] == [] and {a1, a2, b1} <= abiertas,
    )
    r = c.post("/identidad/estudiante/inscripciones", json={"comision_id": a1}, headers=est_h)
    verificar("H4", "se anota en la materia A", r.status_code == 201, str(r.status_code))
    r = c.post("/identidad/estudiante/inscripciones", json={"comision_id": b1}, headers=est_h)
    verificar(
        "H4",
        "se anota también en la materia B (dos materias, una cuenta)",
        r.status_code == 201,
        str(r.status_code),
    )
    r = c.post("/identidad/estudiante/inscripciones", json={"comision_id": a2}, headers=est_h)
    verificar(
        "H4",
        "no puede anotarse en otra comisión abierta de la misma materia",
        r.status_code == 409,
        f"{r.status_code} {r.text[:80]}",
    )
    r = c.get("/identidad/estudiante/materias", headers=est_h)
    verificar(
        "H4",
        "«Mis materias» lista las dos",
        {x["id"] for x in r.json()} == {m1, m2},
        str(r.json())[:80],
    )
    r = c.post(
        "/identidad/estudiante/inscripciones/cambio", json={"comision_id": a2}, headers=est_h
    )
    verificar(
        "H4",
        "cambia de comisión dentro de la materia A",
        r.status_code == 200,
        f"{r.status_code} {r.text[:80]}",
    )
    r = c.delete(f"/identidad/estudiante/inscripciones/{b1}", headers=est_h)
    verificar("H4", "deja la materia B", r.status_code in (200, 204), str(r.status_code))
    r = c.get("/identidad/estudiante/comisiones", headers=est_h)
    cur = {x["id"] for x in r.json()["cursando"]}
    verificar(
        "H4",
        "después de dejarla ya no la cursa y la ve entre las anteriores",
        b1 not in cur and a2 in cur and bool(r.json()["anteriores"]),
        str(r.json())[:120],
    )
    r = c.post("/identidad/estudiante/inscripciones", json={"comision_id": b1}, headers=est_h)
    verificar("H4", "vuelve a anotarse en la B (recursa)", r.status_code == 201, str(r.status_code))

    # H5: el docente y el administrador -------------------------------------------------------
    r = c.get(f"/comisiones/{a2}/estudiantes", headers=doc)
    verificar(
        "H5",
        "el docente ve al estudiante en su comisión",
        r.status_code == 200 and any(x["id"] == zeta for x in r.json()),
        str(r.status_code),
    )
    r = c.delete(f"/comisiones/{a2}/estudiantes/{zeta}", headers=doc)
    verificar(
        "H5",
        "el docente da de baja al inscripto",
        r.status_code in (200, 204),
        f"{r.status_code} {r.text[:80]}",
    )
    r = c.get(f"/comisiones/{a2}/estudiantes", headers=doc)
    verificar("H5", "ya no figura en el listado", not any(x["id"] == zeta for x in r.json()))
    r = c.post(f"/cuentas/{zeta}/inscripciones", json={"comision_id": a1}, headers=admin)
    verificar(
        "H5",
        "el administrador lo inscribe desde su cuenta",
        r.status_code == 201,
        f"{r.status_code} {r.text[:80]}",
    )
    r = c.get(f"/cuentas/{zeta}/comisiones", headers=admin)
    verificar(
        "H5",
        "el administrador ve lo que cursa y sus cursadas anteriores",
        r.status_code == 200 and any(x["id"] == a1 for x in r.json()["cursando"]),
        str(r.status_code),
    )
    ajeno = cabecera(uuid4(), TipoPerfil.DOCENTE)
    r = c.delete(f"/comisiones/{a1}/estudiantes/{zeta}", headers=ajeno)
    verificar(
        "H5",
        "un docente ajeno a la comisión no puede dar de baja (403/401)",
        r.status_code in (401, 403),
        str(r.status_code),
    )

    # H6: reabrir con conflicto ------------------------------------------------------------
    r = c.post(f"/comisiones/{a1}/cerrar", headers=doc)
    verificar(
        "H6",
        "el docente cierra la comisión A1",
        r.status_code == 200,
        f"{r.status_code} {r.text[:80]}",
    )
    r = c.post("/identidad/estudiante/inscripciones", json={"comision_id": a2}, headers=est_h)
    verificar(
        "H6",
        "con A1 cerrada, el estudiante puede anotarse en A2",
        r.status_code == 201,
        f"{r.status_code} {r.text[:80]}",
    )
    r = c.post(f"/comisiones/{a1}/reabrir", headers=doc)
    verificar(
        "H6",
        "no se reabre una comisión que dejaría al estudiante en dos de la misma materia",
        r.status_code == 422,
        f"{r.status_code} {r.text[:120]}",
    )

    # H7: eliminar comisión y registro --------------------------------------------------------
    vacia = comision(m2, "Vi 8-10")
    r = c.delete(f"/comisiones/{vacia}", headers=admin)
    verificar(
        "H7",
        "una comisión sin inscriptos ni actividades se elimina",
        r.status_code in (200, 204),
        str(r.status_code),
    )
    r = c.delete(f"/comisiones/{b1}", headers=admin)
    verificar(
        "H7",
        "una comisión con inscriptos no se borra: se da de baja o se rechaza (no 500)",
        r.status_code < 500,
        str(r.status_code),
    )
    r = c.post(
        "/identidad/autoregistro/estudiante",
        json={"nombre": "Dup", "email": f"zeta.{SUF}@example.com", "password": clave()},
    )
    verificar(
        "H7",
        "el correo repetido se rechaza en el autoregistro",
        r.status_code in (409, 422),
        str(r.status_code),
    )

    Path(SALIDA).parent.mkdir(parents=True, exist_ok=True)
    Path(SALIDA).write_text(json.dumps(RESULTADOS, ensure_ascii=False, indent=1))
    malos = [x for x in RESULTADOS if not x["ok"]]
    print(f"\n{len(RESULTADOS) - len(malos)}/{len(RESULTADOS)} verificaciones")
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
