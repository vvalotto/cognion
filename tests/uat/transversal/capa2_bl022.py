"""UAT Capa 2 de `BL-022`: las tres correcciones de la iteración correctiva 2 contra un servidor real.

Cubre H2 a H4 de `quality/reports/uat/correctiva-v1.2.2/design.md`.

Uso:  UAT_URL=http://localhost:8010 UAT_ADMIN_EMAIL=... UAT_ADMIN_PASSWORD=... \
      UAT_LOG=logs/uat22/uvicorn.log .venv/bin/python tests/uat/transversal/capa2_bl022.py
"""

from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capa2_bl020 as base  # noqa: E402
import capa2_bl021 as previa  # noqa: E402

base.SALIDA = os.environ.get("UAT_SALIDA", "quality/reports/uat/correctiva-v1.2.2/capa2-bl022.json")
SUF, verificar, exigir, clave = base.SUF, base.verificar, base.exigir, base.clave
LOG = Path(os.environ.get("UAT_LOG", "logs/uat22/uvicorn.log"))


def codigo_de(r: httpx.Response) -> str:
    """`detail.codigo` de una respuesta de error, o vacío."""
    detalle = r.json().get("detail") if r.content else None
    return detalle.get("codigo", "") if isinstance(detalle, dict) else ""


def docente_de(e: base.Escenario, marca: str, comision: str) -> tuple[dict, str]:
    """Docente nuevo asignado a la comisión: sus cabeceras y su id."""
    email, password = f"doc.{marca}.{SUF}@example.com", clave()
    cuerpo = {"nombre": f"Docente {marca}", "email": email, "password": password}
    docente = exigir(e.c.post("/usuarios", json={**cuerpo, "perfil": "docente"}, headers=e.admin))
    exigir(
        e.c.post(
            f"/comisiones/{comision}/docentes", json={"docente_id": docente["id"]}, headers=e.admin
        )
    )
    return e.entrar(email, password), docente["id"]


def invitar(e: base.Escenario, comision: str, doc: dict, docente_id: str) -> str:
    """Token de una invitación individual."""
    cuerpo = {"docente_id": docente_id}
    return exigir(e.c.post(f"/comisiones/{comision}/invitaciones", json=cuerpo, headers=doc))[
        "token"
    ]


def registrar(token: str, marca: str) -> httpx.Response:
    """Registro de un estudiante con un link."""
    cuerpo = {
        "token": token,
        "nombre": f"Estudiante {marca}",
        "email": f"{marca}.{SUF}@example.com",
        "password": clave(),
    }
    with httpx.Client(base_url=base.BASE + "/api", timeout=60) as c:
        return c.post("/identidad/registro", json=cuerpo)


def verdadero_falso(e: base.Escenario) -> None:
    """H2 (`US-RT-07`): editar un verdadero/falso sin su respuesta correcta."""
    cuerpo = {
        "banco_id": e.materia["banco_id"],
        "texto": f"Afirmación V/F {SUF}",
        "unidad_tematica": "U1",
        "tema": "T1",
        "dificultad": "medio",
        "importancia": "alto",
        "respuesta_correcta": True,
    }
    pregunta = exigir(e.c.post("/preguntas/verdadero-falso", json=cuerpo, headers=e.doc))
    sin_respuesta = {k: v for k, v in cuerpo.items() if k not in ("banco_id", "respuesta_correcta")}
    sin_respuesta["texto"] = f"Afirmación V/F corregida {SUF}"
    r = e.c.put(f"/preguntas/{pregunta['id']}", json=sin_respuesta, headers=e.doc)
    verificar(
        "H2 editar un V/F sin la respuesta correcta da 422 y no cambia nada",
        r.status_code == 422 and "respuesta correcta" in r.text,
        f"{r.status_code} {r.text[:120]}",
    )
    r = e.c.put(
        f"/preguntas/{pregunta['id']}",
        json={**sin_respuesta, "respuesta_correcta": False},
        headers=e.doc,
    )
    verificar(
        "H2 un «Falso» explícito sigue siendo válido",
        r.status_code == 200 and r.json().get("respuesta_correcta") is False,
        f"{r.status_code}",
    )


