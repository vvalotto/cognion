"""UAT Capa 2 de `BL-020`: las cuatro mejoras funcionales contra un servidor real y base descartable.

Cubre H2 a H6 de `quality/reports/uat/mejoras-v1.2.0/design.md`. Los dos PDF quedan en `UAT_PDF` para
revisarlos a la vista.

Uso:  UAT_URL=http://localhost:8010 UAT_ADMIN_EMAIL=... UAT_ADMIN_PASSWORD=... \
      .venv/bin/python tests/uat/transversal/capa2_bl020.py
"""

from __future__ import annotations

import json
import os
import secrets
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

BASE = os.environ.get("UAT_URL", "http://localhost:8010").rstrip("/")
SALIDA = os.environ.get("UAT_SALIDA", "quality/reports/uat/mejoras-v1.2.0/capa2-bl020.json")
PDF = Path(os.environ.get("UAT_PDF", "logs/uat20/pdf"))
SUF = secrets.token_hex(3)
resultados: list[dict] = []


def verificar(nombre: str, ok: bool, detalle: str = "") -> None:
    """Registra y muestra un resultado."""
    resultados.append({"verificacion": nombre, "ok": bool(ok), "detalle": detalle})
    print(f"{'OK  ' if ok else 'FALLA'} {nombre} {detalle}")


def codigo(nombre: str, r: httpx.Response, *esperados: int) -> None:
    """Verifica el código de una respuesta."""
    detalle = str(r.status_code)
    if r.status_code not in esperados:
        detalle += f" {r.text[:200]}"
    verificar(nombre, r.status_code in esperados, detalle)


def exigir(r: httpx.Response) -> dict:
    """Cuerpo de una respuesta de preparación; corta si falló."""
    if r.status_code >= 300:
        raise RuntimeError(f"{r.request.method} {r.request.url.path} -> {r.status_code} {r.text}")
    return r.json() if r.content else {}


def clave() -> str:
    """Contraseña de prueba válida."""
    return f"Uat{secrets.token_hex(5)}!Aa1"


def pregunta(i: int, correcta: bool = True) -> dict:
    """Pregunta de verdadero/falso con el formato del archivo de importación."""
    return {
        "tipo": "verdadero_falso",
        "texto": f"Afirmación importada {i} {SUF}: la verificación no es la validación (ñ, á)",
        "unidad_tematica": "Calidad",
        "tema": "Verificación",
        "dificultad": "medio",
        "importancia": "alto",
        "respuesta_correcta": correcta,
    }


