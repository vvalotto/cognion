"""La interfaz pública de un contexto solo expone tipos propios (`ADR-033`, `AC-01`).

`src/<bc>/publico.py` (o el paquete `publico/`) puede usar por dentro entidades, casos de uso y
repositorios de su contexto, pero ninguna firma ni campo suyo los nombra: el consumidor no los ve.
Todavía no hay ninguna interfaz publicada; la prueba corre sobre las que se agreguen.
"""

from __future__ import annotations

import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
CAPAS_INTERNAS = ("entities", "use_cases", "interface_adapters", "frameworks")


def _internos(arbol: ast.Module) -> set[str]:
    """Nombres importados de alguna capa interna de un contexto."""
    nombres: set[str] = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.ImportFrom) and nodo.module:
            partes = nodo.module.split(".")
            if (
                len(partes) > 2
                and partes[0] == "src"
                and partes[1] != "shared"
                and partes[2] in CAPAS_INTERNAS
            ):
                nombres.update(alias.asname or alias.name for alias in nodo.names)
    return nombres


def _anotaciones_publicas(arbol: ast.Module) -> list[tuple[str, ast.expr]]:
    """Anotaciones de lo público: funciones, métodos, campos y clases base."""
    vistas: list[tuple[str, ast.expr]] = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.FunctionDef | ast.AsyncFunctionDef):
            if nodo.name.startswith("_") and nodo.name != "__init__":
                continue
            argumentos = nodo.args.posonlyargs + nodo.args.args + nodo.args.kwonlyargs
            vistas += [(nodo.name, a.annotation) for a in argumentos if a.annotation]
            if nodo.returns:
                vistas.append((nodo.name, nodo.returns))
        elif isinstance(nodo, ast.ClassDef) and not nodo.name.startswith("_"):
            vistas += [(nodo.name, base) for base in nodo.bases]
            vistas += [(nodo.name, c.annotation) for c in nodo.body if isinstance(c, ast.AnnAssign)]
    return vistas


def tipos_internos_expuestos(codigo: str) -> list[str]:
    """`lugar:nombre` de cada tipo interno que aparece en una firma pública."""
    arbol = ast.parse(codigo)
    internos = _internos(arbol)
    expuestos = set()
    for lugar, anotacion in _anotaciones_publicas(arbol):
        for nodo in ast.walk(anotacion):
            nombre = nodo.id if isinstance(nodo, ast.Name) else None
            if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
                nombre = nodo.value
            if nombre in internos:
                expuestos.add(f"{lugar}:{nombre}")
    return sorted(expuestos)


def _modulos_publicos() -> list[Path]:
    src = RAIZ / "src"
    return sorted([*src.glob("*/publico.py"), *src.glob("*/publico/**/*.py")])


def test_ninguna_interfaz_publica_expone_tipos_internos() -> None:
    """Las firmas de cada `publico` usan solo tipos propios y primitivos."""
    expuestos = {
        ruta.relative_to(RAIZ).as_posix(): tipos
        for ruta in _modulos_publicos()
        if (tipos := tipos_internos_expuestos(ruta.read_text(encoding="utf-8")))
    }

    assert expuestos == {}


def test_detecta_un_tipo_interno_en_una_firma() -> None:
    """La detección ve retornos, parámetros, campos, bases y anotaciones entre comillas."""
    codigo = """
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.entities.errors import ErrorDeBanco

class Fallo(ErrorDeBanco):
    pass

class Dato:
    materia: "Materia"

class Consultas:
    async def obtener(self, x: int) -> Materia | None: ...
    def guardar(self, materia: list[Materia]) -> None: ...
"""

    assert tipos_internos_expuestos(codigo) == [
        "Dato:Materia",
        "Fallo:ErrorDeBanco",
        "guardar:Materia",
        "obtener:Materia",
    ]


def test_usar_internos_por_dentro_esta_permitido() -> None:
    """Construir un repositorio dentro de un método no lo expone."""
    codigo = """
from src.banco_preguntas.frameworks.repositories.materia_repository import SQLAlchemyMateriaRepository
from src.shared.entities.tipo_perfil import TipoPerfil

class Consultas:
    def __init__(self, sesion: object) -> None:
        self._repo = SQLAlchemyMateriaRepository(sesion)

    def tipo(self) -> TipoPerfil: ...
    def _armar(self) -> SQLAlchemyMateriaRepository: ...
"""

    assert tipos_internos_expuestos(codigo) == []
