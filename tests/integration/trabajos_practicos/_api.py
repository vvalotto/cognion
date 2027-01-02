"""Apoyo para probar los trabajos prácticos contra la API y la base (`US-14.1.1`)."""

from __future__ import annotations

import uuid
from typing import Any

from httpx import Response
from sqlalchemy import text

from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.inc6._helpers import headers_de
from tests.step_defs.actividad_evaluativa._eliminacion_api import limpiar as limpiar_lo_demas
from tests.step_defs.actividad_evaluativa._eliminacion_api import pedir

RUTA = "/trabajos-practicos"
ENTREGAS = [
    {"nombre": "Propuesta", "consigna": "El problema a resolver", "criterios": ["Claridad"]},
    {"nombre": "Diseño", "consigna": "", "criterios": ["Cohesión", "Acoplamiento"]},
    {"nombre": "Implementación", "consigna": "", "criterios": ["Pruebas"]},
]


class Catedra:
    """Una materia con un docente; agrega comisiones y opera su trabajo práctico por la API."""

    def __init__(self) -> None:
        self.materia_id = str(uuid.uuid4())
        self.admin_id = uuid.uuid4()
        self.docente_id = uuid.uuid4()
        self.docente = headers_de(self.docente_id, TipoPerfil.DOCENTE)

    @staticmethod
    async def crear(nombre: str = "Ingeniería de Software") -> Catedra:
        """La materia y el docente, guardados."""
        catedra = Catedra()
        await ejecutar(
            "INSERT INTO materia (id, nombre, activa) VALUES (:id, :nombre, true)",
            id=catedra.materia_id,
            nombre=f"{nombre} {catedra.materia_id[:8]}",
        )
        for perfil, usuario_id in (
            ("docente", catedra.docente_id),
            ("administrador", catedra.admin_id),
        ):
            await ejecutar(
                "INSERT INTO usuario (id, nombre, email, password_hash)"
                " VALUES (:id, :perfil, :email, 'x')",
                id=usuario_id,
                perfil=perfil,
                email=f"{usuario_id}@fiuner.edu.ar",
            )
            await ejecutar(f"INSERT INTO {perfil} (id) VALUES (:id)", id=usuario_id)
        return catedra

    async def comision(
        self,
        horario: str = "Lunes 8 h",
        *,
        materia_id: str | None = None,
        mia: bool = True,
        activa: bool = True,
        cerrada: bool = False,
    ) -> str:
        """Una comisión de la materia (o de otra), asignada o no al docente."""
        comision_id = str(uuid.uuid4())
        await ejecutar(
            "INSERT INTO comision (id, materia_id, horario, administrador_id, activa, cerrada)"
            " VALUES (:id, :materia, :horario, :admin, :activa, :cerrada)",
            id=comision_id,
            materia=materia_id or self.materia_id,
            horario=horario,
            admin=self.admin_id,
            activa=activa,
            cerrada=cerrada,
        )
        if mia:
            await ejecutar(
                "INSERT INTO comision_docentes (comision_id, docente_id) VALUES (:c, :d)",
                c=comision_id,
                d=self.docente_id,
            )
        return comision_id

    async def estudiante(self, comision_id: str, nombre: str) -> str:
        """Un estudiante inscripto en la comisión."""
        return await _persona(
            "estudiante",
            nombre,
            "INSERT INTO inscripcion (estudiante_id, comision_id, estado, inscripta_en)"
            " VALUES (:id, :comision, 'activa', now())",
            comision_id,
        )

    async def otro_docente(self, comision_id: str, nombre: str = "Otra Docente") -> str:
        """Un docente más, asignado a la comisión."""
        return await _persona(
            "docente",
            nombre,
            "INSERT INTO comision_docentes (docente_id, comision_id) VALUES (:id, :comision)",
            comision_id,
        )

    async def pedir(self, metodo: str, ruta: str = "", **cuerpo: Any) -> Response:
        """Un pedido del docente a `/trabajos-practicos…`."""
        return await pedir(metodo, f"{RUTA}{ruta}", self.docente, json=cuerpo or None)

    async def trabajo(self, comision_id: str, entregas: int = 3) -> dict[str, Any]:
        """Define el trabajo de la comisión con las primeras `entregas` de `ENTREGAS`."""
        respuesta = await self.pedir("POST", comision_id=comision_id, nombre="TP integrador")
        assert respuesta.status_code == 201, respuesta.text
        for entrega in ENTREGAS[:entregas]:
            respuesta = await self.pedir("POST", f"/{respuesta.json()['id']}/entregas", **entrega)
            assert respuesta.status_code == 201, respuesta.text
        return respuesta.json()

    async def ver(self, trabajo_id: str) -> dict[str, Any]:
        """El trabajo, releído."""
        respuesta = await self.pedir("GET", f"/{trabajo_id}")
        assert respuesta.status_code == 200, respuesta.text
        return respuesta.json()