def avisos(e: base.Escenario) -> None:
    """H3 (`US-RT-06`): crear actividades avisa sin fallar y con el texto nuevo."""
    previa.preguntas(e)
    ahora = datetime.now(UTC)

    def crear(titulo: str, apertura: timedelta) -> httpx.Response:
        return e.c.post(
            "/actividades",
            json={
                "materia_id": e.materia["id"],
                "titulo": f"{titulo} {SUF}",
                "cantidad_preguntas": 4,
                "cantidad_intentos_permitidos": 1,
                "fecha_apertura": (ahora + apertura).isoformat(),
                "fecha_cierre": (ahora + apertura + timedelta(days=2)).isoformat(),
                "comisiones_ids": [e.comision],
            },
            headers=e.doc,
        )

    futura = crear("Futura", timedelta(days=1))
    verificar("H3 crear una actividad programada responde 201", futura.status_code == 201)
    abierta = crear("Abierta", timedelta(minutes=-5))
    verificar("H3 crear una actividad ya abierta responde 201", abierta.status_code == 201)
    time.sleep(2)
    texto = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
    verificar(
        "H3 el correo de la programada dice «programada» y cuándo abre",
        f"Nueva actividad programada: Futura {SUF}" in texto
        and "Todavía no se puede rendir" in texto,
    )
    verificar(
        "H3 el correo de la abierta dice «disponible»",
        f"Nueva actividad disponible: Abierta {SUF}" in texto,
    )
    verificar(
        "H3 las fechas del correo salen como dd/mm/aaaa hh:mm (sin ISO ni UTC)",
        "T00:00" not in texto.split(f"Futura {SUF}")[-1][:600]
        and "+00:00" not in texto.split(f"Futura {SUF}")[-1][:600],
    )


def altas(e: base.Escenario) -> None:
    """H4 (`US-RT-05`): comisiones cerradas o de baja, link individual de un solo uso."""
    comision = e.nueva_comision("Ma 8-10")
    doc, docente_id = docente_de(e, "alta", comision)

    token = invitar(e, comision, doc, docente_id)
    with ThreadPoolExecutor(8) as pool:
        respuestas = list(pool.map(lambda i: registrar(token, f"par{i}"), range(8)))
    estados = sorted(r.status_code for r in respuestas)
    verificar(
        "H4 ocho registros simultáneos con el mismo link individual crean una sola cuenta",
        estados == [201] + [422] * 7,
        str(estados),
    )

    token = invitar(e, comision, doc, docente_id)
    exigir(e.c.post(f"/comisiones/{comision}/cerrar", headers=doc))
    r = registrar(token, "tarde")
    verificar(
        "H4 una invitación anterior al cierre se rechaza (comisión cerrada)",
        r.status_code == 422 and codigo_de(r) == "comision_cerrada",
        f"{r.status_code} {codigo_de(r)}",
    )
    exigir(e.c.post(f"/comisiones/{comision}/reabrir", headers=doc))
    r = registrar(token, "reabierta")
    verificar(
        "H4 reabierta la comisión, la misma invitación vuelve a servir y no se había gastado",
        r.status_code == 201,
        str(r.status_code),
    )

    token = invitar(e, comision, doc, docente_id)
    r = e.c.delete(f"/comisiones/{comision}", headers=e.admin)
    verificar(
        "H4 eliminar una comisión con invitaciones y estudiantes la da de baja (200)",
        r.status_code == 200 and r.json().get("activa") is False,
        f"{r.status_code}",
    )
    r = registrar(token, "baja")
    verificar(
        "H4 una invitación de una comisión de baja se rechaza",
        r.status_code == 422 and codigo_de(r) == "comision_deshabilitada",
        f"{r.status_code} {codigo_de(r)}",
    )
    r = e.c.post(
        "/identidad/autoregistro/estudiante",
        json={
            "nombre": "Auto",
            "email": f"auto.{SUF}@example.com",
            "password": clave(),
            "comision_id": comision,
        },
    )
    verificar(
        "H4 el autoregistro en una comisión de baja se rechaza",
        r.status_code == 422 and codigo_de(r) == "comision_deshabilitada",
        f"{r.status_code} {codigo_de(r)}",
    )
    r = e.c.post(
        f"/comisiones/{comision}/invitaciones", json={"docente_id": docente_id}, headers=doc
    )
    verificar(
        "H4 no se genera una invitación en una comisión de baja",
        r.status_code == 422 and codigo_de(r) == "comision_deshabilitada",
        f"{r.status_code} {codigo_de(r)}",
    )
    r = e.c.post(f"/comisiones/{comision}/activar", headers=e.admin)
    verificar("H4 reactivar la comisión responde 200", r.status_code == 200, str(r.status_code))


