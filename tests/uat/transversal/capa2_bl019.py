"""UAT Capa 2 de `BL-019`: respuestas mal formadas, rutas no publicadas y conexiones entre contextos.

Cubre H2 a H4 de `quality/reports/uat/inc12/bl019/design.md` contra un servidor real y base descartable.

Uso:  UAT_URL=http://localhost:8010 UAT_ADMIN_EMAIL=... UAT_ADMIN_PASSWORD=... UAT_LOG=... \
      .venv/bin/python tests/uat/transversal/capa2_bl019.py
"""

from __future__ import annotations

import json
import os
import secrets
import sys
import time
from datetime import UTC, datetime, timedelta

import httpx

BASE = os.environ.get("UAT_URL", "http://localhost:8010").rstrip("/")
LOG = os.environ.get("UAT_LOG", "")
SALIDA = os.environ.get("UAT_SALIDA", "quality/reports/uat/inc12/bl019/capa2-bl019.json")
SUF = secrets.token_hex(3)
resultados: list[dict] = []


def verificar(nombre: str, ok: bool, detalle: str = "") -> None:
    """Registra y muestra un resultado."""
    resultados.append({"verificacion": nombre, "ok": bool(ok), "detalle": detalle})
    print(f"{'OK  ' if ok else 'FALLA'} {nombre} {detalle}")


def exigir(r: httpx.Response) -> dict:
    """Cuerpo de una respuesta de preparación; corta si falló."""
    if r.status_code >= 300:
        raise RuntimeError(f"{r.request.method} {r.request.url.path} -> {r.status_code} {r.text}")
    return r.json() if r.content else {}


def clave() -> str:
    """Contraseña de prueba válida."""
    return f"Uat{secrets.token_hex(5)}!Aa1"