class Aula:
    """Una entrega con dos criterios y dos grupos: uno lo evalúan `yo` y Laura; el otro, Laura."""

    catedra: Catedra
    comision: str
    trabajo: dict[str, Any]
    entrega: str
    criterios: dict[str, str]
    ana: str
    bruno: str
    carla: str
    grupo: str
    ajeno: str
    laura_id: str

    @staticmethod
    async def crear() -> Aula:
        """Todo preparado, sin nada evaluado."""
        aula = Aula()
        aula.catedra = await Catedra.crear()
        aula.comision = await aula.catedra.comision()
        aula.trabajo = await aula.catedra.trabajo(aula.comision, entregas=2)
        entrega = aula.trabajo["entregas"][1]
        aula.entrega = entrega["id"]
        aula.criterios = {c["texto"]: c["id"] for c in entrega["criterios"]}
        aula.ana, aula.bruno, aula.carla = [
            await aula.catedra.estudiante(aula.comision, n) for n in ("Ana", "Bruno", "Carla")
        ]
        aula.laura_id = await aula.catedra.otro_docente(aula.comision, "Laura")
        aula.grupo = await aula.armar(aula.ana, docentes=[aula.mi_id, aula.laura_id])
        aula.ajeno = await aula.armar(aula.bruno, docentes=[aula.laura_id])
        return aula

    @property
    def mi_id(self) -> str:
        """El docente de la cátedra."""
        return str(self.catedra.docente_id)

    @property
    def yo(self) -> dict[str, str]:
        """Las credenciales del docente de la cátedra."""
        return self.catedra.docente

    @property
    def laura(self) -> dict[str, str]:
        """Las credenciales de la otra docente."""
        return headers_de(uuid.UUID(self.laura_id), TipoPerfil.DOCENTE)

    @property
    def ruta_grupos(self) -> str:
        """Los grupos de la comisión."""
        return f"{RUTA}/{self.trabajo['id']}/comisiones/{self.comision}/grupos"

    @property
    def ruta_tablero(self) -> str:
        """El tablero de la entrega."""
        base = f"{RUTA}/{self.trabajo['id']}/comisiones/{self.comision}"
        return f"{base}/entregas/{self.entrega}/tablero"

    async def armar(self, *estudiantes: str, docentes: list[str]) -> str:
        """Un grupo con sus docentes; devuelve su id."""
        cuerpo = {"estudiantes_ids": list(estudiantes)}
        respuesta = await pedir("POST", self.ruta_grupos, self.yo, json=cuerpo)
        assert respuesta.status_code == 201, respuesta.text
        grupo: str = respuesta.json()["grupos"][-1]["id"]
        cuerpo = {"docentes_ids": docentes}
        respuesta = await pedir("PUT", f"/grupos/{grupo}/docentes", self.yo, json=cuerpo)
        assert respuesta.status_code == 200, respuesta.text
        return grupo

    async def evaluar(
        self,
        metodo: str,
        ruta: str = "",
        cuerpo: dict[str, Any] | None = None,
        *,
        quien: dict[str, str] | None = None,
        grupo: str | None = None,
    ) -> Response:
        """Un pedido a la evaluación de un grupo en la entrega."""
        base = self._de_la_entrega("evaluacion", grupo)
        return await pedir(metodo, f"{base}{ruta}", quien or self.yo, json=cuerpo)

    async def marcar_todo(
        self, *valores: str, quien: dict[str, str] | None = None, grupo: str | None = None
    ) -> None:
        """Marca los criterios con esos valores, en orden; con uno solo, todos iguales."""
        for i, criterio in enumerate(self.criterios.values()):
            cuerpo = {"valor": valores[i % len(valores)]}
            respuesta = await self.evaluar(
                "PUT", f"/criterios/{criterio}", cuerpo, quien=quien, grupo=grupo
            )
            assert respuesta.status_code == 200, respuesta.text

    async def confirmar_con(
        self, *valores: str, quien: dict[str, str] | None = None, grupo: str | None = None
    ) -> None:
        """Marca los criterios y confirma."""
        await self.marcar_todo(*valores, quien=quien, grupo=grupo)
        respuesta = await self.evaluar("POST", "/confirmacion", quien=quien, grupo=grupo)
        assert respuesta.status_code == 200, respuesta.text

    async def revisar(
        self, *, quien: dict[str, str] | None = None, grupo: str | None = None
    ) -> Response:
        """La nota de un grupo en la entrega."""
        return await pedir("GET", self._de_la_entrega("revision", grupo), quien or self.yo)

    async def cerrar(
        self, nota: str, *, quien: dict[str, str] | None = None, grupo: str | None = None
    ) -> Response:
        """Cierra con la nota que se vio."""
        ruta = self._de_la_entrega("cierre", grupo)
        return await pedir("POST", ruta, quien or self.yo, json={"nota": nota})

    async def reabrir(
        self, *, quien: dict[str, str] | None = None, grupo: str | None = None
    ) -> Response:
        """Reabre la entrega de un grupo."""
        return await pedir("POST", self._de_la_entrega("reapertura", grupo), quien or self.yo)

    def _de_la_entrega(self, que: str, grupo: str | None) -> str:
        """La ruta de algo de un grupo en la entrega."""
        return f"/grupos/{grupo or self.grupo}/entregas/{self.entrega}/{que}"

    async def final(
        self,
        metodo: str = "GET",
        ruta: str = "",
        cuerpo: dict[str, Any] | None = None,
        *,
        quien: dict[str, str] | None = None,
        grupo: str | None = None,
    ) -> Response:
        """Un pedido a la evaluación final de un grupo."""
        base = f"/grupos/{grupo or self.grupo}/final"
        return await pedir(metodo, f"{base}{ruta}", quien or self.yo, json=cuerpo)

    async def cargar(
        self, metodo: str, ruta: str, cuerpo: dict[str, Any] | None = None, **opciones: Any
    ) -> dict[str, Any]:
        """Como `final`, para lo que tiene que salir bien."""
        respuesta = await self.final(metodo, ruta, cuerpo, **opciones)
        assert respuesta.status_code == 200, respuesta.text
        visto: dict[str, Any] = respuesta.json()
        return visto

    async def dejar_una_entrega(self) -> None:
        """Anula «Propuesta»: queda solo la entrega que se evalúa."""
        ruta = f"/{self.trabajo['id']}/aplicaciones/{self.comision}/anulaciones"
        otra = self.trabajo["entregas"][0]["id"]
        respuesta = await self.catedra.pedir("POST", ruta, entrega_id=otra)
        assert respuesta.status_code < 300, respuesta.text

    async def completar_final(
        self, oral: int = 8, material: str = "superado", nota: str = "7.00"
    ) -> dict[str, Any]:
        """Cierra la entrega con 7,00 y carga el material y el oral de Ana."""
        await self.dejar_una_entrega()
        await self.confirmar_con("alcanzado")
        assert (await self.cerrar(nota)).status_code == 200
        await self.cargar("PUT", "/material", {"valor": material})
        return await self.cargar("PUT", f"/orales/{self.ana}", {"nota": oral})

    async def cerrar_final(self, **notas: int) -> Response:
        """Cierra con las notas que se vieron, por nombre del estudiante en minúscula."""
        vistas = {getattr(self, nombre): nota for nombre, nota in notas.items()}
        return await self.final("POST", "/cierre", {"notas": vistas})

    async def anular(self) -> None:
        """Anula la entrega en la comisión."""
        ruta = f"/{self.trabajo['id']}/aplicaciones/{self.comision}/anulaciones"
        respuesta = await self.catedra.pedir("POST", ruta, entrega_id=self.entrega)
        assert respuesta.status_code < 300, respuesta.text

    async def editar_rubrica(self) -> Response:
        """Cambia los criterios de la entrega, como Laura."""
        cuerpo = {"nombre": "Diseño", "consigna": "", "criterios": ["Otro", "Y otro"]}
        ruta = f"{RUTA}/{self.trabajo['id']}/entregas/{self.entrega}"
        return await pedir("PUT", ruta, self.laura, json=cuerpo)