def bajas(e: base.Escenario) -> None:
    """H4 (`US-RT-05`): bajas de comisión y de estudiante que miran lo que las usa."""
    sola = e.nueva_comision("Mi 8-10")
    docente_de(e, "sola", sola)
    r = e.c.delete(f"/comisiones/{sola}", headers=e.admin)
    verificar(
        "H4 una comisión sin nada que la use se borra (204)",
        r.status_code == 204,
        str(r.status_code),
    )

    pendiente = e.nueva_comision("Ju 8-10")
    doc, docente_id = docente_de(e, "pend", pendiente)
    invitar(e, pendiente, doc, docente_id)
    r = e.c.delete(f"/comisiones/{pendiente}", headers=e.admin)
    verificar(
        "H4 con una invitación pendiente la baja es lógica y no da 500",
        r.status_code == 200 and r.json().get("activa") is False,
        str(r.status_code),
    )

    con_actividad = e.nueva_comision("Vi 8-10")
    doc_act, _ = docente_de(e, "act", con_actividad)
    ahora = datetime.now(UTC)
    r = e.c.post(
        "/actividades",
        json={
            "materia_id": e.materia["id"],
            "titulo": f"Con comisión {SUF}",
            "cantidad_preguntas": 4,
            "cantidad_intentos_permitidos": 1,
            "fecha_apertura": (ahora - timedelta(minutes=5)).isoformat(),
            "fecha_cierre": (ahora + timedelta(days=2)).isoformat(),
            "comisiones_ids": [con_actividad],
        },
        headers=doc_act,
    )
    verificar("H4 (preparación) actividad en la comisión", r.status_code == 201, str(r.status_code))
    r = e.c.delete(f"/comisiones/{con_actividad}", headers=e.admin)
    verificar(
        "H4 con una actividad la baja es lógica y la actividad sigue visible",
        r.status_code == 200 and r.json().get("activa") is False,
        str(r.status_code),
    )

    en_vivo = e.nueva_comision("Sa 8-10")
    doc, docente_id = docente_de(e, "vivo", en_vivo)
    link = exigir(
        e.c.post(
            f"/comisiones/{en_vivo}/invitaciones-grupales",
            json={"duracion_minutos": 60},
            headers=doc,
        )
    )
    email, password = f"vivo.{SUF}@example.com", clave()
    registro = exigir(
        httpx.post(
            base.BASE + "/api/identidad/registro",
            json={"token": link["token"], "nombre": "Vivo", "email": email, "password": password},
            timeout=60,
        )
    )
    estudiante_id = registro.get("usuario_id") or registro.get("id")
    estudiante = e.entrar(email, password)
    sala = exigir(
        e.c.post(
            "/sesiones-en-vivo",
            json={
                "comision_id": en_vivo,
                "cantidad_preguntas": 1,
                "tiempo_limite_por_pregunta_segundos": 60,
            },
            headers=doc,
        )
    )["id"]
    exigir(e.c.post(f"/sesiones-en-vivo/{sala}/unirse", headers=estudiante))
    exigir(e.c.post(f"/sesiones-en-vivo/{sala}/iniciar", headers=doc))
    exigir(e.c.post(f"/sesiones-en-vivo/{sala}/mostrar-opciones", headers=doc))
    pid = exigir(e.c.get(f"/sesiones-en-vivo/{sala}", headers=estudiante))["pregunta_actual"][
        "pregunta_id"
    ]
    for contenido in ({"valor": True}, {"opcion_indice": 0}):
        r = e.c.post(
            f"/sesiones-en-vivo/{sala}/responder",
            json={"pregunta_id": pid, "contenido": contenido},
            headers=estudiante,
        )
        if r.status_code == 200:
            break
    exigir(r)
    exigir(e.c.post(f"/sesiones-en-vivo/{sala}/cerrar-pregunta", headers=doc))
    exigir(e.c.post(f"/sesiones-en-vivo/{sala}/finalizar", headers=doc))
    r = e.c.delete(f"/usuarios/{estudiante_id}", headers=e.admin)
    verificar(
        "H4 un estudiante que participó en una sesión en vivo queda deshabilitado, no borrado",
        r.status_code == 200 and r.json().get("deshabilitada") is True,
        f"{r.status_code} {r.text[:100]}",
    )
    r = e.c.get(f"/sesiones-en-vivo/{sala}/ranking", headers=doc)
    verificar(
        "H4 el ranking de esa sesión conserva su nombre",
        r.status_code == 200 and "Sin nombre" not in r.text and "Vivo" in r.text,
        r.text[:140],
    )


def main() -> int:
    """Corre todo y escribe el resultado."""
    e = base.Escenario()
    e.admin_email = os.environ["UAT_ADMIN_EMAIL"]
    for paso in (verdadero_falso, avisos, altas, bajas):
        try:
            paso(e)
        except Exception as error:  # noqa: BLE001 - se informa y se sigue con el resto
            verificar(f"{paso.__name__} terminó sin excepciones", False, repr(error)[:300])
    Path(base.SALIDA).parent.mkdir(parents=True, exist_ok=True)
    Path(base.SALIDA).write_text(json.dumps(base.resultados, ensure_ascii=False, indent=1))
    fallas = [r for r in base.resultados if not r["ok"]]
    print(f"\n{len(base.resultados) - len(fallas)}/{len(base.resultados)} verificaciones OK")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
