"""Genera los datos y las páginas de los diagramas por Bounded Context (`docs/architecture/bc/`).

Los nodos y las conexiones salen del código con `ast` (módulos, imports, clases base, rutas y
tablas): nada se lista a mano. Lo único curado es `PATRONES`, que dice qué patrón sigue cada BC y
cómo se agrupan sus piezas dentro de las cuatro capas de Clean Architecture.

Uso:
    python scripts/diagramas_bc.py           # regenera docs/architecture/bc/
    python scripts/diagramas_bc.py --check   # falla si lo generado no coincide con el código
"""

from __future__ import annotations

import ast
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SRC = RAIZ / "src"
SALIDA = RAIZ / "docs" / "architecture" / "bc"

ORDEN = [
    "actividad_evaluativa",
    "trabajos_practicos",
    "identidad",
    "banco_preguntas",
    "analytics",
    "notificaciones",
]

# Reglas de agrupación: (rótulo del grupo, regex sobre el nombre del módulo). Gana la primera.
Reglas = list[tuple[str, str]]

_ADR_BASE = "ADR-001 (Clean Architecture por BC)"

PATRONES: dict[str, dict[str, object]] = {
    "actividad_evaluativa": {
        "nombre": "Actividad Evaluativa",
        "tipo": "Core Domain",
        "patron": "Event Sourcing + CQRS",
        "adr": f"{_ADR_BASE} · ADR-002 · ADR-005 · ADR-006",
        "vista_doc": "12-componentes-actividad-evaluativa.md",
        "resumen": "Actividades de período abierto y sesiones en vivo: intentos, respuestas, "
        "puntaje y ranking.",
        "uc": [
            ("Consultas", r"^(obtener|listar)"),
            ("Autorización", r"^(autorizar|verificar_autorizacion)"),
            ("Soporte compartido", r"^_|^sesiones_en_vivo$|^pregunta_presentada$"),
            ("Comandos", r"."),
        ],
        "dominio": [
            ("Eventos", r"^eventos"),
            ("Agregados", r"^actividad_evaluativa_|^evaluacion$|^participacion_en_vivo$"),
            ("Errores", r"^errors$"),
            ("Reglas y valores", r"."),
        ],
        "puertos": [
            ("Event store", r"^event_store"),
            ("Read models y tiempo real", r"^(proyecciones|canal)"),
            ("Consultas (CQRS)", r"_query_port$"),
            ("Hacia otros BC", r"."),
        ],
    },
    "trabajos_practicos": {
        "nombre": "Trabajos Prácticos",
        "tipo": "Supporting",
        "patron": "Estado + repositorios",
        "adr": f"{_ADR_BASE} · ADR-028 · ADR-030 · ADR-044",
        "vista_doc": "15-componentes-trabajos-practicos.md",
        "resumen": "Trabajos prácticos por comisión: entregas, rúbricas y pesos de la nota.",
        "uc": [
            ("Consultas", r"^consultar"),
            ("Autorización", r"^permisos$"),
            ("Soporte compartido", r"^(pedidos|detalle_de_trabajo)$"),
            ("Comandos", r"."),
        ],
        "dominio": [("Errores", r"^errors$"), ("Agregado", r".")],
        "puertos": [("Repositorios", r"_repository_port$"), ("Hacia otros BC", r".")],
    },
    "identidad": {
        "nombre": "Identidad",
        "tipo": "Generic",
        "patron": "Estado + repositorios",
        "adr": f"{_ADR_BASE} · ADR-019 · ADR-028 · ADR-030",
        "vista_doc": "10-componentes-identidad.md",
        "resumen": "Usuarios, roles, comisiones, inscripciones, autenticación y recuperación "
        "de contraseña.",
        "uc": [
            ("Consultas", r"^(listar|obtener)"),
            ("Políticas", r"^(politica|autorizacion)"),
            ("Comandos", r"."),
        ],
        "dominio": [("Errores y eventos", r"^(errors|eventos)$"), ("Entidades", r".")],
        "puertos": [
            ("Repositorios", r"_repository_port$"),
            ("Consultas", r"_query_port$"),
            ("Hacia otros BC", r"^(materia|evaluacion_consulta|canal_recuperacion)"),
            ("Servicios técnicos", r"."),
        ],
    },
    "banco_preguntas": {
        "nombre": "Banco de Preguntas",
        "tipo": "Supporting",
        "patron": "Estado + repositorios",
        "adr": f"{_ADR_BASE} · ADR-028 · ADR-030",
        "vista_doc": "11-componentes-banco-preguntas.md",
        "resumen": "Materias, un banco por materia y preguntas tipificadas con sus metadatos.",
        "uc": [
            ("Consultas", r"^(listar|obtener|filtrar)"),
            ("Autorización", r"^verificar"),
            ("Comandos", r"."),
        ],
        "dominio": [
            ("Errores y eventos", r"^(errors|eventos)$"),
            ("Entidades", r"^(materia|banco|pregunta_plantilla)$"),
            ("Reglas y valores", r"."),
        ],
        "puertos": [("Repositorios", r"_repository_port$"), ("Hacia otros BC", r".")],
    },
    "analytics": {
        "nombre": "Analytics",
        "tipo": "Supporting",
        "patron": "Solo lectura (lado de consulta de CQRS)",
        "adr": f"{_ADR_BASE} · ADR-002 · ADR-026",
        "vista_doc": "13-componentes-analytics.md",
        "resumen": "Desempeño, evolución, tasa de error y completitud, calculados al consultar.",
        "uc": [("Consultas", r".")],
        "dominio": [("Errores", r".")],
        "puertos": [("Lectura", r".")],
    },
    "notificaciones": {
        "nombre": "Notificaciones",
        "tipo": "Generic",
        "patron": "Invocado en proceso (sin API ni persistencia)",
        "adr": f"{_ADR_BASE} · ADR-006 · ADR-023",
        "vista_doc": "14-componentes-notificaciones.md",
        "resumen": "Avisos por correo al abrir y cerrar una actividad.",
        "uc": [("Reacciones", r".")],
        "dominio": [("Entidades", r".")],
        "puertos": [("Salida", r".")],
    },
}