class Escenario:
    """Materia, comisiones, docentes y estudiantes propios de la corrida."""

    def __init__(self) -> None:
        """Crea el cliente y entra como administrador."""
        self.c = httpx.Client(base_url=BASE + "/api", timeout=60)
        self.admin = self.entrar(os.environ["UAT_ADMIN_EMAIL"], os.environ["UAT_ADMIN_PASSWORD"])
        cuentas = exigir(
            self.c.get("/usuarios", headers=self.admin, params={"rol": "administrador"})
        )
        self.admin_id = cuentas["cuentas"][0]["id"]
        self.materia = exigir(
            self.c.post("/materias", json={"nombre": f"Materia M {SUF}"}, headers=self.admin)
        )
        self.comision = self.nueva_comision("Lu 8-10")
        self.doc = self.nuevo_docente("m", self.comision)
        self.ajeno = self.nuevo_docente("ajeno", None)
        self.estudiantes = [self.nuevo_estudiante(i) for i in range(3)]

    def entrar(self, email: str, password: str) -> dict:
        """Cabecera de autorización de una cuenta."""
        r = self.c.post("/identidad/login", json={"email": email, "password": password})
        return {"Authorization": f"Bearer {exigir(r)['access_token']}"}

    def nueva_comision(self, horario: str) -> str:
        """Alta de una comisión de la materia."""
        cuerpo = {
            "materia_id": self.materia["id"],
            "horario": horario,
            "administrador_id": self.admin_id,
        }
        return exigir(self.c.post("/comisiones", json=cuerpo, headers=self.admin))["id"]

    def nuevo_docente(self, marca: str, comision: str | None) -> dict:
        """Alta de un docente, asignado o no a una comisión."""
        email, password = f"doc.{marca}.{SUF}@example.com", clave()
        cuerpo = {"nombre": f"Docente {marca}", "email": email, "password": password}
        docente = exigir(
            self.c.post("/usuarios", json={**cuerpo, "perfil": "docente"}, headers=self.admin)
        )
        if comision:
            exigir(
                self.c.post(
                    f"/comisiones/{comision}/docentes",
                    json={"docente_id": docente["id"]},
                    headers=self.admin,
                )
            )
        return self.entrar(email, password)

    def nuevo_estudiante(self, i: int) -> dict:
        """Registro de un estudiante con un link grupal de la comisión."""
        inv = exigir(
            self.c.post(
                f"/comisiones/{self.comision}/invitaciones-grupales",
                json={"duracion_minutos": 60},
                headers=self.doc,
            )
        )
        email, password = f"est{i}.m.{SUF}@example.com", clave()
        cuerpo = {"token": inv["token"], "nombre": f"Núñez Estudiante {i}", "email": email}
        exigir(self.c.post("/identidad/registro", json={**cuerpo, "password": password}))
        return self.entrar(email, password)

    def actividad(self, titulo: str, comision: str | None = None) -> httpx.Response:
        """Alta de una actividad de período abierto en curso."""
        ahora = datetime.now(UTC)
        return self.c.post(
            "/actividades",
            json={
                "materia_id": self.materia["id"],
                "titulo": f"{titulo} {SUF}",
                "cantidad_preguntas": 4,
                "cantidad_intentos_permitidos": 1,
                "fecha_apertura": (ahora - timedelta(minutes=5)).isoformat(),
                "fecha_cierre": (ahora + timedelta(days=2)).isoformat(),
                "comisiones_ids": [comision or self.comision],
            },
            headers=self.doc,
        )

    def listar(self, recurso: str) -> list:
        """Lista del docente (actividades o sesiones) de la materia de la corrida."""
        params = {"materia_id": self.materia["id"], "comision_id": self.comision}
        return exigir(self.c.get(f"/{recurso}", params=params, headers=self.doc))

    def sesion(self) -> httpx.Response:
        """Alta de una sesión en vivo."""
        return self.c.post(
            "/sesiones-en-vivo",
            json={
                "comision_id": self.comision,
                "cantidad_preguntas": 1,
                "tiempo_limite_por_pregunta_segundos": 60,
            },
            headers=self.doc,
        )


def importacion(e: Escenario) -> None:
    """H2: importar preguntas desde JSON."""
    banco = e.materia["banco_id"]
    archivo = {"version": 1, "preguntas": [pregunta(i, i % 2 == 0) for i in range(4)]}
    cuerpo = {"banco_id": banco, "archivo": archivo}
    r = e.c.post("/preguntas/importacion/vista-previa", json=cuerpo, headers=e.doc)
    previa = r.json()
    verificar(
        "H2 vista previa: 4 a importar y ningún error",
        r.status_code == 200 and len(previa["a_importar"]) == 4 and not previa["errores"],
        str(r.status_code),
    )
    antes = exigir(e.c.get(f"/bancos/{banco}/preguntas", headers=e.doc))
    verificar("H2 la vista previa no guarda", SUF not in json.dumps(antes))
    r = e.c.post("/preguntas/importacion", json=cuerpo, headers=e.doc)
    verificar(
        "H2 confirmar agrega las 4",
        r.status_code == 201 and r.json()["agregadas"] == 4,
        r.text[:120],
    )
    r = e.c.post("/preguntas/importacion", json=cuerpo, headers=e.doc)
    verificar(
        "H2 repetir el archivo omite las 4",
        r.status_code in (200, 201) and r.json().get("agregadas") == 0,
        f"{r.status_code} {r.text[:120]}",
    )
    mala = {**pregunta(9), "dificultad": "imposible"}
    con_error = {"banco_id": banco, "archivo": {"version": 1, "preguntas": [pregunta(8), mala]}}
    r = e.c.post("/preguntas/importacion/vista-previa", json=con_error, headers=e.doc)
    verificar(
        "H2 la vista previa señala la pregunta con error",
        r.status_code == 200 and len(r.json()["errores"]) == 1,
        json.dumps(r.json().get("errores"), ensure_ascii=False)[:160],
    )
    r = e.c.post("/preguntas/importacion", json=con_error, headers=e.doc)
    despues = exigir(e.c.get(f"/bancos/{banco}/preguntas", headers=e.doc))
    verificar(
        "H2 con un error no se guarda ninguna",
        r.status_code >= 400 and f"importada 8 {SUF}" not in json.dumps(despues),
        str(r.status_code),
    )
    codigo(
        "H2 un estudiante no importa",
        e.c.post("/preguntas/importacion", json=cuerpo, headers=e.estudiantes[0]),
        403,
    )


