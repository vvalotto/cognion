"""UAT Capa 2 de `BL-021`: las cuatro correcciones de la revisión técnica contra un servidor real.

Cubre H2 a H5 de `quality/reports/uat/correctiva-v1.2.1/design.md`.

Uso:  UAT_URL=http://localhost:8010 UAT_ADMIN_EMAIL=... UAT_ADMIN_PASSWORD=... \
      .venv/bin/python tests/uat/transversal/capa2_bl021.py
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capa2_bl020 as base  # noqa: E402

base.SALIDA = os.environ.get("UAT_SALIDA", "quality/reports/uat/correctiva-v1.2.1/capa2-bl021.json")
SUF, verificar, codigo, exigir, clave = (
    base.SUF,
    base.verificar,
    base.codigo,
    base.exigir,
    base.clave,
)


def preguntas(e: base.Escenario, cantidad: int = 4) -> list[dict]:
    """Carga `cantidad` preguntas de opción múltiple en U1/T1 y las devuelve."""
    cargadas = []
    for i in range(cantidad):
        cargadas.append(
            exigir(
                e.c.post(
                    "/preguntas/opcion-multiple",
                    json={
                        "banco_id": e.materia["banco_id"],
                        "texto": f"¿Capital {i} {SUF}?",
                        "unidad_tematica": "U1",
                        "tema": "T1",
                        "dificultad": "medio",
                        "importancia": "alto",
                        "opciones": [
                            {"texto": "París", "es_correcta": True},
                            {"texto": "Roma", "es_correcta": False},
                        ],
                    },
                    headers=e.doc,
                )
            )
        )
    return cargadas


def pregunta_en_uso(e: base.Escenario) -> None:
    """H2 (`US-RT-01`): editar o dar de baja una pregunta que una actividad usa."""
    cargadas = preguntas(e)
    actividad = exigir(e.actividad("Con preguntas"))["id"]
    ev = exigir(
        e.c.post("/evaluaciones", json={"actividad_id": actividad}, headers=e.estudiantes[0])
    )
    exigir(
        e.c.post(
            f"/evaluaciones/{ev['id']}/respuestas",
            json={
                "pregunta_id": ev["preguntas_asignadas"][0]["pregunta_id"],
                "contenido": {"opcion_indice": 0},
            },
            headers=e.estudiantes[0],
        )
    )
    original = cargadas[0]
    cuerpo = {
        "texto": f"¿Capital 0 corregida {SUF}?",
        "unidad_tematica": "U1",
        "tema": "T1",
        "dificultad": "medio",
        "importancia": "alto",
        "opciones": [
            {"texto": "París", "es_correcta": True},
            {"texto": "Roma", "es_correcta": False},
        ],
    }
    r = e.c.put(f"/preguntas/{original['id']}", json=cuerpo, headers=e.doc)
    nueva = r.json()
    verificar(
        "H2 editar crea una versión nueva con otro id",
        r.status_code == 200 and nueva.get("id") != original["id"],
        f"{r.status_code}",
    )
    r = e.c.put(f"/preguntas/{nueva['id']}", json=cuerpo, headers=e.doc)
    verificar(
        "H2 guardar sin cambios no crea otra versión",
        r.status_code == 200 and r.json().get("id") == nueva["id"],
        str(r.status_code),
    )
    exigir(e.c.post(f"/evaluaciones/{ev['id']}/finalizar", headers=e.estudiantes[0]))
    revision = e.c.get(f"/evaluaciones/{ev['id']}/revision", headers=e.estudiantes[0])
    verificar(
        "H2 la revisión del estudiante conserva el enunciado que vio",
        revision.status_code == 200 and f"Capital 0 {SUF}" in revision.text,
        str(revision.status_code),
    )
    en_uso = cargadas[1]
    r = e.c.delete(f"/preguntas/{en_uso['id']}", headers=e.doc)
    verificar(
        "H2 la baja que deja a la actividad sin preguntas se rechaza con 409",
        r.status_code == 409,
        f"{r.status_code} {r.text[:140]}",
    )
    solo_texto = {**cuerpo, "texto": f"¿Capital 3 reescrita {SUF}?"}
    r = e.c.put(f"/preguntas/{cargadas[3]['id']}", json=solo_texto, headers=e.doc)
    verificar(
        "H2 cambiar solo el texto con el conjunto justo crea la versión nueva",
        r.status_code == 200 and r.json().get("id") != cargadas[3]["id"],
        str(r.status_code),
    )


def quien_rinde(e: base.Escenario) -> None:
    """H3 (`US-RT-02`): una actividad la rinden solo los estudiantes de sus comisiones."""
    preguntas(e)
    ahora = datetime.now(UTC)
    cuerpo = {
        "materia_id": e.materia["id"],
        "titulo": f"Sin comisiones {SUF}",
        "cantidad_preguntas": 4,
        "cantidad_intentos_permitidos": 1,
        "fecha_apertura": (ahora - timedelta(minutes=5)).isoformat(),
        "fecha_cierre": (ahora + timedelta(days=2)).isoformat(),
        "comisiones_ids": [],
    }
    codigo(
        "H3 crear sin comisiones se rechaza",
        e.c.post("/actividades", json=cuerpo, headers=e.doc),
        422,
    )
    otra = e.nueva_comision("Ma 14-16")
    ajeno = e.nuevo_docente("segunda", otra)
    actividad = exigir(e.actividad("Solo comisión 1"))["id"]
    inv = exigir(
        e.c.post(
            f"/comisiones/{otra}/invitaciones-grupales",
            json={"duracion_minutos": 60},
            headers=ajeno,
        )
    )
    email, password = f"est.otra.{SUF}@example.com", clave()
    exigir(
        e.c.post(
            "/identidad/registro",
            json={
                "token": inv["token"],
                "nombre": "Estudiante de otra comisión",
                "email": email,
                "password": password,
            },
        )
    )
    fuera = e.entrar(email, password)
    r = e.c.post("/evaluaciones", json={"actividad_id": actividad}, headers=fuera)
    verificar(
        "H3 un estudiante de otra comisión no inicia",
        r.status_code in (403, 404),
        str(r.status_code),
    )
    r = e.c.post("/evaluaciones", json={"actividad_id": actividad}, headers=e.estudiantes[2])
    verificar(
        "H3 un estudiante de la comisión inicia", r.status_code in (200, 201), str(r.status_code)
    )


def cierre_y_nota(e: base.Escenario) -> None:
    """H4 (`US-RT-03`): cierre de actividad repetible y cierre de comisión con actividades sin terminar."""
    comision = e.nueva_comision("Mi 10-12")
    doc = e.nuevo_docente("cierre", comision)
    ahora = datetime.now(UTC)

    def actividad(titulo: str) -> str:
        return exigir(
            e.c.post(
                "/actividades",
                json={
                    "materia_id": e.materia["id"],
                    "titulo": f"{titulo} {SUF}",
                    "cantidad_preguntas": 2,
                    "cantidad_intentos_permitidos": 1,
                    "fecha_apertura": (ahora - timedelta(minutes=5)).isoformat(),
                    "fecha_cierre": (ahora + timedelta(days=2)).isoformat(),
                    "comisiones_ids": [comision],
                },
                headers=doc,
            )
        )["id"]

    primera, abierta = actividad("Para cerrar"), actividad("Sigue abierta")
    codigo("H4 cerrar la actividad", e.c.post(f"/actividades/{primera}/cerrar", headers=doc), 200)
    codigo(
        "H4 repetir el cierre responde bien",
        e.c.post(f"/actividades/{primera}/cerrar", headers=doc),
        200,
    )
    r = e.c.post(f"/comisiones/{comision}/cerrar", headers=doc)
    verificar(
        "H4 no se cierra la comisión con una actividad abierta (422 que la cuenta)",
        r.status_code == 422 and "1 actividades abiertas" in r.text,
        f"{r.status_code} {r.text[:200]}",
    )
    codigo(
        "H4 se cierra la actividad pendiente",
        e.c.post(f"/actividades/{abierta}/cerrar", headers=doc),
        200,
    )
    codigo(
        "H4 ahora se cierra la comisión",
        e.c.post(f"/comisiones/{comision}/cerrar", headers=doc),
        200,
    )
    codigo("H4 y se reabre", e.c.post(f"/comisiones/{comision}/reabrir", headers=doc), 200)


def rafaga(e: base.Escenario) -> None:
    """H5 (`US-RT-04`): ráfaga de ingresos erróneos, contraseña larga y correo."""
    email, password = f"doc.rafaga.{SUF}@example.com", clave()
    exigir(
        e.c.post(
            "/usuarios",
            json={
                "nombre": "Docente ráfaga",
                "email": email,
                "password": password,
                "perfil": "docente",
            },
            headers=e.admin,
        )
    )

    def mal(_: int) -> int:
        with httpx.Client(base_url=base.BASE + "/api", timeout=60) as c:
            return c.post(
                "/identidad/login", json={"email": email, "password": "incorrecta"}
            ).status_code

    with ThreadPoolExecutor(30) as pool:
        codigos = list(pool.map(mal, range(30)))
    r = httpx.post(
        base.BASE + "/api/identidad/login", json={"email": email, "password": password}, timeout=60
    )
    verificar(
        "H5 tras 30 intentos erróneos simultáneos la clave correcta se rechaza (cuenta bloqueada)",
        r.status_code == 403,
        f"{r.status_code}; respuestas de la ráfaga: {sorted(set(codigos))}",
    )
    larga = "Aa1!" + "x" * 80
    r = e.c.post(
        "/usuarios",
        json={
            "nombre": "Larga",
            "email": f"larga.{SUF}@example.com",
            "password": larga,
            "perfil": "docente",
        },
        headers=e.admin,
    )
    verificar(
        "H5 una contraseña de más de 72 bytes da 422 con el máximo",
        r.status_code == 422 and "72" in r.text,
        str(r.status_code),
    )
    r = e.c.post("/identidad/login", json={"email": e.admin_email, "password": larga})
    verificar(
        "H5 ingresar con una contraseña larga da 401 y no 500",
        r.status_code == 401,
        str(r.status_code),
    )
    nuevo = f"Mayus.{SUF}@Example.com"
    exigir(
        e.c.post(
            "/usuarios",
            json={
                "nombre": "Mayúsculas",
                "email": nuevo,
                "password": password,
                "perfil": "docente",
            },
            headers=e.admin,
        )
    )
    r = e.c.post("/identidad/login", json={"email": nuevo.upper(), "password": password})
    verificar(
        "H5 el correo no distingue mayúsculas al ingresar", r.status_code == 200, str(r.status_code)
    )
    r = e.c.post(
        "/usuarios",
        json={
            "nombre": "Repetida",
            "email": nuevo.lower(),
            "password": password,
            "perfil": "docente",
        },
        headers=e.admin,
    )
    verificar(
        "H5 el mismo correo en otra escritura es 409", r.status_code == 409, str(r.status_code)
    )
    r = e.c.post(
        "/usuarios",
        json={
            "nombre": "Sin arroba",
            "email": "ana.x.com",
            "password": password,
            "perfil": "docente",
        },
        headers=e.admin,
    )
    verificar("H5 un correo sin arroba da 422", r.status_code == 422, str(r.status_code))


def main() -> int:
    """Corre todo y escribe el resultado."""
    base.PDF.mkdir(parents=True, exist_ok=True)
    e = base.Escenario()
    e.admin_email = os.environ["UAT_ADMIN_EMAIL"]
    for paso in (pregunta_en_uso, quien_rinde, cierre_y_nota, rafaga):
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