# Identificación del estilo arquitectónico de cada BC: (veredicto, motivo) por estilo, y los
# recorridos como cadenas de (pieza, capa). Curado a partir del código y de los ADR.
ESTILOS = ["Clean Architecture", "Capas (clásica)", "Event-Driven"]

_NO_CAPAS = (
    "No",
    "Hay capas, pero la persistencia no está debajo del dominio: el dominio define puertos y "
    "frameworks los implementa (inversión de dependencia).",
)

Paso = tuple[str, str]


def _cadena(rotulo: str, *pasos: Paso) -> dict[str, object]:
    return {"rotulo": rotulo, "pasos": [{"t": t, "capa": c} for t, c in pasos]}


_ROUTER: Paso = ("Router", "fw")
_CONTROLLER: Paso = ("Controller", "ia")

ARQUITECTURA: dict[str, dict[str, object]] = {
    "actividad_evaluativa": {
        "identificada": "Clean Architecture con Event Sourcing y CQRS",
        "veredictos": [
            ("Sí", "Cuatro capas, dependencias hacia adentro y puertos implementados afuera."),
            _NO_CAPAS,
            (
                "No",
                "Guarda el estado como eventos, pero nadie se suscribe a ellos: las proyecciones "
                "se actualizan en la misma operación, la notificación es una llamada directa "
                "(ADR-006) y el WebSocket avisa al navegador, no a otro componente.",
            ),
        ],
        "cadenas": [
            _cadena(
                "Escritura (Event Sourcing)",
                _ROUTER,
                _CONTROLLER,
                ("Comando", "uc"),
                ("Agregado emite evento", "ent"),
                ("EventStorePort", "ent"),
                ("SQLAlchemyEventStore", "fw"),
                ("events", "ext"),
            ),
            _cadena(
                "Lectura (CQRS)",
                _ROUTER,
                _CONTROLLER,
                ("Consulta", "uc"),
                ("Puerto de consulta", "ent"),
                ("Repositorio", "fw"),
                ("events y read models", "ext"),
            ),
            _cadena(
                "Aviso en vivo",
                ("Comando", "uc"),
                ("CanalTiempoRealPort", "ent"),
                ("WebSocket", "fw"),
                ("Navegadores", "ext"),
            ),
        ],
    },
    "trabajos_practicos": {
        "identificada": "Clean Architecture",
        "veredictos": [
            ("Sí", "Cuatro capas completas; el repositorio y los otros BC, detrás de puertos."),
            _NO_CAPAS,
            ("No", "Guarda el estado en tablas y no emite eventos (ADR-044)."),
        ],
        "cadenas": [
            _cadena(
                "Pedido",
                _ROUTER,
                _CONTROLLER,
                ("Caso de uso", "uc"),
                ("Agregado", "ent"),
                ("Puerto", "ent"),
                ("Repositorio", "fw"),
                ("Tablas", "ext"),
            ),
        ],
    },
    "identidad": {
        "identificada": "Clean Architecture",
        "veredictos": [
            ("Sí", "Cuatro capas completas; repositorios, correo y hash detrás de puertos."),
            _NO_CAPAS,
            ("No", "Define eventos de dominio, pero no hay quien los consuma."),
        ],
        "cadenas": [
            _cadena(
                "Pedido",
                _ROUTER,
                _CONTROLLER,
                ("Caso de uso", "uc"),
                ("Entidad", "ent"),
                ("Puerto", "ent"),
                ("Repositorio", "fw"),
                ("Tablas", "ext"),
            ),
        ],
    },
    "banco_preguntas": {
        "identificada": "Clean Architecture",
        "veredictos": [
            ("Sí", "Cuatro capas completas, con dos entradas: HTTP y línea de comandos."),
            _NO_CAPAS,
            ("No", "Define eventos de dominio, pero no se guardan ni se consumen."),
        ],
        "cadenas": [
            _cadena(
                "Pedido",
                _ROUTER,
                _CONTROLLER,
                ("Caso de uso", "uc"),
                ("Entidad", "ent"),
                ("Puerto", "ent"),
                ("Repositorio", "fw"),
                ("Tablas", "ext"),
            ),
            _cadena(
                "Carga inicial",
                ("CLI", "fw"),
                ("Importador", "ia"),
                ("cargar_datos_iniciales", "uc"),
                ("Puerto", "ent"),
                ("Repositorio", "fw"),
                ("Tablas", "ext"),
            ),
        ],
    },
    "analytics": {
        "identificada": "Clean Architecture sin modelo de dominio (solo consultas)",
        "sin_dominio": True,
        "veredictos": [
            (
                "Parcial",
                "Tiene los cuatro anillos y la dependencia apunta hacia adentro, pero el centro "
                "está vacío: entities solo tiene puertos y errores, y los cálculos viven en los "
                "casos de uso.",
            ),
            (
                "No",
                "Se recorre como una pila de consulta, pero los casos de uso dependen de puertos "
                "y no de la capa de datos.",
            ),
            ("No", "Lee los eventos de Actividad Evaluativa cuando se le consulta; no reacciona."),
        ],
        "cadenas": [
            _cadena(
                "Consulta",
                _ROUTER,
                _CONTROLLER,
                ("Caso de uso", "uc"),
                ("Puerto de lectura", "ent"),
                ("Adaptador", "fw"),
                ("Datos de otro BC", "ext"),
            ),
        ],
    },
    "notificaciones": {
        "identificada": "Puertos y adaptadores (hexagonal), sin dominio",
        "figura": "hexagono",
        "estilo_propio": (
            "Hexagonal (puertos y adaptadores)",
            "Sí",
            "Un núcleo de aplicación (dos casos de uso) con dos puertos de salida y sus "
            "adaptadores. No declara puerto de entrada: quien llama instancia los casos de uso.",
        ),
        "veredictos": [
            (
                "Parcial",
                "Respeta la regla de dependencia, pero el centro está vacío: entities solo tiene "
                "contratos y un dato, sin reglas de negocio, y falta interface_adapters.",
            ),
            (
                "No",
                "Los casos de uso no dependen de SMTP ni de Identidad: dependen de puertos que "
                "implementan los adaptadores.",
            ),
            (
                "No",
                "ARQ_v1 la declaraba Event-driven, pero lo llaman directamente y esperan la "
                "respuesta: ADR-006 descartó el evento en memoria.",
            ),
        ],
        "cadenas": [
            _cadena(
                "Aviso",
                ("Adaptador del otro BC", "ext"),
                ("NotificarApertura / Cierre", "uc"),
                ("CanalEnvioPort", "ent"),
                ("SmtpCanalEnvio", "fw"),
                ("Servidor SMTP", "ext"),
            ),
        ],
    },
}