def main() -> int:
    """Corre H2 a H4; devuelve 0 si todo pasó."""
    c = httpx.Client(base_url=BASE + "/api", timeout=60)

    def entrar(email: str, password: str) -> dict:
        cuerpo = exigir(c.post("/identidad/login", json={"email": email, "password": password}))
        return {"Authorization": f"Bearer {cuerpo['access_token']}"}

    admin = entrar(os.environ["UAT_ADMIN_EMAIL"], os.environ["UAT_ADMIN_PASSWORD"])

    # --- H3: rutas y cabecera -------------------------------------------------------------------
    for ruta, esperado in (
        ("/docs", 404),
        ("/redoc", 404),
        ("/docs/oauth2-redirect", 404),
        ("/health", 200),
        ("/openapi.json", 200),
    ):
        r = c.get(ruta)
        verificar(f"H3 /api{ruta} -> {esperado}", r.status_code == esperado, str(r.status_code))
    for ruta in ("/", "/login", "/api/health"):
        r = httpx.get(BASE + ruta)
        verificar(f"H3 Content-Security-Policy en {ruta}", "content-security-policy" in r.headers)

    # --- Preparación ----------------------------------------------------------------------------
    cuentas = exigir(c.get("/usuarios", headers=admin, params={"rol": "administrador"}))
    admin_id = (cuentas["cuentas"] if isinstance(cuentas, dict) else cuentas)[0]["id"]
    nombre_materia = f"Materia H {SUF}"
    materia = exigir(c.post("/materias", json={"nombre": nombre_materia}, headers=admin))
    comision = exigir(
        c.post(
            "/comisiones",
            json={"materia_id": materia["id"], "horario": "Ju 8-10", "administrador_id": admin_id},
            headers=admin,
        )
    )["id"]
    clave_doc, mail_doc = clave(), f"doc.h.{SUF}@example.com"
    docente = exigir(
        c.post(
            "/usuarios",
            json={
                "nombre": "Docente H",
                "email": mail_doc,
                "password": clave_doc,
                "perfil": "docente",
            },
            headers=admin,
        )
    )
    exigir(
        c.post(
            f"/comisiones/{comision}/docentes", json={"docente_id": docente["id"]}, headers=admin
        )
    )
    doc = entrar(mail_doc, clave_doc)
    comunes = {
        "banco_id": materia["banco_id"],
        "unidad_tematica": "U1",
        "tema": "T1",
        "dificultad": "medio",
        "importancia": "alto",
    }
    for i in range(3):
        exigir(
            c.post(
                "/preguntas/opcion-multiple",
                json={
                    **comunes,
                    "texto": f"OM {i} {SUF}",
                    "opciones": [
                        {"texto": "A", "es_correcta": True},
                        {"texto": "B", "es_correcta": False},
                    ],
                },
                headers=doc,
            )
        )
    invitacion = exigir(
        c.post(
            f"/comisiones/{comision}/invitaciones-grupales",
            json={"duracion_minutos": 60},
            headers=doc,
        )
    )
    estudiantes = []
    for i in range(3):
        mail, pwd = f"est{i}.h.{SUF}@example.com", clave()
        exigir(
            c.post(
                "/identidad/registro",
                json={
                    "token": invitacion["token"],
                    "nombre": f"Est H{i}",
                    "email": mail,
                    "password": pwd,
                },
            )
        )
        lista = exigir(c.get("/usuarios", headers=admin, params={"busqueda": mail}))["cuentas"]
        estudiantes.append(
            {
                "id": next(u["id"] for u in lista if u["email"] == mail),
                "auth": entrar(mail, pwd),
                "email": mail,
            }
        )

    # --- H4: nombres de materia y aviso por correo ----------------------------------------------
    detalle = exigir(c.get(f"/comisiones/{comision}", headers=admin))
    mias = exigir(c.get("/identidad/estudiante/materias", headers=estudiantes[0]["auth"]))
    verificar(
        "H4 el estudiante ve el nombre de su materia (Identidad -> Banco)",
        nombre_materia in json.dumps(mias, ensure_ascii=False),
        json.dumps(mias)[:120],
    )
    verificar("H4 detalle de comisión responde", detalle.get("id") == comision)

    desde = os.path.getsize(LOG) if LOG else 0
    ahora = datetime.now(UTC)
    actividad = exigir(
        c.post(
            "/actividades",
            json={
                "materia_id": materia["id"],
                "titulo": f"Actividad H {SUF}",
                "cantidad_preguntas": 3,
                "cantidad_intentos_permitidos": 1,
                "fecha_apertura": (ahora - timedelta(minutes=5)).isoformat(),
                "fecha_cierre": (ahora + timedelta(days=2)).isoformat(),
                "comisiones_ids": [comision],
            },
            headers=doc,
        )
    )
    time.sleep(3)
    if LOG:
        with open(LOG, encoding="utf-8", errors="replace") as f:
            f.seek(desde)
            nuevo = f.read()
        avisados = sum(1 for e in estudiantes if e["email"] in nuevo)
        verificar(
            "H4 publicar avisa a la comisión (Notificaciones -> Identidad)",
            avisados == len(estudiantes),
            f"{avisados}/{len(estudiantes)} en el log",
        )

    # --- H2: período abierto --------------------------------------------------------------------
    quien = estudiantes[0]["auth"]
    evaluacion = exigir(
        c.post("/evaluaciones", json={"actividad_id": actividad["id"]}, headers=quien)
    )
    pregunta = evaluacion["preguntas_asignadas"][0]["pregunta_id"]
    ruta = f"/evaluaciones/{evaluacion['id']}/respuestas"
    malas = {
        "índice 1000": {"opcion_indice": 1000},
        "índice de 51 cifras": {"opcion_indice": 10**50},
        "índice negativo": {"opcion_indice": -1},
        "clave de más": {"opcion_indice": 0, "extra": 1},
        "tipo equivocado": {"valor": True},
        "texto en vez de entero": {"opcion_indice": "0"},
        "vacío": {},
    }
    for nombre, contenido in malas.items():
        r = c.post(ruta, json={"pregunta_id": pregunta, "contenido": contenido}, headers=quien)
        verificar(
            f"H2 período abierto, {nombre} -> 422",
            r.status_code == 422 and isinstance(r.json().get("detail"), str),
            f"{r.status_code}",
        )
    r = c.post(
        ruta, json={"pregunta_id": pregunta, "contenido": {"opcion_indice": 999}}, headers=quien
    )
    verificar(
        "H2 tras los 422 la pregunta sigue disponible y el índice 999 se registra",
        r.status_code == 201,
        str(r.status_code),
    )

    # --- H2: sesión en vivo ---------------------------------------------------------------------
    sid = exigir(
        c.post(
            "/sesiones-en-vivo",
            json={
                "comision_id": comision,
                "cantidad_preguntas": 1,
                "tiempo_limite_por_pregunta_segundos": 90,
            },
            headers=doc,
        )
    )["id"]
    vivo = estudiantes[1]["auth"]
    exigir(c.post(f"/sesiones-en-vivo/{sid}/unirse", headers=vivo))
    exigir(c.post(f"/sesiones-en-vivo/{sid}/iniciar", headers=doc))
    exigir(c.post(f"/sesiones-en-vivo/{sid}/mostrar-opciones", headers=doc))
    estado = exigir(c.get(f"/sesiones-en-vivo/{sid}", headers=vivo))
    pid = estado["pregunta_actual"]["pregunta_id"]
    for nombre, contenido in malas.items():
        r = c.post(
            f"/sesiones-en-vivo/{sid}/responder",
            json={"pregunta_id": pid, "contenido": contenido},
            headers=vivo,
        )
        verificar(f"H2 en vivo, {nombre} -> 422", r.status_code == 422, str(r.status_code))
    r = c.post(
        f"/sesiones-en-vivo/{sid}/responder",
        json={"pregunta_id": pid, "contenido": {"opcion_indice": 0}},
        headers=vivo,
    )
    verificar(
        "H2 en vivo, tras los 422 la respuesta válida entra",
        r.status_code == 200,
        str(r.status_code),
    )
    exigir(c.post(f"/sesiones-en-vivo/{sid}/cerrar-pregunta", headers=doc))
    exigir(c.post(f"/sesiones-en-vivo/{sid}/finalizar", headers=doc))

    # --- H4: eliminar cuentas (Identidad -> Actividad Evaluativa) -------------------------------
    r = c.delete(f"/usuarios/{estudiantes[0]['id']}", headers=admin)
    despues = c.get(f"/usuarios/{estudiantes[0]['id']}", headers=admin)
    verificar(
        "H4 eliminar un estudiante con evaluaciones lo deshabilita y lo conserva",
        r.status_code < 300 and despues.status_code == 200,
        f"{r.status_code} {despues.status_code}",
    )
    r = c.delete(f"/usuarios/{estudiantes[2]['id']}", headers=admin)
    despues = c.get(f"/usuarios/{estudiantes[2]['id']}", headers=admin)
    verificar(
        "H4 eliminar un estudiante sin evaluaciones lo borra",
        r.status_code < 300 and despues.status_code == 404,
        f"{r.status_code} {despues.status_code}",
    )

    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=1)
    fallas = [x for x in resultados if not x["ok"]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} comprobaciones OK")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
