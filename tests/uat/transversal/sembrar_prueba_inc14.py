"""Siembra lo que necesita la revisión funcional del Incremento 14, todo inventado.

Deja dos comisiones de una materia nueva, con quien se indique como docente:

- «Prueba desde cero»: seis estudiantes y nada más, para definir el trabajo y armar los grupos.
- «Prueba a mitad de cursada»: el trabajo definido, tres grupos y entregas en todos los estados.

Las cuentas nuevas quedan en `logs/prueba-inc14/cuentas.md`, fuera de git.

Uso:  DATABASE_URL=... SECRET_KEY=... (los del servidor) UAT_URL=http://127.0.0.1:8000 \
      DOCENTE_ID=<id del docente que va a probar> \
      .venv/bin/python tests/uat/transversal/sembrar_prueba_inc14.py
"""

from __future__ import annotations

import asyncio
import os
import secrets
from pathlib import Path
from uuid import UUID

import httpx
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer

CUENTAS = Path("logs/prueba-inc14/cuentas.md")
CLAVE = f"Prueba-Tp-{secrets.randbelow(9000) + 1000}"
API = httpx.Client(base_url=os.environ["UAT_URL"].rstrip("/") + "/api", timeout=60)
RUBRICAS = {
    "Propuesta": ["Claridad del problema", "Alcance", "Presentación"],
    "Plan del proyecto": ["Cronograma", "Estimación de costos", "Riesgos"],
    "Seguimiento": ["Indicadores", "Gestión de cambios"],
    "Cierre": ["Lecciones aprendidas", "Calidad del informe"],
}
NOMBRES = {
    "cero": ["Abril", "Benicio", "Clara", "Dante", "Elena", "Fermín"],
    "mitad": ["Gala", "Hugo", "Irina", "Joaquín", "Kiara", "Lautaro", "Mora"],
}


def firmar(usuario_id: str, rol: TipoPerfil) -> dict:
    """La cabecera de una cuenta."""
    return {"Authorization": f"Bearer {PyJWTIssuer().emitir(UUID(usuario_id), rol).token}"}


def pedir(metodo: str, ruta: str, quien: dict | None, cuerpo: object = None) -> dict:
    """Un pedido que tiene que salir bien."""
    r = API.request(metodo, ruta, headers=quien or {}, json=cuerpo)
    if r.is_error:
        raise SystemExit(f"{metodo} {ruta}: {r.status_code} {r.text}")
    return r.json() if r.content else {}


async def administrador() -> str:
    """El id de un administrador de la base."""
    motor = create_async_engine(os.environ["DATABASE_URL"])
    async with motor.connect() as conexion:
        fila = (await conexion.execute(text("select id from administrador limit 1"))).one()
    await motor.dispose()
    return str(fila[0])


class Curso:
    """La comisión a mitad de cursada, con sus dos docentes."""

    def __init__(self, yo: str, otro: str, comision: str) -> None:
        """Guarda quiénes evalúan y en qué comisión."""
        self.yo, self.otro = yo, otro
        self.comision = comision
        self.quien = {d: firmar(d, TipoPerfil.DOCENTE) for d in (yo, otro)}

    def definir(self) -> None:
        """El trabajo con sus cuatro entregas."""
        datos = {"comision_id": self.comision, "nombre": "Trabajo práctico integrador"}
        trabajo = pedir("POST", "/trabajos-practicos", self.quien[self.yo], datos)
        for nombre, criterios in RUBRICAS.items():
            entrega = {
                "nombre": nombre,
                "consigna": f"Entregar {nombre.lower()}.",
                "criterios": criterios,
            }
            ruta = f"/trabajos-practicos/{trabajo['id']}/entregas"
            trabajo = pedir("POST", ruta, self.quien[self.yo], entrega)
        self.trabajo = trabajo

    def agrupar(self, grupos: list[list[str]]) -> None:
        """Los grupos, todos con los dos docentes."""
        ruta = f"/trabajos-practicos/{self.trabajo['id']}/comisiones/{self.comision}/grupos"
        for integrantes in grupos:
            visto = pedir("POST", ruta, self.quien[self.yo], {"estudiantes_ids": integrantes})
        self.grupos = [grupo["id"] for grupo in visto["grupos"]]
        for grupo in self.grupos:
            docentes = {"docentes_ids": [self.yo, self.otro]}
            pedir("PUT", f"/grupos/{grupo}/docentes", self.quien[self.yo], docentes)

    def evaluar(self, docente: str, grupo: int, entrega: int, marcas: str, obs: str = "") -> None:
        """Marca con I, A o S y confirma."""
        datos = self.trabajo["entregas"][entrega]
        ruta = f"/grupos/{self.grupos[grupo]}/entregas/{datos['id']}/evaluacion"
        valores = {"I": "insuficiente", "A": "alcanzado", "S": "superado"}
        for criterio, marca in zip(datos["criterios"], marcas, strict=True):
            valor = {"valor": valores[marca]}
            pedir("PUT", f"{ruta}/criterios/{criterio['id']}", self.quien[docente], valor)
        if obs:
            pedir("PUT", f"{ruta}/observacion", self.quien[docente], {"texto": obs})
        pedir("POST", f"{ruta}/confirmacion", self.quien[docente])

    def cerrar(self, grupo: int, entrega: int) -> None:
        """Cierra la entrega con la nota que se ve."""
        ruta = f"/grupos/{self.grupos[grupo]}/entregas/{self.trabajo['entregas'][entrega]['id']}"
        nota = pedir("GET", f"{ruta}/revision", self.quien[self.yo])["notas"]["nota"]["valor"]
        pedir("POST", f"{ruta}/cierre", self.quien[self.yo], {"nota": nota})