def eliminacion(e: Escenario) -> None:
    """H3: eliminar actividades que nadie inició."""
    libre = exigir(e.actividad("Sin iniciar"))["id"]
    usada = exigir(e.actividad("Con evaluaciones"))["id"]
    exigir(e.c.post("/evaluaciones", json={"actividad_id": usada}, headers=e.estudiantes[0]))
    codigo(
        "H3 con evaluaciones no se elimina",
        e.c.post(f"/actividades/{usada}/eliminar", json={}, headers=e.doc),
        409,
        422,
    )
    codigo(
        "H3 sin evaluaciones se elimina",
        e.c.post(
            f"/actividades/{libre}/eliminar", json={"avisar_estudiantes": True}, headers=e.doc
        ),
        200,
        204,
    )
    codigo("H3 la eliminada no existe", e.c.get(f"/actividades/{libre}", headers=e.doc), 404)
    lista = json.dumps(e.listar("actividades"))
    verificar("H3 no figura en la lista del docente", libre not in lista and usada in lista)
    codigo(
        "H3 no se puede iniciar la eliminada",
        e.c.post("/evaluaciones", json={"actividad_id": libre}, headers=e.estudiantes[1]),
        404,
    )
    sala = exigir(e.sesion())["id"]
    codigo(
        "H3 una sesión en espera se elimina",
        e.c.post(f"/sesiones-en-vivo/{sala}/eliminar", headers=e.doc),
        200,
        204,
    )
    verificar(
        "H3 la sesión eliminada no figura",
        sala not in json.dumps(e.listar("sesiones-en-vivo")),
    )


def rendir(e: Escenario, actividad: str, quien: dict, aciertos: int) -> str:
    """Inicia (o retoma), responde y finaliza; devuelve el id de la evaluación."""
    ev = exigir(e.c.post("/evaluaciones", json={"actividad_id": actividad}, headers=quien))
    for n, p in enumerate(ev["preguntas_asignadas"]):
        # las importadas pares son verdaderas y las impares falsas
        correcta = int(p["enunciado"].split("importada ")[1].split()[0]) % 2 == 0
        valor = correcta if n < aciertos else not correcta
        exigir(
            e.c.post(
                f"/evaluaciones/{ev['id']}/respuestas",
                json={"pregunta_id": p["pregunta_id"], "contenido": {"valor": valor}},
                headers=quien,
            )
        )
    exigir(e.c.post(f"/evaluaciones/{ev['id']}/finalizar", headers=quien))
    return ev["id"]