@dataclass
class Modulo:
    """Lo que interesa de un archivo de `src/`."""

    nombre: str
    ruta: str
    doc: str
    clases: dict[str, list[str]]
    funciones: list[str]
    imports: dict[str, list[str]]
    rutas: list[str]
    tablas: dict[str, str]

    @property
    def partes(self) -> list[str]:
        """Segmentos del nombre punteado, sin el prefijo `src`."""
        return self.nombre.split(".")[1:]

    @property
    def corto(self) -> str:
        """Nombre del archivo sin extensión."""
        return self.partes[-1]


@dataclass
class Grafo:
    """Nodos y aristas de un BC, en el sentido del flujo en ejecución."""

    nodos: dict[str, dict[str, object]] = field(default_factory=dict)
    aristas: set[tuple[str, str, str]] = field(default_factory=set)

    def nodo(self, clave: str, **datos: object) -> str:
        """Agrega el nodo si no existe y devuelve su clave."""
        self.nodos.setdefault(clave, {"id": clave, **datos})
        return clave

    def arista(self, origen: str, destino: str, tipo: str = "usa") -> None:
        """Conecta dos nodos existentes; ignora los lazos."""
        if origen != destino and origen in self.nodos and destino in self.nodos:
            self.aristas.add((origen, destino, tipo))


def _nombre_base(nodo: ast.expr) -> str:
    if isinstance(nodo, ast.Subscript):
        nodo = nodo.value
    if isinstance(nodo, ast.Attribute):
        return nodo.attr
    return nodo.id if isinstance(nodo, ast.Name) else ""