async def _persona(perfil: str, nombre: str, alta: str, comision_id: str) -> str:
    """Una cuenta con su perfil, dada de alta en la comisión."""
    usuario_id = str(uuid.uuid4())
    await ejecutar(
        "INSERT INTO usuario (id, nombre, email, password_hash) VALUES (:id, :nombre, :email, 'x')",
        id=usuario_id,
        nombre=nombre,
        email=f"{usuario_id}@fiuner.edu.ar",
    )
    await ejecutar(f"INSERT INTO {perfil} (id) VALUES (:id)", id=usuario_id)
    await ejecutar(alta, id=usuario_id, comision=comision_id)
    return usuario_id


async def ejecutar(sql: str, **valores: Any) -> Any:
    """Corre una sentencia y confirma."""
    async with unidad_de_trabajo() as session:
        return await session.execute(text(sql), valores)


async def valor(sql: str, **valores: Any) -> Any:
    """El único valor de una consulta."""
    async with unidad_de_trabajo() as session:
        return (await session.execute(text(sql), valores)).scalar_one_or_none()


async def fijar_rubrica(entrega_id: str) -> None:
    """Lo que hará la primera confirmación de una evaluación (`US-14.2.1`)."""
    await ejecutar(
        "UPDATE trabajo_practico_entrega SET rubrica_fija = true WHERE id = :id", id=entrega_id
    )


async def limpiar() -> None:
    """Vacía los trabajos prácticos y lo que usan de otros contextos."""
    for tabla in (
        *("final_historial", "final_oral", "final_estudiante", "final"),
        *("evaluacion_historial", "evaluacion_integrante", "evaluacion_valor"),
        *("evaluacion_docente", "evaluacion"),
        *("historial", "entrega_docente", "grupo_docente", "integrante", "grupo"),
        *("anulacion", "aplicacion", "criterio", "entrega"),
    ):
        await ejecutar(f"DELETE FROM trabajo_practico_{tabla}")
    await ejecutar("DELETE FROM trabajo_practico")
    await limpiar_lo_demas()
