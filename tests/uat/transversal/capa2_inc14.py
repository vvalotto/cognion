"""UAT Capa 2 del Incremento 14 (`v1.4.0`): trabajos prácticos por grupos, contra un servidor real.

Corre sobre una copia migrada de una base de `v1.3.0`. Cubre H1 a H12 de `quality/reports/uat/inc14/design.md`.
Levanta su propio servidor, con una clave de firma de un solo uso, porque H11 lo corta de golpe (`kill -9`).
Todas las personas y las notas son inventadas.

Uso:  DATABASE_URL=<copia migrada, terminada en _test> \
      .venv/bin/python tests/uat/transversal/capa2_inc14.py
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import UUID, uuid4

import httpx
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

URL_BASE = os.environ["DATABASE_URL"]
if not URL_BASE.endswith("_test"):
    sys.exit("DATABASE_URL tiene que ser una base descartable, terminada en _test.")
os.environ.update(SECRET_KEY=secrets.token_hex(32), ENTORNO="local", EMAIL_MODO="consola")

from src.shared.entities.tipo_perfil import TipoPerfil  # noqa: E402
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer  # noqa: E402

PUERTO = int(os.environ.get("UAT_PUERTO", "8014"))
SALIDA = Path(os.environ.get("UAT_SALIDA", "quality/reports/uat/inc14/capa2-inc14.json"))
REGISTRO = Path("logs/uat14/servidor.log")
SUF = f"{int(time.time()) % 100000}"
SECRETO = f"observacion-reservada-{SUF}"
RESULTADOS: list[dict] = []
EMISOR = PyJWTIssuer()


class Servidor:
    """El servidor de despliegue, como proceso aparte."""

    def __init__(self) -> None:
        """Prepara el registro; no lo arranca."""
        REGISTRO.parent.mkdir(parents=True, exist_ok=True)
        self.registro = REGISTRO.open("w")
        self.proceso: subprocess.Popen | None = None

    def levantar(self) -> None:
        """Lo arranca y espera a que responda."""
        orden = [sys.executable, "-m", "uvicorn", "src.servidor:servidor", "--port", str(PUERTO)]
        self.proceso = subprocess.Popen(orden, stdout=self.registro, stderr=subprocess.STDOUT)
        for _ in range(120):
            try:
                if httpx.get(f"http://127.0.0.1:{PUERTO}/api/health").status_code == 200:
                    return
            except httpx.TransportError:
                time.sleep(0.25)
        sys.exit(f"El servidor no respondió: ver {REGISTRO}")

    def cortar(self, senal: int = signal.SIGTERM) -> None:
        """Lo detiene con esa señal."""
        if self.proceso is not None:
            self.proceso.send_signal(senal)
            self.proceso.wait(timeout=30)


def verificar(id_: str, descripcion: str, ok: bool, detalle: object = "") -> None:
    """Registra y muestra un resultado."""
    RESULTADOS.append(
        {
            "id": id_,
            "descripcion": descripcion,
            "ok": bool(ok),
            "detalle": "" if ok else str(detalle)[:400],
        }
    )
    print(("✅" if ok else "❌"), id_, descripcion, "" if ok else detalle)


def cabecera(usuario: str, rol: TipoPerfil) -> dict:
    """Cabecera de autorización firmada para una cuenta."""
    return {"Authorization": f"Bearer {EMISOR.emitir(UUID(usuario), rol).token}"}


def consultar(sql: str) -> list:
    """Filas de una consulta directa a la base."""

    async def _correr() -> list:
        motor = create_async_engine(URL_BASE)
        async with motor.connect() as conexion:
            filas = list(await conexion.execute(text(sql)))
        await motor.dispose()
        return filas

    return asyncio.run(_correr())


class Uat:
    """El escenario: una materia, tres comisiones, tres docentes y cinco estudiantes inventados."""

    def __init__(self, servidor: Servidor) -> None:
        """Se conecta al servidor y toma un administrador de la base."""
        self.servidor = servidor
        self.c = httpx.Client(base_url=f"http://127.0.0.1:{PUERTO}/api", timeout=60)
        self.admin_id = str(consultar("select id from administrador limit 1")[0][0])
        self.admin = cabecera(self.admin_id, TipoPerfil.ADMINISTRADOR)
        self.ids: dict[str, str] = {}
        self.quien: dict[str, dict] = {}

    def pedir(self, metodo: str, ruta: str, quien: dict | None, cuerpo: object = None):
        """Un pedido a la API."""
        return self.c.request(metodo, ruta, headers=quien or {}, json=cuerpo)

    def espera(self, id_: str, que: str, respuesta, codigo: int, contiene: str = ""):
        """Verifica el código y, si se pide, un texto de la respuesta; devuelve el cuerpo."""
        ok = respuesta.status_code == codigo and contiene in respuesta.text
        verificar(id_, que, ok, f"{respuesta.status_code} {respuesta.text[:300]}")
        es_json = "json" in respuesta.headers.get("content-type", "")
        return respuesta.json() if es_json else respuesta.content

    def cuenta(self, clave: str, nombre: str, rol: TipoPerfil) -> None:
        """Una cuenta nueva, creada por el administrador."""
        datos = {
            "nombre": nombre,
            "email": f"{clave}.{SUF}@example.com",
            "password": "Aa1-" + secrets.token_urlsafe(12),
        }
        if rol is TipoPerfil.DOCENTE:
            r = self.pedir("POST", "/usuarios", self.admin, {**datos, "perfil": "docente"})
        else:
            r = self.pedir("POST", "/identidad/autoregistro/estudiante", None, datos)
        r.raise_for_status()
        self.ids[clave] = r.json()["id"]
        self.quien[clave] = cabecera(r.json()["id"], rol)

    def preparar(self) -> None:
        """Las personas, la materia y las comisiones."""
        for clave, nombre in (("d1", "Docente Uno"), ("d2", "Docente Dos"), ("d3", "Ajeno")):
            self.cuenta(clave, nombre, TipoPerfil.DOCENTE)
        for n in range(1, 6):
            self.cuenta(f"e{n}", f"Estudiante {n}", TipoPerfil.ESTUDIANTE)
        materia = self.pedir("POST", "/materias", self.admin, {"nombre": f"UAT TP {SUF}"}).json()
        self.ids["materia"] = materia["id"]
        for clave, horario in (("A", "Lunes 8 h"), ("B", "Martes 8 h"), ("C", "Jueves 8 h")):
            datos = {
                "materia_id": materia["id"],
                "horario": horario,
                "administrador_id": self.admin_id,
            }
            self.ids[clave] = self.pedir("POST", "/comisiones", self.admin, datos).json()["id"]
            for docente in ("d1", "d2"):
                ruta = f"/comisiones/{self.ids[clave]}/docentes"
                self.pedir("POST", ruta, self.admin, {"docente_id": self.ids[docente]})
        for n in range(1, 6):
            datos = {"comision_id": self.ids["A"]}
            r = self.pedir(
                "POST", "/identidad/estudiante/inscripciones", self.quien[f"e{n}"], datos
            )
            r.raise_for_status()

    # --- H1 -----------------------------------------------------------------------------------
    def datos_migrados(self) -> None:
        """Lo que había en `v1.3.0` se sigue leyendo por la API."""
        filas = consultar(
            "select c.id, count(i.estudiante_id) from comision c left join inscripcion i"
            " on i.comision_id = c.id and i.estado = 'activa' group by 1"
        )
        difieren = []
        for comision, cantidad in filas:
            r = self.pedir("GET", f"/comisiones/{comision}/estudiantes", self.admin)
            if r.status_code != 200 or len(r.json()) != cantidad:
                difieren.append((str(comision), r.status_code))
        verificar(
            "H1", f"las {len(filas)} comisiones listan a sus estudiantes", not difieren, difieren
        )
        vacias = all(
            consultar(f"select count(*) from {tabla}")[0][0] == 0
            for tabla in ("trabajo_practico", "trabajo_practico_grupo")
        )
        verificar("H1", "la migración no inventa trabajos prácticos", vacias)

    # --- H2 -----------------------------------------------------------------------------------
    def definir(self) -> None:
        """`RF-27`: el trabajo, sus entregas, rúbricas, pesos, aplicarlo, copiarlo y anular."""
        d1, ids = self.quien["d1"], self.ids
        datos = {"comision_id": ids["A"], "nombre": "TP integrador"}
        trabajo = self.espera(
            "H2",
            "define el trabajo práctico",
            self.pedir("POST", "/trabajos-practicos", d1, datos),
            201,
        )
        ids["tp"] = tp = trabajo["id"]
        verificar(
            "H2",
            "los pesos arrancan en 70/20/10",
            trabajo["pesos"] == {"entregas": 70, "oral": 20, "material": 10},
            trabajo["pesos"],
        )
        otra = self.pedir("POST", "/trabajos-practicos", d1, datos)
        self.espera(
            "H2", "una comisión tiene un solo trabajo práctico", otra, 409, "comision_con_trabajo"
        )
        rubricas = {
            "Propuesta": ["Claridad", "Alcance", "Presentación"],
            "Diseño": ["Cohesión", "Acoplamiento"],
            "Implementación": ["Pruebas"],
        }
        for nombre, criterios in rubricas.items():
            cuerpo = {"nombre": nombre, "consigna": f"Consigna de {nombre}", "criterios": criterios}
            r = self.pedir("POST", f"/trabajos-practicos/{tp}/entregas", d1, cuerpo)
            trabajo = self.espera("H2", f"agrega la entrega «{nombre}»", r, 201)
        self.entregas = {e["nombre"]: e for e in trabajo["entregas"]}
        vacia = {"nombre": "Sin rúbrica", "consigna": "", "criterios": []}
        r = self.pedir("POST", f"/trabajos-practicos/{tp}/entregas", d1, vacia)
        self.espera("H2", "una entrega sin criterios se rechaza", r, 422)
        mal = {"pesos": {"entregas": 70, "oral": 20, "material": 20}}
        r = self.pedir("PATCH", f"/trabajos-practicos/{tp}", d1, mal)
        self.espera("H2", "los pesos que no suman 100 se rechazan", r, 422)
        r = self.pedir(
            "POST", f"/trabajos-practicos/{tp}/aplicaciones", d1, {"comision_id": ids["B"]}
        )
        self.espera("H2", "aplica el mismo trabajo a otra comisión", r, 201)
        r = self.pedir("POST", f"/trabajos-practicos/{tp}/copias", d1, {"comision_id": ids["C"]})
        copia = self.espera("H2", "lo copia a una tercera", r, 201)
        verificar(
            "H2", "la copia es otro trabajo", copia["id"] != tp and len(copia["entregas"]) == 3
        )
        ruta = f"/trabajos-practicos/{tp}/aplicaciones/{ids['A']}/anulaciones"
        cuerpo = {"entrega_id": self.entregas["Implementación"]["id"]}
        trabajo = self.espera(
            "H2",
            "anula una entrega en una sola comisión",
            self.pedir("POST", ruta, d1, cuerpo),
            201,
        )
        anuladas = {a["comision_id"]: len(a["entregas_anuladas"]) for a in trabajo["aplicaciones"]}
        verificar("H2", "en la otra sigue", anuladas == {ids["A"]: 1, ids["B"]: 0}, anuladas)

    # --- H3 -----------------------------------------------------------------------------------
    def agrupar(self) -> None:
        """`RF-28` y `RF-29`: grupos y reparto de docentes."""
        d1, ids = self.quien["d1"], self.ids
        ruta = f"/trabajos-practicos/{ids['tp']}/comisiones/{ids['A']}/grupos"
        uno = {"estudiantes_ids": [ids["e1"], ids["e2"]]}
        self.espera("H3", "arma el grupo 1", self.pedir("POST", ruta, d1, uno), 201)
        dos = {"estudiantes_ids": [ids["e3"], ids["e4"], ids["e5"]]}
        visto = self.espera("H3", "arma el grupo 2", self.pedir("POST", ruta, d1, dos), 201)
        ids["g1"], ids["g2"] = (g["id"] for g in visto["grupos"])
        self.espera(
            "H3",
            "nadie queda en dos grupos",
            self.pedir("POST", ruta, d1, uno),
            409,
            "ya_tiene_grupo",
        )
        cambio = {"estudiante_id": ids["e3"], "grupo_destino_id": ids["g1"]}
        visto = self.espera(
            "H3",
            "cambia a un estudiante de grupo",
            self.pedir("POST", f"/grupos/{ids['g2']}/cambios-de-grupo", d1, cambio),
            200,
        )
        verificar(
            "H3",
            "los grupos quedan de 3 y 2",
            [len(g["integrantes"]) for g in visto["grupos"]] == [3, 2],
        )
        ambos = {"docentes_ids": [ids["d1"], ids["d2"]]}
        for grupo in ("g1", "g2"):
            r = self.pedir("PUT", f"/grupos/{ids[grupo]}/docentes", d1, ambos)
            self.espera("H3", f"asigna dos docentes al {grupo}", r, 200)
        ajeno = {"docentes_ids": [ids["d3"]]}
        r = self.pedir("PUT", f"/grupos/{ids['g1']}/docentes", d1, ajeno)
        self.espera("H3", "un docente de otra comisión no se asigna", r, 422)
        ruta = f"/grupos/{ids['g1']}/entregas/{self.entregas['Diseño']['id']}/docentes"
        r = self.pedir("PUT", ruta, d1, {"docentes_ids": [ids["d1"]]})
        self.espera("H3", "cambia los docentes de una sola entrega", r, 200)

    # --- H4 -----------------------------------------------------------------------------------
    def _ruta(self, entrega: str, resto: str = "/evaluacion", grupo: str = "g1") -> str:
        return f"/grupos/{self.ids[grupo]}/entregas/{self.entregas[entrega]['id']}{resto}"

    def marcar(self, docente: str, entrega: str, valores: list[str], grupo: str = "g1") -> list:
        """Marca los criterios en orden; devuelve los códigos."""
        return [
            self.pedir(
                "PUT",
                self._ruta(entrega, f"/evaluacion/criterios/{criterio['id']}", grupo),
                self.quien[docente],
                {"valor": valor},
            ).status_code
            for criterio, valor in zip(self.entregas[entrega]["criterios"], valores, strict=False)
        ]

    def evaluar(self) -> None:
        """`RF-30`, `RNF-SEG-3`: marcar, confirmar y no ver lo ajeno antes de tiempo."""
        d1, d2 = self.quien["d1"], self.quien["d2"]
        verificar(
            "H4",
            "marca dos de tres criterios",
            self.marcar("d1", "Propuesta", ["superado", "alcanzado"]) == [200, 200],
        )
        r = self.pedir("POST", self._ruta("Propuesta", "/evaluacion/confirmacion"), d1)
        self.espera("H4", "no confirma con uno sin marcar", r, 422, "criterios_sin_marcar")
        self.marcar("d1", "Propuesta", ["superado", "alcanzado", "superado"])
        obs = self.pedir(
            "PUT", self._ruta("Propuesta", "/evaluacion/observacion"), d1, {"texto": SECRETO}
        )
        self.espera("H4", "guarda una observación", obs, 200)
        r = self.pedir("POST", self._ruta("Propuesta", "/evaluacion/confirmacion"), d1)
        self.espera("H4", "confirma", r, 200)
        self._sin_ver_lo_ajeno(d2)
        r = self.pedir("POST", self._ruta("Propuesta", "/cierre"), d2, {"nota": "9.00"})
        self.espera("H4", "no cierra quien no confirmó la suya", r, 403, "falta_tu_evaluacion")
        self.marcar("d2", "Propuesta", ["alcanzado", "alcanzado", "insuficiente"])
        r = self.pedir("POST", self._ruta("Propuesta", "/evaluacion/confirmacion"), d2)
        self.espera("H4", "el segundo docente confirma", r, 200)
        visto = self.pedir("GET", self._ruta("Propuesta", "/revision"), d2)
        self.espera("H4", "después de confirmar ve lo del otro", visto, 200, SECRETO)
        r = self.pedir(
            "PUT",
            self._ruta(
                "Diseño",
                f"/evaluacion/criterios/{self.entregas['Diseño']['criterios'][0]['id']}",
            ),
            d2,
            {"valor": "alcanzado"},
        )
        self.espera("H4", "no evalúa una entrega que le toca a otro", r, 403)

    def _sin_ver_lo_ajeno(self, d2: dict) -> None:
        """`RNF-SEG-3`: ninguna consulta del segundo docente trae lo que puso el primero."""
        visto = self.pedir("GET", self._ruta("Propuesta"), d2).json()
        verificar(
            "H4",
            "ve que el otro ya confirmó",
            [x["confirmo"] for x in visto["otros_docentes"]] == [True],
            visto["otros_docentes"],
        )
        verificar(
            "H4",
            "su propia evaluación sigue sin marcas",
            all(x["valor"] is None for x in visto["criterios"]),
        )
        ve = re.compile(rf'{SECRETO}|"valor":\s*"?(superado|alcanzado|9)')
        rutas = self.consultas()
        fugas = [x for x in rutas if ve.search(self.pedir("GET", x, d2).text)]
        propias = [x for x in rutas if ve.search(self.pedir("GET", x, self.quien["d1"]).text)]
        verificar(
            "H4",
            f"los valores ajenos no salen en ninguna de las {len(rutas)} consultas",
            not fugas,
            fugas,
        )
        verificar(
            "H4", "la misma búsqueda sí los encuentra como su autor", len(propias) >= 2, propias
        )

    def consultas(self, grupo: str = "g1") -> list[str]:
        """Todas las consultas del docente sobre el grupo y su comisión."""
        en_comision = f"/trabajos-practicos/{self.ids['tp']}/comisiones/{self.ids['A']}"
        de_entregas = [
            self._ruta(nombre, resto, grupo)
            for nombre in self.entregas
            for resto in ("/evaluacion", "/revision")
        ]
        tableros = [f"{en_comision}/entregas/{e['id']}/tablero" for e in self.entregas.values()]
        return [
            f"/trabajos-practicos/{self.ids['tp']}",
            f"/trabajos-practicos?comision_id={self.ids['A']}",
            f"/trabajos-practicos/comisiones/{self.ids['A']}/pendientes",
            f"{en_comision}/grupos",
            f"{en_comision}/final/tablero",
            f"{en_comision}/resumen",
            f"/grupos/{self.ids[grupo]}/final",
            *de_entregas,
            *tableros,
        ]

    # --- H5 -----------------------------------------------------------------------------------
    def cerrar(self) -> None:
        """`RF-31`, `RNF-TRAZ-1`: nota calculada a mano, cierre, reapertura e historial."""
        d1, d2 = self.quien["d1"], self.quien["d2"]
        revision = self._ruta("Propuesta", "/revision")
        nota = self.pedir("GET", revision, d1).json()["notas"]["nota"]
        # (10+7+10)/3 = 9 y (7+7+4)/3 = 6: promedio 7,50
        verificar(
            "H5",
            "la nota es 7,50, «Alcanzado»",
            nota == {"valor": "7.50", "nivel": "alcanzado"},
            nota,
        )
        r = self.pedir("POST", self._ruta("Propuesta", "/cierre"), d1, {"nota": "9.00"})
        self.espera("H5", "no cierra con una nota vieja a la vista", r, 409, "nota_cambiada")
        with ThreadPoolExecutor(2) as hilos:
            codigos = sorted(
                hilos.map(
                    lambda quien: (
                        self.pedir(
                            "POST", self._ruta("Propuesta", "/cierre"), quien, {"nota": "7.50"}
                        ).status_code
                    ),
                    (d1, d2),
                )
            )
        verificar("H5", "dos docentes cierran a la vez: vale uno", codigos == [200, 409], codigos)
        verificar(
            "H5", "cerrada no se modifica", self.marcar("d2", "Propuesta", ["superado"]) == [409]
        )
        r = self.pedir("POST", self._ruta("Propuesta", "/reapertura"), d1)
        self.espera("H5", "la reabre", r, 200, "reabierta")
        self.estudiante_en_revision()
        self.marcar("d2", "Propuesta", ["alcanzado", "alcanzado", "superado"])
        nota = self.pedir("GET", revision, d1).json()["notas"]["nota"]
        # (7+7+10)/3 = 8; con 9 promedia 8,50, justo donde empieza «Superado»
        verificar(
            "H5",
            "corregida da 8,50, «Superado»",
            nota == {"valor": "8.50", "nivel": "superado"},
            nota,
        )
        r = self.pedir("POST", self._ruta("Propuesta", "/cierre"), d2, {"nota": "8.50"})
        visto = self.espera("H5", "la vuelve a cerrar", r, 200)
        self._historial(visto["notas"]["historial"])

    def _historial(self, historial: list[dict]) -> None:
        """`RNF-TRAZ-1`: con el historial solo se cuenta entera la historia de la nota."""
        pasos = [(x["hecho"], x["nota"]) for x in historial]
        esperado = [
            ("evaluacion_confirmada", "9.00"),
            ("evaluacion_confirmada", "7.50"),
            ("entrega_cerrada", "7.50"),
            ("entrega_reabierta", "7.50"),
            ("criterio_corregido", "8.50"),
            ("entrega_cerrada", "8.50"),
        ]
        if pasos != esperado:
            pasos.reverse()
        verificar(
            "H5", "el historial reconstruye los seis pasos con su nota", pasos == esperado, pasos
        )
        correccion = next(x for x in historial if x["hecho"] == "criterio_corregido")
        verificar(
            "H5",
            "la corrección dice quién, qué criterio, qué había y qué quedó",
            (
                correccion["docente"],
                correccion["criterio"],
                correccion["anterior"],
                correccion["nuevo"],
            )
            == ("Docente Dos", "Presentación", "insuficiente", "superado"),
            correccion,
        )
        verificar(
            "H5",
            "todos los pasos tienen autor y fecha",
            all(x["docente"] and x["en"] for x in historial),
        )

    def estudiante_en_revision(self) -> None:
        """Con la entrega reabierta, el estudiante ve «En revisión» y ninguna nota."""
        r = self.pedir("GET", f"/mis-trabajos-practicos/{self.ids['tp']}", self.quien["e1"])
        entrega = r.json()["entregas"][0]
        sin_notas = entrega["nota"] is None and all(x["nota"] is None for x in entrega["criterios"])
        verificar(
            "H9",
            "reabierta, el estudiante ve «En revisión», sin nota",
            entrega["estado"] == "en_revision" and sin_notas,
            entrega,
        )

    # --- H6 -----------------------------------------------------------------------------------
    def nota_final(self) -> None:
        """`RF-32`, `RF-33`: material, oral, ausencia, cálculo 70/20/10 y cierre."""
        d1, d2, ids = self.quien["d1"], self.quien["d2"], self.ids
        final = f"/grupos/{ids['g1']}/final"
        r = self.pedir("POST", f"{final}/cierre", d1, {"notas": {}})
        self.espera("H6", "no cierra la final con pendientes", r, 409, "notas_pendientes")
        self.marcar("d1", "Diseño", ["superado", "alcanzado"])
        self.pedir("POST", self._ruta("Diseño", "/evaluacion/confirmacion"), d1)
        r = self.pedir("POST", self._ruta("Diseño", "/cierre"), d1, {"nota": "8.50"})
        self.espera("H6", "cierra la otra entrega con 8,50", r, 200)
        r = self.pedir("PUT", f"{final}/orales/{ids['e1']}", d1, {"nota": 8})
        self.espera("H6", "pone un oral", r, 200)
        visto = self.pedir("GET", final, d2).json()
        orales = [x["nota"] for e in visto["estudiantes"] for x in e["otros_orales"]]
        verificar(
            "H6", "el otro docente no ve ese oral hasta poner el suyo", orales == [None], orales
        )
        self.pedir("PUT", f"{final}/orales/{ids['e1']}", d2, {"nota": 7})
        self.pedir("PUT", f"{final}/orales/{ids['e3']}", d1, {"nota": 10})
        self.pedir("PUT", f"{final}/ausencias/{ids['e2']}", d1)
        self.pedir("PUT", f"{final}/material", d1, {"valor": "superado"})
        visto = self.pedir("GET", final, d1).json()
        notas = {e["id"]: (e["nota"] or {}).get("valor") for e in visto["estudiantes"]}
        # Entregas 8,50·0,7 = 5,95. e1: 7,5·0,2 + 10·0,1 = 8,45 → 8. e3: 2 + 1 = 8,95 → 9. e2 faltó → 4.
        esperadas = {ids["e1"]: 8, ids["e2"]: 4, ids["e3"]: 9}
        verificar("H6", "las notas finales son 8, 4 (ausente) y 9", notas == esperadas, notas)
        e1 = next(e for e in visto["estudiantes"] if e["id"] == ids["e1"])["nota"]
        verificar(
            "H6",
            "muestra el cálculo; 8,45 es «Alcanzado» aunque redondee a 8",
            e1["nivel"] == "alcanzado"
            and e1["calculo"]
            == {"entregas": "5.95", "oral": "1.50", "material": "1.00", "total": "8.45"},
            e1,
        )
        r = self.pedir("POST", f"{final}/cierre", d1, {"notas": {**esperadas, ids["e1"]: 7}})
        self.espera("H6", "no cierra con notas que cambiaron", r, 409, "nota_cambiada")
        r = self.pedir("POST", f"{final}/cierre", d1, {"notas": esperadas})
        self.espera("H6", "cierra la nota final", r, 200, '"cerrada"')
        r = self.pedir("POST", self._ruta("Propuesta", "/reapertura"), d1)
        self.espera(
            "H6", "con la final cerrada no se reabre una entrega", r, 409, "nota_final_cerrada"
        )
        pesos = {"pesos": {"entregas": 60, "oral": 30, "material": 10}}
        r = self.pedir("PATCH", f"/trabajos-practicos/{ids['tp']}", d1, pesos)
        self.espera("H6", "ni se cambian los pesos", r, 409, "nota_final_cerrada")

    # --- H7 -----------------------------------------------------------------------------------
    def resumen(self) -> None:
        """`RF-33`: resumen, PDF y lo pendiente antes de cerrar la comisión."""
        d1, ids = self.quien["d1"], self.ids
        ruta = f"/trabajos-practicos/{ids['tp']}/comisiones/{ids['A']}/resumen"
        visto = self.espera("H7", "abre el resumen", self.pedir("GET", ruta, d1), 200)
        notas = {e["id"]: e["nota"] for e in visto["estudiantes"]}
        verificar(
            "H7",
            "trae las mismas notas finales",
            (notas[ids["e1"]], notas[ids["e2"]], notas[ids["e3"]], notas[ids["e4"]])
            == (8, 4, 9, None),
            notas,
        )
        pdf = self.pedir("GET", f"{ruta}.pdf", d1)
        verificar("H7", "descarga el PDF", pdf.status_code == 200 and pdf.content[:5] == b"%PDF-")
        r = self.pedir("GET", f"/trabajos-practicos/comisiones/{ids['A']}/pendientes", d1)
        faltan = {x["nombre"]: x["grupos"] for x in r.json()}
        verificar(
            "H7",
            "avisa lo que le falta al otro grupo, sin contar la entrega anulada",
            bool(faltan) and set(faltan.values()) == {1} and "Implementación" not in faltan,
            faltan,
        )

    # --- H8 y H9 ------------------------------------------------------------------------------
    def permisos(self) -> None:
        """`RNF-SEG-1` y `RNF-SEG-2`: cada ruta del módulo, con quien no corresponde."""
        rutas = self.pedir("GET", "/openapi.json", None).json()["paths"]
        propias = [
            (metodo.upper(), self._concreta(ruta), ruta)
            for ruta, metodos in rutas.items()
            for metodo in metodos
            if re.match(r"(/api)?/(trabajos-practicos|grupos|mis-trabajos-practicos)", ruta)
        ]
        verificar("H8", "el módulo publica 37 operaciones", len(propias) == 37, len(propias))
        sin_sesion, estudiante, ajeno, docente = [], [], [], []
        for metodo, ruta, molde in propias:
            cuerpo = {} if metodo in ("POST", "PUT", "PATCH") else None
            if self.pedir(metodo, ruta, None, cuerpo).status_code != 401:
                sin_sesion.append((metodo, molde))
            if "mis-trabajos" in molde:
                if self.pedir(metodo, ruta, self.quien["d1"], cuerpo).status_code != 403:
                    docente.append((metodo, molde))
                continue
            valido = self._cuerpo(metodo, molde)
            if self.pedir(metodo, ruta, self.quien["e1"], valido).status_code != 403:
                estudiante.append((metodo, molde))
            r = self.pedir(metodo, ruta, self.quien["d3"], valido)
            if r.status_code != 403:
                ajeno.append((metodo, molde, r.status_code, r.text[:80]))
        verificar("H8", "sin sesión, todas responden 401", not sin_sesion, sin_sesion)
        verificar("H8", "un estudiante no usa ninguna ruta de docente", not estudiante, estudiante)
        verificar("H8", "un docente no usa las rutas del estudiante", not docente, docente)
        verificar("H8", "un docente de otra materia recibe 403 en todas", not ajeno, ajeno)

    def _concreta(self, ruta: str) -> str:
        entrega = self.entregas["Propuesta"]
        valores = {
            "trabajo_id": self.ids["tp"],
            "comision_id": self.ids["A"],
            "entrega_id": entrega["id"],
            "criterio_id": entrega["criterios"][0]["id"],
            "grupo_id": self.ids["g1"],
            "estudiante_id": self.ids["e1"],
        }
        concreta = re.sub(r"\{(\w+)\}", lambda m: valores[m[1]], ruta.removeprefix("/api"))
        return (
            concreta
            if concreta != "/trabajos-practicos"
            else f"{concreta}?comision_id={self.ids['A']}"
        )

    def _cuerpo(self, metodo: str, molde: str) -> dict | None:
        """Un cuerpo válido, para que el rechazo sea por permiso y no por los datos."""
        if metodo not in ("POST", "PUT", "PATCH"):
            return None
        ids = self.ids
        por_final = {
            "trabajos-practicos": {"comision_id": ids["A"], "nombre": "X"},
            "aplicaciones": {"comision_id": ids["C"]},
            "copias": {"comision_id": ids["C"]},
            "anulaciones": {"entrega_id": self.entregas["Diseño"]["id"]},
            "entregas": {"nombre": "X", "consigna": "", "criterios": ["x"]},
            "{entrega_id}": {"nombre": "X", "consigna": "", "criterios": ["x"]},
            "{trabajo_id}": {"nombre": "X"},
            "grupos": {"estudiantes_ids": [ids["e4"]]},
            "integrantes": {"estudiantes_ids": [ids["e4"]]},
            "cambios-de-grupo": {"estudiante_id": ids["e1"], "grupo_destino_id": ids["g2"]},
            "docentes": {"docentes_ids": [ids["d1"]]},
            "{criterio_id}": {"valor": "alcanzado"},
            "observacion": {"texto": "x"},
            "material": {"valor": "alcanzado"},
            "{estudiante_id}": {"nota": 5},
        }
        if molde.endswith("/final/cierre"):
            return {"notas": {ids["e1"]: 8}}
        if molde.endswith("/cierre"):
            return {"nota": "8.50"}
        return por_final.get(molde.rstrip("/").split("/")[-1], {})

    def estudiante(self) -> None:
        """`RF-34`, `RNF-SEG-2`: ve lo suyo y nada más."""
        ruta = f"/mis-trabajos-practicos/{self.ids['tp']}"
        mio = self.pedir("GET", ruta, self.quien["e1"])
        visto = self.espera("H9", "el estudiante abre sus notas", mio, 200)
        verificar(
            "H9",
            "ve su entrega, su oral y su nota final",
            visto["entregas"][0]["nota"]["valor"] == "8.50"
            and visto["final"]["nota"]["valor"] == 8
            and visto["final"]["oral"] == "7.50",
            visto["final"],
        )
        prohibido = [
            SECRETO,
            "Docente Uno",
            "Docente Dos",
            "historial",
            self.ids["e3"],
            self.ids["g2"],
        ]
        verificar(
            "H9",
            "sin observaciones, autores, historial ni otro grupo",
            not [x for x in prohibido if x in mio.text],
            [x for x in prohibido if x in mio.text],
        )
        companero = self.pedir("GET", ruta, self.quien["e3"]).json()["final"]
        verificar(
            "H9",
            "su compañero ve su propio oral, no el ajeno",
            companero["oral"] == "10.00",
            companero,
        )
        ausente = self.pedir("GET", ruta, self.quien["e2"]).json()["final"]
        verificar(
            "H9",
            "quien faltó ve 4 y «ausente»",
            ausente["ausente"] and ausente["nota"]["valor"] == 4,
            ausente,
        )
        otro = self.pedir("GET", ruta, self.quien["e4"]).json()
        suyas = [e["nota"] for e in otro["entregas"]]
        suyas += [c["nota"] for e in otro["entregas"] for c in e["criterios"]]
        suyas += [otro["promedio"], *(otro["final"][x] for x in ("nota", "oral", "material"))]
        verificar(
            "H9",
            "el otro grupo no ve ninguna nota",
            suyas and all(nota is None for nota in suyas),
            otro,
        )
        r = self.pedir("GET", f"/mis-trabajos-practicos/{uuid4()}", self.quien["e1"])
        self.espera("H9", "un trabajo que no cursa no existe para él", r, 404)

    # --- H10 y H11 ----------------------------------------------------------------------------
    def a_la_vez(self) -> None:
        """Dos docentes marcan al mismo grupo a la vez, 20 veces: no se pisan."""
        valores = ("insuficiente", "alcanzado", "superado")
        perdidas = 0
        for vuelta in range(20):
            mios = [valores[(vuelta + n) % 3] for n in range(3)]
            suyos = [valores[(vuelta + n + 1) % 3] for n in range(3)]
            with ThreadPoolExecutor(2) as hilos:
                tareas = [
                    hilos.submit(self.marcar, docente, "Propuesta", marcas, "g2")
                    for docente, marcas in (("d1", mios), ("d2", suyos))
                ]
                codigos = [codigo for tarea in tareas for codigo in tarea.result()]
            leido = [self._marcas(docente) for docente in ("d1", "d2")]
            perdidas += codigos != [200] * 6 or leido != [mios, suyos]
        verificar(
            "H10",
            "dos docentes marcan a la vez, 20 vueltas, sin perder nada",
            not perdidas,
            perdidas,
        )

    def _marcas(self, docente: str) -> list[str]:
        r = self.pedir("GET", self._ruta("Propuesta", grupo="g2"), self.quien[docente])
        return [criterio["valor"] for criterio in r.json()["criterios"]]

    def corte(self) -> None:
        """`RNF-CONF-2`: lo que respondió 200 sobrevive a que el servidor muera en el acto."""
        perdidas = []
        for vuelta, valor in enumerate(("insuficiente", "alcanzado", "superado")):
            codigos = self.marcar("d1", "Propuesta", [valor] * 3, "g2")
            self.servidor.cortar(signal.SIGKILL)
            self.servidor.levantar()
            self.c = httpx.Client(base_url=f"http://127.0.0.1:{PUERTO}/api", timeout=60)
            leido = self._marcas("d1")
            if codigos != [200] * 3 or leido != [valor] * 3:
                perdidas.append((vuelta, codigos, leido))
        verificar(
            "H11", "tres cortes de golpe tras guardar: no se pierde nada", not perdidas, perdidas
        )

    # --- H12 ----------------------------------------------------------------------------------
    def comision_cerrada(self) -> None:
        """Con la comisión cerrada queda todo para consultar y nada se modifica."""
        d1, ids = self.quien["d1"], self.ids
        r = self.pedir("POST", f"/comisiones/{ids['A']}/cerrar", d1)
        self.espera("H12", "el docente cierra la comisión", r, 200)
        verificar(
            "H12", "ya no se evalúa", self.marcar("d1", "Propuesta", ["superado"], "g2") == [422]
        )
        r = self.pedir("POST", f"/grupos/{ids['g1']}/final/reapertura", d1)
        self.espera("H12", "ni se reabre una nota final", r, 422)
        malas = [x for x in self.consultas() if self.pedir("GET", x, d1).status_code != 200]
        verificar("H12", "todas las consultas del docente siguen", not malas, malas)
        r = self.pedir("GET", f"/mis-trabajos-practicos/{ids['tp']}", self.quien["e1"])
        self.espera("H12", "el estudiante sigue viendo sus notas", r, 200, "8.50")


def main() -> int:
    """Corre todo en orden; devuelve 0 si no falló nada."""
    servidor = Servidor()
    servidor.levantar()
    try:
        uat = Uat(servidor)
        uat.datos_migrados()
        uat.preparar()
        for paso in (
            uat.definir,
            uat.agrupar,
            uat.evaluar,
            uat.cerrar,
            uat.nota_final,
            uat.resumen,
            uat.permisos,
            uat.estudiante,
            uat.a_la_vez,
            uat.corte,
            uat.comision_cerrada,
        ):
            paso()
    finally:
        servidor.cortar()
    registro = REGISTRO.read_text()
    malos = [x for x in registro.splitlines() if " 500 " in x or "Traceback" in x]
    pedidos = registro.count("HTTP/1.1")
    verificar("H12", f"sin errores 500 ni trazas en {pedidos} pedidos", not malos, malos[:3])
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(RESULTADOS, ensure_ascii=False, indent=1) + "\n")
    fallas = [x for x in RESULTADOS if not x["ok"]]
    print(f"\n{len(RESULTADOS) - len(fallas)}/{len(RESULTADOS)} verificaciones")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