def _rutas_http(arbol: ast.Module) -> list[str]:
    prefijo = ""
    for sentencia in ast.walk(arbol):
        if isinstance(sentencia, ast.Call) and _nombre_base(sentencia.func) == "APIRouter":
            for clave in sentencia.keywords:
                if clave.arg == "prefix" and isinstance(clave.value, ast.Constant):
                    prefijo = str(clave.value.value)
    rutas = []
    for sentencia in arbol.body:
        if not isinstance(sentencia, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for deco in sentencia.decorator_list:
            if not (isinstance(deco, ast.Call) and isinstance(deco.func, ast.Attribute)):
                continue
            verbo = deco.func.attr
            if verbo not in {"get", "post", "put", "patch", "delete", "websocket"}:
                continue
            camino = deco.args[0].value if deco.args else ""  # type: ignore[attr-defined]
            rutas.append(f"{verbo.upper()} {prefijo}{camino}")
    return rutas


def leer_modulos() -> dict[str, Modulo]:
    """Parsea todos los módulos de `src/`."""
    modulos: dict[str, Modulo] = {}
    for archivo in sorted(SRC.rglob("*.py")):
        relativo = archivo.relative_to(RAIZ)
        nombre = ".".join(relativo.with_suffix("").parts)
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        clases: dict[str, list[str]] = {}
        funciones: list[str] = []
        imports: dict[str, list[str]] = {}
        tablas: dict[str, str] = {}
        for sentencia in arbol.body:
            if isinstance(sentencia, ast.ClassDef):
                clases[sentencia.name] = [_nombre_base(b) for b in sentencia.bases]
                for item in sentencia.body:
                    if (
                        isinstance(item, ast.Assign)
                        and _nombre_base(item.targets[0]) == "__tablename__"
                        and isinstance(item.value, ast.Constant)
                    ):
                        tablas[sentencia.name] = str(item.value.value)
            elif isinstance(sentencia, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funciones.append(sentencia.name)
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.ImportFrom) and nodo.module:
                imports.setdefault(nodo.module, []).extend(a.name for a in nodo.names)
            elif isinstance(nodo, ast.Import):
                for alias in nodo.names:
                    imports.setdefault(alias.name, [])
        doc = (ast.get_docstring(arbol) or "").strip().split("\n\n")[0].replace("\n", " ")
        modulos[nombre] = Modulo(
            nombre=nombre,
            ruta=relativo.as_posix(),
            doc=doc,
            clases=clases,
            funciones=funciones,
            imports=imports,
            rutas=_rutas_http(arbol),
            tablas=tablas,
        )
    return modulos


def _importados(modulo: Modulo, modulos: dict[str, Modulo]) -> list[tuple[Modulo, list[str]]]:
    """Módulos de `src/` que importa, resolviendo `from paquete import modulo`."""
    salida: list[tuple[Modulo, list[str]]] = []
    for destino, nombres in modulo.imports.items():
        if not destino.startswith("src"):
            continue
        sueltos = []
        for nombre in nombres:
            hijo = modulos.get(f"{destino}.{nombre}")
            if hijo:
                salida.append((hijo, []))
            else:
                sueltos.append(nombre)
        if destino in modulos and sueltos:
            salida.append((modulos[destino], sueltos))
    return salida


def _agrupar(nombre: str, reglas: Reglas) -> str:
    return next((rotulo for rotulo, patron in reglas if re.search(patron, nombre)), "Otros")


def _titulo(modulo: Modulo) -> str:
    """Nombre a mostrar: la clase principal; en casos de uso y dominio manda el archivo."""
    capa = modulo.partes[1] if len(modulo.partes) > 1 else ""
    if capa == "use_cases":
        return modulo.corto
    publicas = [c for c in modulo.clases if not c.startswith("_")]
    puertos = [c for c in publicas if c.endswith("Port")]
    if puertos:
        return puertos[0]
    if capa == "entities":
        propia = modulo.corto.replace("_", "")
        return next((c for c in publicas if c.lower() == propia), modulo.corto)
    return publicas[0] if len(publicas) == 1 else modulo.corto


def _clasificar(modulo: Modulo, patron: dict[str, object]) -> tuple[str, str] | None:
    """Devuelve (columna, grupo) de un módulo del BC, o None si no se dibuja."""
    partes = modulo.partes[1:]
    capa, corto = partes[0], modulo.corto
    if corto == "__init__":
        return None
    if capa == "entities":
        if "ports" in partes:
            return "puertos", _agrupar(corto, patron["puertos"])  # type: ignore[arg-type]
        return "dominio", _agrupar(corto, patron["dominio"])  # type: ignore[arg-type]
    if capa == "use_cases":
        return "uc", _agrupar(corto, patron["uc"])  # type: ignore[arg-type]
    if capa == "interface_adapters":
        grupos = {"controllers": "Controllers", "presenters": "Presenters"}
        return "ia", grupos.get(partes[1], "Importadores")
    carpeta = partes[1] if len(partes) > 2 else ""
    if carpeta == "api":
        return ("entrada", "Routers") if modulo.rutas else None
    if carpeta == "cli":
        return "entrada", "Línea de comandos"
    if carpeta == "adapters":
        grupo = "Adaptadores a otros BC" if corto.endswith("_in_process") else "Infraestructura"
        return "salida", grupo
    grupos = {
        "repositories": "Repositorios",
        "event_store": "Event store",
        "websockets": "WebSocket",
        "security": "Seguridad",
        "smtp": "Correo",
    }
    return ("salida", grupos[carpeta]) if carpeta in grupos else None


def _nodos_propios(bc: str, modulos: dict[str, Modulo], grafo: Grafo) -> list[Modulo]:
    patron = PATRONES[bc]
    propios = []
    for modulo in modulos.values():
        if modulo.partes[0] != bc or len(modulo.partes) < 3:
            continue
        lugar = _clasificar(modulo, patron)
        if lugar is None:
            continue
        columna, grupo = lugar
        titulo = _titulo(modulo)
        if grupo in {"Routers", "Línea de comandos"}:
            titulo = modulo.corto
        items = modulo.rutas or [c for c in modulo.clases if not c.startswith("_")]
        grafo.nodo(
            modulo.nombre,
            col=columna,
            grupo=grupo,
            t=titulo,
            file=modulo.ruta,
            d=modulo.doc,
            items=items,
        )
        propios.append(modulo)
    return propios


def _conectar_puerto(modulo: Modulo, destino: Modulo, nombres: list[str], grafo: Grafo) -> None:
    """Una implementación (clase que hereda del puerto) se dibuja como puerto → implementación."""
    bases = {base for lista in modulo.clases.values() for base in lista}
    columna = grafo.nodos[modulo.nombre]["col"]
    if columna == "salida" and bases & set(nombres):
        grafo.arista(destino.nombre, modulo.nombre, "implementa")
    else:
        grafo.arista(modulo.nombre, destino.nombre)


def _puerto_de_shared(
    modulo: Modulo, destino: Modulo, modulos: dict[str, Modulo], grafo: Grafo
) -> None:
    """Agrega un puerto de `shared/` que usa el BC y la clase de `shared/` que lo implementa."""
    grafo.nodo(
        destino.nombre,
        col="puertos",
        grupo="De shared/",
        t=_titulo(destino),
        file=destino.ruta,
        d=destino.doc,
        items=list(destino.clases),
    )
    grafo.arista(modulo.nombre, destino.nombre)
    for otro in modulos.values():
        if otro.partes[0] != "shared" or "frameworks" not in otro.partes:
            continue
        if any(set(bases) & set(destino.clases) for bases in otro.clases.values()):
            grafo.nodo(
                otro.nombre,
                col="salida",
                grupo="De shared/",
                t=_titulo(otro),
                file=otro.ruta,
                d=otro.doc,
                items=list(otro.clases),
            )
            grafo.arista(destino.nombre, otro.nombre, "implementa")


def _otro_bc(modulo: Modulo, destino: Modulo, nombres: list[str], grafo: Grafo) -> None:
    """Cruce a otro BC: permitido en adapters; los modelos ORM ajenos, solo en Analytics."""
    bc, ajeno = modulo.partes[0], destino.partes[0]
    es_orm = destino.nombre.endswith("frameworks.db.models")
    clave = f"externo:{ajeno}:{'orm' if es_orm else 'codigo'}"
    nombre = str(PATRONES[ajeno]["nombre"])
    grafo.nodo(
        clave,
        col="externos",
        grupo="Otros BC",
        t=f"BC {nombre}",
        s="modelos ORM (ADR-026)" if es_orm else "código interno",
        d=(
            "Lectura directa de modelos ORM ajenos: excepción que ADR-026 concede a Analytics."
            if es_orm
            else "Se accede a internos del proveedor: no publica una interfaz propia (AC-01)."
        ),
        items=[],
    )
    usados = grafo.nodos[clave]["items"]
    assert isinstance(usados, list)
    usados.extend(n for n in (nombres or [destino.corto]) if n not in usados)
    usados.sort()
    grafo.arista(modulo.nombre, clave)
    if "adapters" not in modulo.partes:
        grafo.nodos[modulo.nombre]["warn"] = f"Importa {ajeno} fuera de frameworks/adapters/."
    elif es_orm and bc != "analytics":
        grafo.nodos[modulo.nombre]["warn"] = "Lee modelos ORM ajenos sin ser Analytics (ADR-026)."


def _tablas(modulo: Modulo, destino: Modulo, nombres: list[str], grafo: Grafo) -> None:
    for modelo in nombres:
        tabla = destino.tablas.get(modelo)
        if tabla:
            clave = grafo.nodo(
                f"tabla:{tabla}",
                col="externos",
                grupo="Tablas PostgreSQL",
                t=tabla,
                s=modelo,
                d=f"Tabla propia del BC, definida en {destino.ruta}.",
                items=[],
            )
            grafo.arista(modulo.nombre, clave)


CAPAS = {"entities": 0, "use_cases": 1, "interface_adapters": 2, "frameworks": 3}


def _conectar(
    modulo: Modulo, modulos: dict[str, Modulo], grafo: Grafo, desviaciones: list[str]
) -> None:
    bc = modulo.partes[0]
    for destino, nombres in _importados(modulo, modulos):
        otro = destino.partes[0]
        if otro == "shared":
            if "ports" in destino.partes and grafo.nodos[modulo.nombre]["col"] in {"uc", "ia"}:
                _puerto_de_shared(modulo, destino, modulos, grafo)
            elif destino.nombre.endswith("frameworks.smtp"):
                smtp = grafo.nodo(
                    "externo:smtp",
                    col="externos",
                    grupo="Servicios",
                    t="Servidor SMTP",
                    s="vía shared/frameworks/smtp.py",
                    d="Envío de correo con smtplib.",
                    items=[],
                )
                grafo.arista(modulo.nombre, smtp)
            continue
        if otro != bc:
            if otro in PATRONES:
                _otro_bc(modulo, destino, nombres, grafo)
            continue
        origen_capa, destino_capa = modulo.partes[1], destino.partes[1]
        if CAPAS.get(destino_capa, 0) > CAPAS.get(origen_capa, 3):
            aviso = f"{origen_capa} importa {destino_capa}: {destino.ruta}"
            desviaciones.append(f"{modulo.ruta} → {aviso}")
            grafo.nodos[modulo.nombre]["warn"] = aviso
        if destino.nombre.endswith("frameworks.db.models"):
            _tablas(modulo, destino, nombres, grafo)
        elif destino.nombre in grafo.nodos:
            if "ports" in destino.partes:
                _conectar_puerto(modulo, destino, nombres, grafo)
            else:
                grafo.arista(modulo.nombre, destino.nombre)


def _consumidores(bc: str, modulos: dict[str, Modulo], grafo: Grafo) -> None:
    """Otros BC y la propia aplicación que llaman a este BC sin pasar por HTTP."""
    for modulo in modulos.values():
        ajeno = modulo.partes[0] if modulo.partes else ""
        if ajeno == bc or ajeno not in PATRONES or "adapters" not in modulo.partes:
            continue
        for destino, _ in _importados(modulo, modulos):
            if destino.partes[0] != bc or destino.nombre not in grafo.nodos:
                continue
            if grafo.nodos[destino.nombre]["col"] not in {"uc", "salida"}:
                continue
            clave = grafo.nodo(
                f"consumidor:{ajeno}",
                col="actores",
                grupo="Otros BC que llaman",
                t=f"BC {PATRONES[ajeno]['nombre']}",
                s="en proceso",
                d="Su adaptador instancia piezas de este BC.",
                items=[],
            )
            items = grafo.nodos[clave]["items"]
            assert isinstance(items, list)
            if modulo.ruta not in items:
                items.append(modulo.ruta)
            grafo.arista(clave, destino.nombre)


def _actores(bc: str, modulos: dict[str, Modulo], grafo: Grafo) -> None:
    routers = [c for c, n in grafo.nodos.items() if n["grupo"] == "Routers"]
    if routers:
        web = grafo.nodo(
            "actor:web",
            col="actores",
            grupo="Usuarios",
            t="Frontend React",
            s="HTTP con JWT",
            d="La aplicación web que consume la API del BC.",
            items=[],
        )
        for router in routers:
            grafo.arista(web, router)
    for clave in [c for c, n in grafo.nodos.items() if n["grupo"] == "Línea de comandos"]:
        operador = grafo.nodo(
            "actor:operador",
            col="actores",
            grupo="Usuarios",
            t="Operador",
            s="terminal",
            d="Quien instala y opera el sistema.",
            items=[],
        )
        grafo.arista(operador, clave)
    app = modulos["src.app"]
    prefijo = f"src.{bc}."
    if "_verificar_vencimientos_periodicamente" in app.funciones and bc == "actividad_evaluativa":
        tarea = grafo.nodo(
            "actor:verificador",
            col="entrada",
            grupo="Tarea periódica",
            t="Verificador de vencimientos",
            file=app.ruta,
            d="Tarea en segundo plano del ciclo de vida de la aplicación.",
            items=[],
        )
        grafo.arista(tarea, f"{prefijo}use_cases.verificar_vencimientos")


def construir(bc: str, modulos: dict[str, Modulo]) -> dict[str, object]:
    """Arma el modelo completo de un BC."""
    grafo = Grafo()
    desviaciones: list[str] = []
    propios = _nodos_propios(bc, modulos, grafo)
    for modulo in propios:
        _conectar(modulo, modulos, grafo, desviaciones)
    _consumidores(bc, modulos, grafo)
    _actores(bc, modulos, grafo)
    patron = PATRONES[bc]
    orden_grupos = {
        "uc": [r for r, _ in patron["uc"]],  # type: ignore[attr-defined]
        "dominio": [r for r, _ in patron["dominio"]],  # type: ignore[attr-defined]
        "puertos": [r for r, _ in patron["puertos"]] + ["De shared/"],  # type: ignore[attr-defined]
    }
    claves = ("nombre", "tipo", "patron", "adr", "vista_doc", "resumen")
    return {
        **{c: patron[c] for c in claves},
        "nodos": sorted(grafo.nodos.values(), key=lambda n: (str(n["col"]), str(n["t"]))),
        "aristas": sorted(grafo.aristas),
        "grupos": orden_grupos,
        "desviaciones": sorted(desviaciones),
        **ARQUITECTURA[bc],
    }


# Mapa de contexto. Por cada par (consumidor, proveedor): el patrón que declara la vista 20, lo que
# se observa en el adaptador y una nota. Los puertos, adaptadores y símbolos importados salen del
# código; si aparece o desaparece un cruce, la generación falla hasta actualizar esta tabla.
#
# Criterio: todos los cruces usan puerto del consumidor y adaptador (inversión de dependencia), así
# que eso no define ningún patrón. Es ACL solo si el adaptador traduce conceptos de otro modelo; es
# Conformist si el consumidor depende del modelo del proveedor; si no, es Customer-Supplier.
_ACL = "ACL"
_CF = "Conformist"
_CS = "Customer-Supplier"

RELACIONES: dict[tuple[str, str], tuple[str, str, str]] = {
    ("identidad", "notificaciones"): (
        "Customer-Supplier",
        _CS,
        "Usa un envío genérico: destinatario, asunto y cuerpo.",
    ),
    ("banco_preguntas", "identidad"): (
        "Customer-Supplier",
        _CS,
        "Dos preguntas sobre comisiones y docentes: cruzan booleanos.",
    ),
    ("actividad_evaluativa", "banco_preguntas"): (
        "Customer-Supplier",
        _ACL,
        "Convierte preguntas en corrección, contenido y niveles propios, y los errores de Banco "
        "en errores propios.",
    ),
    ("actividad_evaluativa", "identidad"): (
        "Customer-Supplier",
        _CS,
        "Cruzan ids, nombres y booleanos.",
    ),
    ("actividad_evaluativa", "notificaciones"): (
        "Customer-Supplier",
        _CS,
        "Notificaciones ofrece los avisos que este BC necesita; cruzan los datos del aviso "
        "(ADR-006).",
    ),
    ("trabajos_practicos", "identidad"): (
        "Customer-Supplier",
        _CS,
        "Pregunta por el estado y los docentes de una comisión: cruzan ids, horarios y booleanos.",
    ),
    ("trabajos_practicos", "banco_preguntas"): (
        "Customer-Supplier",
        _CS,
        "Pide el nombre de la materia.",
    ),
    ("analytics", "identidad"): (
        "Customer-Supplier",
        _CS,
        "Pide comisiones y estudiantes: cruzan ids, nombres y horarios.",
    ),
    ("analytics", "actividad_evaluativa"): (
        "Conformist",
        _CF,
        "Lee las tablas, interpreta el contenido de los eventos y reconstruye los agregados del "
        "proveedor (ADR-026). Entrega resúmenes propios, pero depende de su modelo interno.",
    ),
    ("analytics", "banco_preguntas"): (
        "Conformist",
        _CF,
        "Lee el modelo ORM de la pregunta (ADR-026): un cambio de esquema lo rompe.",
    ),
}


def _tipo_de_pieza(modulo: Modulo) -> str:
    if modulo.nombre.endswith("frameworks.db.models"):
        return "modelo ORM"
    tipos = {
        "use_cases": "caso de uso",
        "repositories": "repositorio",
        "adapters": "adaptador",
        "ports": "puerto",
        "entities": "entidad",
    }
    return next((t for parte, t in tipos.items() if parte in modulo.partes), "otro")


def relaciones(modulos: dict[str, Modulo]) -> list[dict[str, object]]:
    """Cruces entre BC leídos de los adaptadores, con el patrón curado de cada uno."""
    cruces: dict[tuple[str, str], dict[str, set[str]]] = {}
    for modulo in modulos.values():
        consumidor = modulo.partes[0] if modulo.partes else ""
        if consumidor not in PATRONES:
            continue
        for destino, nombres in _importados(modulo, modulos):
            proveedor = destino.partes[0]
            if proveedor == consumidor or proveedor not in PATRONES:
                continue
            cruce = cruces.setdefault(
                (consumidor, proveedor), {"puertos": set(), "adaptadores": set(), "usa": set()}
            )
            cruce["adaptadores"].add(modulo.ruta)
            tipo = _tipo_de_pieza(destino)
            cruce["usa"].update(f"{n} ({tipo})" for n in nombres or [destino.corto])
            for propio, simbolos in _importados(modulo, modulos):
                if propio.partes[0] == consumidor and "ports" in propio.partes:
                    cruce["puertos"].update(s for s in simbolos if s.endswith("Port"))
    if set(cruces) != set(RELACIONES):
        raise SystemExit(
            f"Actualizar RELACIONES. Sin curar: {sorted(set(cruces) - set(RELACIONES))}; "
            f"ya no existen: {sorted(set(RELACIONES) - set(cruces))}"
        )
    salida = []
    for (consumidor, proveedor), (declarado, observado, nota) in RELACIONES.items():
        cruce = cruces[(consumidor, proveedor)]
        salida.append(
            {
                "consumidor": consumidor,
                "proveedor": proveedor,
                "declarado": declarado,
                "observado": observado,
                "nota": nota,
                "datos": any(u.endswith("(modelo ORM)") for u in cruce["usa"]),
                **{clave: sorted(valor) for clave, valor in cruce.items()},
            }
        )
    return salida


def _pagina_contexto() -> str:
    return """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapa de contexto · Cognión</title>
<link rel="stylesheet" href="bc.css">
</head>
<body>
<header id="cab"></header>
<main id="principal"><svg id="mapa" role="img" aria-label="Mapa de contexto de Cognión"></svg>
<aside id="detalle"></aside></main>
<section id="relaciones"></section>
<script src="bc-datos.js"></script>
<script src="bc-contexto.js"></script>
</body>
</html>
"""


# Insignia de persistencia de cada BC en el mapa de dependencias.
PERSISTENCIA = {
    "actividad_evaluativa": ("ES", "Event Sourcing"),
    "trabajos_practicos": ("CRUD", "Estado en tablas"),
    "identidad": ("CRUD", "Estado en tablas"),
    "banco_preguntas": ("CRUD", "Estado en tablas"),
    "analytics": ("LECT", "Solo lectura"),
    "notificaciones": ("—", "Sin persistencia"),
}
CAPAS_DEL_MAPA = ["frameworks", "interface_adapters", "use_cases", "entities"]


def mapa(modulos: dict[str, Modulo]) -> dict[str, object]:
    """Archivos por capa de cada BC y de `shared/`, e imports de cada BC al Shared Kernel."""

    def capas(bc: str) -> dict[str, int]:
        return {
            capa: sum(
                1
                for m in modulos.values()
                if m.partes[:2] == [bc, capa] and m.corto != "__init__" and len(m.partes) > 2
            )
            for capa in CAPAS_DEL_MAPA
        }

    bcs = {}
    for bc in ORDEN:
        compartido: set[str] = set()
        total = 0
        for modulo in modulos.values():
            if not modulo.partes or modulo.partes[0] != bc:
                continue
            for destino, nombres in _importados(modulo, modulos):
                if destino.partes[0] == "shared":
                    total += 1
                    compartido.update(nombres or [destino.corto])
        sigla, persistencia = PERSISTENCIA[bc]
        bcs[bc] = {
            "capas": capas(bc),
            "sigla": sigla,
            "persistencia": persistencia,
            "shared": total,
            "shared_usa": sorted(compartido),
        }
    return {"bc": bcs, "shared": capas("shared")}


def _pagina_mapa() -> str:
    return """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapa de BC · Dependencias · Cognión</title>
<link rel="stylesheet" href="bc.css">
</head>
<body class="mapa-dep">
<header id="cab"></header>
<div class="presets" id="presets"></div>
<div class="barra" id="barra"></div>
<div class="barra" id="patrones"></div>
<div class="barra leyenda" id="leyenda"></div>
<main id="principal"><svg id="lienzo" role="img" aria-label="Mapa de dependencias de Cognión"></svg>
<aside id="detalle"></aside></main>
<section class="notas-mapa" id="notas-mapa"></section>
<script src="bc-datos.js"></script>
<script src="bc-mapa.js"></script>
</body>
</html>
"""


def _pagina(bc: str) -> str:
    nombre = PATRONES[bc]["nombre"]
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BC {nombre} · arquitectura</title>
<link rel="stylesheet" href="bc.css">
</head>
<body>
<header id="cab"></header>
<nav id="vistas">
<button data-vista="arquitectura">Arquitectura</button>
<button data-vista="piezas">Piezas y recorridos</button>
</nav>
<section id="arquitectura"></section>
<main id="principal"><svg id="lienzo" role="img" aria-label="Arquitectura del BC {nombre}"></svg>
<aside id="detalle"></aside></main>
<section id="notas"></section>
<script src="bc-datos.js"></script>
<script>const BC_ID = "{bc}";</script>
<script src="bc-arquitectura.js"></script>
<script src="bc-vista.js"></script>
</body>
</html>
"""


def generar() -> dict[Path, str]:
    """Contenido de todos los archivos generados."""
    modulos = leer_modulos()
    datos = {
        "orden": ORDEN,
        "estilos": ESTILOS,
        "relaciones": relaciones(modulos),
        "mapa": mapa(modulos),
        "bc": {bc: construir(bc, modulos) for bc in ORDEN},
    }
    cuerpo = json.dumps(datos, ensure_ascii=False, indent=1, sort_keys=True)
    cabecera = "// Generado por scripts/diagramas_bc.py a partir de src/. No editar a mano.\n"
    archivos = {SALIDA / "bc-datos.js": f"{cabecera}window.BCDATA = {cuerpo};\n"}
    archivos.update({SALIDA / f"{bc}.html": _pagina(bc) for bc in ORDEN})
    archivos[SALIDA / "contexto.html"] = _pagina_contexto()
    archivos[SALIDA / "dependencias.html"] = _pagina_mapa()
    return archivos


def main() -> int:
    """Escribe los archivos, o con `--check` verifica que estén al día."""
    archivos = generar()
    if "--check" in sys.argv[1:]:
        viejos = [
            ruta.name
            for ruta, texto in archivos.items()
            if not ruta.exists() or ruta.read_text(encoding="utf-8") != texto
        ]
        if viejos:
            print(f"Desactualizado: {', '.join(viejos)}. Correr scripts/diagramas_bc.py")
            return 1
        print("Diagramas al día.")
        return 0
    SALIDA.mkdir(parents=True, exist_ok=True)
    for ruta, texto in archivos.items():
        ruta.write_text(texto, encoding="utf-8")
    print(f"{len(archivos)} archivos en {SALIDA.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