def comision(admin: str, materia: str, horario: str, docentes: list[str]) -> str:
    """Una comisión con sus docentes."""
    quien = firmar(admin, TipoPerfil.ADMINISTRADOR)
    datos = {"materia_id": materia, "horario": horario, "administrador_id": admin}
    nueva = pedir("POST", "/comisiones", quien, datos)["id"]
    for docente in docentes:
        pedir("POST", f"/comisiones/{nueva}/docentes", quien, {"docente_id": docente})
    return nueva


def estudiantes(nombres: list[str], en: str) -> list[str]:
    """Las cuentas de esos estudiantes, inscriptos en la comisión."""
    ids = []
    for nombre in nombres:
        datos = {
            "nombre": f"{nombre} Prueba",
            "email": f"{nombre.lower().translate(str.maketrans('íí', 'ii'))}@example.com",
            "password": CLAVE,
        }
        ids.append(pedir("POST", "/identidad/autoregistro/estudiante", None, datos)["id"])
        quien = firmar(ids[-1], TipoPerfil.ESTUDIANTE)
        pedir("POST", "/identidad/estudiante/inscripciones", quien, {"comision_id": en})
    return ids


def main() -> None:
    """Siembra todo y anota las cuentas."""
    admin, yo = asyncio.run(administrador()), os.environ["DOCENTE_ID"]
    quien = firmar(admin, TipoPerfil.ADMINISTRADOR)
    datos = {
        "nombre": "Colega Prueba",
        "email": "colega@example.com",
        "password": CLAVE,
        "perfil": "docente",
    }
    otro = pedir("POST", "/usuarios", quien, datos)["id"]
    materia = pedir("POST", "/materias", quien, {"nombre": "Prueba de trabajos prácticos"})["id"]
    estudiantes(NOMBRES["cero"], comision(admin, materia, "Prueba desde cero", [yo, otro]))
    curso = Curso(yo, otro, comision(admin, materia, "Prueba a mitad de cursada", [yo, otro]))
    e = estudiantes(NOMBRES["mitad"], curso.comision)
    curso.definir()
    curso.agrupar([e[:3], e[3:5], e[5:]])
    # Grupo 1: todo cerrado, falta la nota final.
    for entrega, (mias, suyas) in enumerate(
        (("SAS", "AAS"), ("AAI", "AAA"), ("SS", "SA"), ("AS", "SS"))
    ):
        curso.evaluar(yo, 0, entrega, mias)
        curso.evaluar(otro, 0, entrega, suyas, "Buen trabajo en equipo.")
        curso.cerrar(0, entrega)
    # Grupo 2: una cerrada, otra lista para cerrar y otra que espera a quien prueba.
    curso.evaluar(yo, 1, 0, "AAA")
    curso.evaluar(otro, 1, 0, "AIA", "El alcance no está justificado.")
    curso.cerrar(1, 0)
    curso.evaluar(yo, 1, 1, "SAA")
    curso.evaluar(otro, 1, 1, "AAI", "Faltan los riesgos externos.")
    curso.evaluar(otro, 1, 2, "SA")
    # Grupo 3: nadie lo evaluó todavía.
    CUENTAS.parent.mkdir(parents=True, exist_ok=True)
    CUENTAS.write_text(
        "# Cuentas de la prueba funcional del Incremento 14\n\n"
        "Todas inventadas y con la misma contraseña. Las tuyas de siempre también funcionan.\n\n"
        f"**Contraseña:** `{CLAVE}`\n\n| Cuenta | Quién es |\n|---|---|\n"
        "| `colega@example.com` | El otro docente de las dos comisiones |\n"
        "| `gala@example.com` | Estudiante del grupo 1: todas las entregas con nota |\n"
        "| `joaquin@example.com` | Estudiante del grupo 2: una sola entrega con nota |\n"
        "| `lautaro@example.com` | Estudiante del grupo 3: sin notas |\n"
        "| `abril@example.com` | Estudiante de «Prueba desde cero» |\n"
    )
    print(f"Listo. Cuentas en {CUENTAS}")


if __name__ == "__main__":
    main()