def constancia(e: Escenario, actividad: str) -> None:
    """H4: el PDF de la evaluación propia."""
    uno, dos = e.estudiantes[0], e.estudiantes[1]
    ev = rendir(e, actividad, uno, 3)
    r = e.c.get(f"/evaluaciones/{ev}/constancia", headers=uno)
    verificar(
        "H4 el dueño descarga el PDF",
        r.status_code == 200 and r.content.startswith(b"%PDF"),
        f"{r.status_code} {len(r.content)} bytes {r.headers.get('content-disposition')}",
    )
    (PDF / "constancia.pdf").write_bytes(r.content)
    codigo(
        "H4 otro estudiante no", e.c.get(f"/evaluaciones/{ev}/constancia", headers=dos), 403, 404
    )
    codigo("H4 el docente no", e.c.get(f"/evaluaciones/{ev}/constancia", headers=e.doc), 403)
    sin_fin = exigir(e.c.post("/evaluaciones", json={"actividad_id": actividad}, headers=dos))
    codigo(
        "H4 sin finalizar no hay PDF",
        e.c.get(f"/evaluaciones/{sin_fin['id']}/constancia", headers=dos),
        403,
        404,
        409,
        422,
    )


def cierre_y_resultado(e: Escenario, actividad: str) -> None:
    """H5 y H6: cerrar, reabrir, parámetros, resultado y reporte."""
    base = f"/analytics/comisiones/{e.comision}"
    r = e.c.post(f"/comisiones/{e.comision}/cerrar", headers=e.doc)
    codigo("H5 con evaluaciones en curso no se cierra", r, 409, 422)
    rendir(e, actividad, e.estudiantes[1], 2)
    # la otra actividad quedó empezada por el primer estudiante (H3)
    lista = e.listar("actividades")
    otra = next(a["id"] for a in lista if a["titulo"] == f"Con evaluaciones {SUF}")
    rendir(e, otra, e.estudiantes[0], 4)

    defecto = exigir(e.c.get(f"{base}/parametros-de-calculo", headers=e.doc))
    verificar(
        "H6 sin guardar rigen 0,5 y cuenta cero",
        defecto == {"peso_evaluaciones": 0.5, "no_realizada_cuenta_cero": True},
        json.dumps(defecto),
    )
    nuevos = {"peso_evaluaciones": 0.7, "no_realizada_cuenta_cero": False}
    codigo(
        "H6 guardar parámetros",
        e.c.put(f"{base}/parametros-de-calculo", json=nuevos, headers=e.doc),
        200,
    )
    codigo(
        "H6 peso 1,2 se rechaza",
        e.c.put(
            f"{base}/parametros-de-calculo",
            json={**nuevos, "peso_evaluaciones": 1.2},
            headers=e.doc,
        ),
        422,
    )
    codigo(
        "H6 un docente ajeno no los consulta",
        e.c.get(f"{base}/parametros-de-calculo", headers=e.ajeno),
        403,
    )
    previa = exigir(e.c.post(f"{base}/resultado-final/vista-previa", json=nuevos, headers=e.doc))
    verificar("H6 vista previa con los 3 estudiantes", len(previa["filas"]) == 3)
    codigo("H6 abierta no hay resultado", e.c.get(f"{base}/resultado-final", headers=e.doc), 409)

    codigo(
        "H5 un docente ajeno no cierra",
        e.c.post(f"/comisiones/{e.comision}/cerrar", headers=e.ajeno),
        403,
    )
    # `US-RT-03`: la comisión no se cierra con actividades sin terminar; se cierran antes.
    for pendiente in e.listar("actividades"):
        e.c.post(f"/actividades/{pendiente['id']}/cerrar", headers=e.doc)
    codigo("H5 cerrar", e.c.post(f"/comisiones/{e.comision}/cerrar", headers=e.doc), 200)
    codigo("H5 cerrada: sin actividades nuevas", e.actividad("Tarde"), 409, 422)
    codigo("H5 cerrada: sin sesiones en vivo", e.sesion(), 409, 422)
    codigo(
        "H5 cerrada: sin link grupal",
        e.c.post(
            f"/comisiones/{e.comision}/invitaciones-grupales",
            json={"duracion_minutos": 60},
            headers=e.doc,
        ),
        409,
        422,
    )
    codigo(
        "H5 cerrada: sin autoregistro",
        e.c.post(
            "/identidad/autoregistro/estudiante",
            json={
                "nombre": "Tarde",
                "email": f"tarde.{SUF}@fiuner.edu.ar",
                "password": clave(),
                "comision_id": e.comision,
            },
        ),
        409,
        422,
    )
    codigo(
        "H5 cerrada: no se inicia una evaluación",
        e.c.post("/evaluaciones", json={"actividad_id": actividad}, headers=e.estudiantes[2]),
        409,
        422,
    )
    codigo(
        "H6 cerrada: no se guardan parámetros",
        e.c.put(f"{base}/parametros-de-calculo", json=nuevos, headers=e.doc),
        409,
    )

    foto = exigir(e.c.get(f"{base}/resultado-final", headers=e.doc))
    filas = {f["nombre"][-1]: f for f in foto["filas"]}
    # est0: 7,5 y 10 -> 8,75; est1: solo una actividad, 5; est2: nada. Sin sesiones en vivo.
    obtenido = {k: (f["evaluaciones"], f["final"]) for k, f in sorted(filas.items())}
    verificar(
        "H6 resultado: promedios sin contar las no realizadas",
        filas["0"]["final"] in (8.7, 8.75, 8.8)
        and filas["1"]["final"] == 5
        and filas["2"]["final"] is None,
        json.dumps(obtenido),
    )
    verificar(
        "H6 la foto guarda los parámetros usados",
        foto.get("peso_evaluaciones") == 0.7,
        json.dumps({k: v for k, v in foto.items() if k not in ("filas", "actividades")})[:300],
    )
    r = e.c.get(f"{base}/resultado-final/reporte.pdf", headers=e.doc)
    verificar(
        "H6 reporte PDF",
        r.status_code == 200 and r.content.startswith(b"%PDF"),
        f"{r.status_code} {len(r.content)} bytes {r.headers.get('content-disposition')}",
    )
    (PDF / "reporte.pdf").write_bytes(r.content)
    codigo(
        "H6 un estudiante no ve el resultado",
        e.c.get(f"{base}/resultado-final", headers=e.estudiantes[0]),
        403,
    )

    codigo("H5 reabrir", e.c.post(f"/comisiones/{e.comision}/reabrir", headers=e.doc), 200)
    nueva = e.actividad("Después")
    codigo("H5 reabierta: se crean actividades", nueva, 201)
    e.c.post(f"/actividades/{nueva.json()['id']}/cerrar", headers=e.doc)  # `US-RT-03`
    exigir(
        e.c.put(
            f"{base}/parametros-de-calculo",
            json={"peso_evaluaciones": 1, "no_realizada_cuenta_cero": True},
            headers=e.doc,
        )
    )
    codigo("H6 volver a cerrar", e.c.post(f"/comisiones/{e.comision}/cerrar", headers=e.doc), 200)
    segunda = exigir(e.c.get(f"{base}/resultado-final", headers=e.doc))
    verificar(
        "H6 el segundo cierre produce otra foto con los parámetros nuevos",
        segunda["calculado_en"] != foto["calculado_en"]
        and segunda.get("peso_evaluaciones") == 1
        and {f["nombre"][-1]: f["final"] for f in segunda["filas"]} == {"0": 5.8, "1": 1.7, "2": 0},
        json.dumps({f["nombre"][-1]: f["final"] for f in segunda["filas"]}),
    )


def main() -> int:
    """Corre H2 a H6; devuelve 0 si todo pasó."""
    PDF.mkdir(parents=True, exist_ok=True)
    e = Escenario()
    importacion(e)
    eliminacion(e)
    actividad = exigir(e.actividad("Para el PDF"))["id"]
    constancia(e, actividad)
    cierre_y_resultado(e, actividad)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=1)
    fallas = [x for x in resultados if not x["ok"]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} comprobaciones OK")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
