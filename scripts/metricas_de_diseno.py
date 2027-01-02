#!/usr/bin/env python3
"""Métricas de diseño del backend, por baseline.

Mide `src/` en siete categorías (tamaño, complejidad, mantenibilidad, clases, paquetes, arquitectura
limpia y verificación), guarda una instantánea en `quality/reports/metricas/diseno/BL-NNN.json` y
rearma con todas ellas `quality/reports/metricas/diseno.md` y `diseno.html` (los gráficos, en un solo
archivo que se abre sin conexión; la plantilla es `metricas_de_diseno.plantilla.html`).

CBO, WMC y LCOM se calculan con los analizadores de DesignReviewer: son los números del gate. El
acoplamiento entre paquetes sale del grafo de imports real (`grimp`, el que usa `import-linter`),
porque ArchitectAnalyst informaba `Ca = Ce = 0` hasta `quality-agents` 0.5.1 (`software_limpio#77`)
y así la serie sigue siendo comparable.

Uso:
    python scripts/metricas_de_diseno.py BL-024              mide, guarda la instantánea y el informe
    python scripts/metricas_de_diseno.py BL-023 --codigo D   mide el `src/` y `tests/` de otra carpeta
    python scripts/metricas_de_diseno.py                     solo rearma el informe

La cobertura se lee de `coverage.json` (`pytest --cov=src --cov-report=json`), si está.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import statistics
import sys
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any

import grimp
from quality_agents.designreviewer.analyzers.cbo_analyzer import CBOAnalyzer
from quality_agents.designreviewer.analyzers.lcom_analyzer import LCOMAnalyzer
from quality_agents.designreviewer.analyzers.wmc_analyzer import WMCAnalyzer
from radon.complexity import cc_rank, cc_visit
from radon.metrics import mi_rank, mi_visit
from radon.raw import analyze
from radon.visitors import Function

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = Path("quality") / "reports" / "metricas"
CAPAS = ("entities", "use_cases", "interface_adapters", "frameworks")
RAIZ_DE_SRC = "(raíz)"
PLANTILLA = Path(__file__).with_name("metricas_de_diseno.plantilla.html")

Grafo = dict[str, set[str]]


# --- Código fuente -----------------------------------------------------------------------------


def leer_fuentes(codigo: Path, carpeta: str = "src") -> dict[str, str]:
    """El texto de cada módulo, por su nombre con puntos."""
    fuentes = {}
    for ruta in sorted((codigo / carpeta).rglob("*.py")):
        partes = list(ruta.relative_to(codigo).with_suffix("").parts)
        if partes[-1] == "__init__":
            partes.pop()
        fuentes[".".join(partes)] = ruta.read_text(encoding="utf-8")
    return fuentes


def contextos_de(modulos: set[str]) -> set[str]:
    """Las carpetas de `src/` organizadas en capas."""
    partes = [m.split(".") for m in modulos]
    return {p[1] for p in partes if len(p) > 2 and p[2] in CAPAS}


def paquete_de(modulo: str, contextos: set[str]) -> str:
    """Paquete de un módulo: `contexto.capa`, `contexto.publico` o lo que cuelga directo de `src/`.

    Los módulos sueltos (`app`, `settings`) van cada uno por su lado: juntarlos inventaría ciclos,
    porque uno depende de todos y del otro dependen todos.
    """
    partes = modulo.split(".")[1:]
    if not partes:
        return RAIZ_DE_SRC
    return ".".join(partes[:2]) if partes[0] in contextos else partes[0]


# --- Métricas de módulos y clases ----------------------------------------------------------------


def distribucion(valores: list[int]) -> dict[str, float]:
    """Máximo, mediana y percentil 90."""
    if not valores:
        return {"max": 0, "mediana": 0, "p90": 0}
    ordenados = sorted(valores)
    return {
        "max": ordenados[-1],
        "mediana": statistics.median(ordenados),
        "p90": ordenados[max(0, -(-9 * len(ordenados) // 10) - 1)],
    }


def medir_tamano(fuentes: dict[str, str]) -> dict[str, int]:
    """Archivos, líneas de código (SLOC) y clases."""
    return {
        "archivos": len(fuentes),
        "sloc": sum(analyze(texto).sloc for texto in fuentes.values()),
        "clases": sum(len(clases_de(texto)) for texto in fuentes.values()),
    }


def medir_complejidad(fuentes: dict[str, str]) -> dict[str, Any]:
    """Complejidad ciclomática por función o método."""
    funciones = [
        (bloque.complexity, f"{modulo}:{bloque.fullname}")
        for modulo, texto in fuentes.items()
        for bloque in cc_visit(texto)
        if isinstance(bloque, Function)
    ]
    valores = [cc for cc, _ in funciones]
    return {
        "funciones": len(valores),
        **distribucion(valores),
        "promedio": round(statistics.mean(valores), 2) if valores else 0,
        "conteo": {str(k): n for k, n in sorted(Counter(valores).items())},
        "rangos": dict(sorted(Counter(cc_rank(cc) for cc in valores).items())),
        "mayores": sorted(funciones, key=lambda f: (-f[0], f[1]))[:5],
    }


def medir_mantenibilidad(fuentes: dict[str, str]) -> dict[str, Any]:
    """Índice de mantenibilidad (0 a 100) por módulo."""
    valores = [(round(mi_visit(texto, multi=True), 1), m) for m, texto in fuentes.items()]
    return {
        "min": min(v for v, _ in valores),
        "mediana": round(statistics.median(v for v, _ in valores), 1),
        "rangos": dict(sorted(Counter(mi_rank(v) for v, _ in valores).items())),
        "menores": sorted(valores)[:5],
    }


def clases_de(texto: str) -> list[ast.ClassDef]:
    """Las clases de un módulo, también las anidadas."""
    return [n for n in ast.walk(ast.parse(texto)) if isinstance(n, ast.ClassDef)]


def _nombre(expresion: ast.expr) -> str:
    if isinstance(expresion, ast.Subscript):
        return _nombre(expresion.value)
    if isinstance(expresion, ast.Attribute):
        return expresion.attr
    return expresion.id if isinstance(expresion, ast.Name) else ""


def es_abstracta(clase: ast.ClassDef) -> bool:
    """Si es un `ABC`, un `Protocol` o tiene algún método abstracto."""
    bases = {_nombre(b) for b in clase.bases} | {_nombre(k.value) for k in clase.keywords}
    return bool(bases & {"ABC", "ABCMeta", "Protocol"}) or any(
        "abstractmethod" in {_nombre(d) for d in nodo.decorator_list}
        for nodo in clase.body
        if isinstance(nodo, ast.FunctionDef | ast.AsyncFunctionDef)
    )


def profundidad_de_herencia(fuentes: dict[str, str]) -> dict[tuple[str, str], int]:
    """DIT de cada clase, siguiendo la herencia entre módulos.

    Sin bases vale 1 y una base ajena a `src/` cuenta como un nivel, igual que en DesignReviewer
    (que solo mira dentro de cada archivo).
    """
    bases: dict[tuple[str, str], list[str]] = {}
    importados: dict[tuple[str, str], tuple[str, str]] = {}
    for modulo, texto in fuentes.items():
        for nodo in ast.walk(ast.parse(texto)):
            if isinstance(nodo, ast.ClassDef):
                bases[(modulo, nodo.name)] = [n for b in nodo.bases if (n := _nombre(b))]
            elif isinstance(nodo, ast.ImportFrom) and nodo.module:
                for alias in nodo.names:
                    origen = (nodo.module, alias.name)
                    importados[(modulo, alias.asname or alias.name)] = origen

    def dit(clase: tuple[str, str], camino: frozenset[tuple[str, str]]) -> int:
        while clase not in bases and clase in importados and clase not in camino:
            camino |= {clase}
            clase = importados[clase]
        if clase not in bases or clase in camino:
            return 1
        modulo, _ = clase
        return 1 + max((dit((modulo, b), camino | {clase}) for b in bases[clase]), default=0)

    return {clase: dit(clase, frozenset()) for clase in bases}


def medir_clases(fuentes: dict[str, str]) -> dict[str, Any]:
    """WMC, CBO, LCOM4 y DIT de todas las clases."""
    cbo, lcom, wmc = CBOAnalyzer(), LCOMAnalyzer(), WMCAnalyzer()
    valores: dict[str, list[tuple[int, str]]] = {"wmc": [], "cbo": [], "lcom": [], "dit": []}
    for modulo, texto in fuentes.items():
        valores["wmc"] += [(v, f"{modulo}:{c}") for c, v in wmc._calcular_wmc(texto).items()]
        for clase in clases_de(texto):
            donde = f"{modulo}:{clase.name}"
            valores["cbo"].append((len(cbo._calcular_cbo(clase)), donde))
            valores["lcom"].append((lcom._calcular_lcom(clase), donde))
    valores["dit"] = [(v, f"{m}:{c}") for (m, c), v in profundidad_de_herencia(fuentes).items()]
    return {
        metrica: {
            **distribucion([v for v, _ in lista]),
            "conteo": {str(k): n for k, n in sorted(Counter(v for v, _ in lista).items())},
            "mayores": sorted(lista, key=lambda x: (-x[0], x[1]))[:5],
        }
        for metrica, lista in valores.items()
    }


# --- Métricas de paquetes ------------------------------------------------------------------------


def grafo_de_imports(codigo: Path) -> tuple[Grafo, Grafo]:
    """Lee los imports entre módulos de `src/` y los paquetes de terceros que usa cada uno."""
    sys.path.insert(0, str(codigo))
    try:
        grafo = grimp.build_graph("src", include_external_packages=True, cache_dir=None)
    finally:
        sys.path.remove(str(codigo))
    internos: Grafo = {}
    externos: Grafo = {}
    for modulo in grafo.modules:
        if modulo.split(".")[0] != "src":
            continue
        destinos = grafo.find_modules_directly_imported_by(modulo)
        internos[modulo] = {d for d in destinos if d.split(".")[0] == "src"}
        externos[modulo] = {
            d for d in destinos - internos[modulo] if d.split(".")[0] not in sys.stdlib_module_names
        }
    return internos, externos


def agrupar(grafo: Grafo, grupo: dict[str, str]) -> Grafo:
    """El grafo entre grupos de módulos, sin dependencias de un grupo consigo mismo."""
    agrupado: Grafo = {g: set() for g in grupo.values()}
    for modulo, destinos in grafo.items():
        agrupado[grupo[modulo]] |= {grupo[d] for d in destinos} - {grupo[modulo]}
    return agrupado


def ciclos(grafo: Grafo) -> list[list[str]]:
    """Los grupos de nodos que dependen unos de otros en círculo."""

    def alcanza(origen: str) -> set[str]:
        vistos: set[str] = set()
        pendientes = [origen]
        while pendientes:
            nuevos = grafo[pendientes.pop()] - vistos
            vistos |= nuevos
            pendientes += nuevos
        return vistos

    alcance = {nodo: alcanza(nodo) for nodo in grafo}
    grupos = {
        tuple(sorted(m for m in alcance[n] if n in alcance[m])) for n in grafo if n in alcance[n]
    }
    return [list(grupo) for grupo in sorted(grupos)]


def acoplamiento(grafo: Grafo, abstractas: Counter[str], clases: Counter[str]) -> dict[str, Any]:
    """Ca, Ce, I, A y D' (`|A + I - 1|`, normalizada de 0 a 1) de cada paquete."""
    filas = {}
    for paquete, destinos in sorted(grafo.items()):
        ca = sum(paquete in otros for otros in grafo.values())
        ce = len(destinos)
        i = ce / (ca + ce) if ca + ce else None
        a = abstractas[paquete] / clases[paquete] if clases[paquete] else None
        filas[paquete] = {
            "ca": ca,
            "ce": ce,
            "i": None if i is None else round(i, 2),
            "a": None if a is None else round(a, 2),
            "d": None if i is None or a is None else round(abs(a + i - 1), 2),
        }
    return filas


def medir_paquetes(fuentes: dict[str, str], internos: Grafo) -> dict[str, Any]:
    """Acoplamiento entre paquetes (`contexto.capa`) y ciclos en tres niveles."""
    contextos = contextos_de(set(internos))
    paquete = {m: paquete_de(m, contextos) for m in internos}
    contexto = {m: p.split(".")[0] for m, p in paquete.items()}
    clases: Counter[str] = Counter()
    abstractas: Counter[str] = Counter()
    for modulo, texto in fuentes.items():
        definidas = clases_de(texto)
        clases[paquete[modulo]] += len(definidas)
        abstractas[paquete[modulo]] += sum(es_abstracta(c) for c in definidas)
    # Los `__init__` de `src/` y de cada contexto no son un paquete con contenido propio.
    entre_paquetes = {
        p: d
        for p, d in agrupar(internos, paquete).items()
        if p not in contextos | {RAIZ_DE_SRC} or d or clases[p]
    }
    return {
        "paquetes": acoplamiento(entre_paquetes, abstractas, clases),
        "contextos": {
            c: sorted(d) for c, d in sorted(agrupar(internos, contexto).items()) if c in contextos
        },
        "ciclos": {
            "modulos": ciclos(internos),
            "paquetes": ciclos(entre_paquetes),
            "contextos": ciclos(agrupar(internos, contexto)),
        },
    }


# --- Arquitectura limpia y verificación ----------------------------------------------------------


def medir_arquitectura(fuentes: dict[str, str], internos: Grafo, externos: Grafo) -> dict[str, Any]:
    """Conteo de piezas por capa, violaciones de capas y pureza del dominio."""
    contextos = contextos_de(set(internos))
    paquete = {m: paquete_de(m, contextos) for m in internos}

    def capa(modulo: str) -> int | None:
        nombre = paquete[modulo].split(".")[-1]
        return CAPAS.index(nombre) if nombre in CAPAS else None

    violaciones = [
        f"{origen} -> {destino}"
        for origen, destinos in sorted(internos.items())
        for destino in sorted(destinos)
        if (desde := capa(origen)) is not None
        and (hasta := capa(destino)) is not None
        and paquete[origen].split(".")[0] == paquete[destino].split(".")[0]
        and hasta > desde
    ]
    dominio = [m for m in internos if capa(m) == 0]
    puros = [m for m in dominio if not externos[m]]
    piezas: Counter[str] = Counter()
    for modulo, texto in fuentes.items():
        nivel, ruta = capa(modulo), modulo.split(".")
        for clase in clases_de(texto):
            if nivel == 0 and "ports" in ruta:
                piezas["puertos"] += es_abstracta(clase)
            elif nivel == 0 and ruta[-1] != "errors":
                piezas["entidades"] += 1
            elif nivel == 1:
                piezas["casos_de_uso"] += clase.name.endswith("UseCase")
            elif nivel == 3 and "adapters" in ruta:
                piezas["adaptadores"] += 1
            elif nivel == 3 and "repositories" in ruta:
                piezas["repositorios"] += 1
    return {
        **{p: piezas[p] for p in ("casos_de_uso", "entidades", "puertos")},
        **{p: piezas[p] for p in ("adaptadores", "repositorios")},
        "violaciones_de_capas": violaciones,
        "pureza_del_dominio": round(100 * len(puros) / len(dominio), 1) if dominio else None,
        "dominio_con_terceros": sorted(set(dominio) - set(puros)),
    }


def leer_cobertura(codigo: Path, fuentes: dict[str, str]) -> dict[str, Any] | None:
    """Cobertura por capa desde `coverage.json`; `None` si no está o no es de este código."""
    archivo = codigo / "coverage.json"
    if not archivo.exists():
        return None
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    contextos = contextos_de(set(fuentes))
    sentencias: Counter[str] = Counter()
    cubiertas: Counter[str] = Counter()
    medidos = set()
    for ruta, medida in datos["files"].items():
        modulo = re.sub(r"\.__init__$", "", ruta.removesuffix(".py").replace("/", "."))
        medidos.add(modulo)
        nombre = paquete_de(modulo, contextos).split(".")[-1]
        for grupo in ("total", nombre if nombre in CAPAS else "otros"):
            sentencias[grupo] += medida["summary"]["num_statements"]
            cubiertas[grupo] += medida["summary"]["covered_lines"]
    if medidos != set(fuentes):
        print("coverage.json no corresponde a este código: se omite.", file=sys.stderr)
        return None
    return {
        "fecha": datos["meta"]["timestamp"][:10],
        **{
            grupo: round(100 * cubiertas[grupo] / sentencias[grupo], 2)
            for grupo in ("total", *CAPAS)
            if sentencias[grupo]
        },
    }


def medir(codigo: Path) -> dict[str, Any]:
    """La instantánea completa del código de una carpeta."""
    fuentes = leer_fuentes(codigo)
    internos, externos = grafo_de_imports(codigo)
    if set(internos) != set(fuentes):
        diferencia = ", ".join(sorted(set(internos) ^ set(fuentes)))
        raise ValueError(f"El grafo de imports no coincide con los archivos: {diferencia}")
    tamano = medir_tamano(fuentes)
    sloc_tests = sum(analyze(t).sloc for t in leer_fuentes(codigo, "tests").values())
    return {
        "tamano": tamano,
        "complejidad": medir_complejidad(fuentes),
        "mantenibilidad": medir_mantenibilidad(fuentes),
        "clases": medir_clases(fuentes),
        "acoplamiento": medir_paquetes(fuentes, internos),
        "arquitectura": medir_arquitectura(fuentes, internos, externos),
        "verificacion": {
            "cobertura": leer_cobertura(codigo, fuentes),
            "sloc_tests": sloc_tests,
            "tests_por_codigo": round(sloc_tests / tamano["sloc"], 2),
        },
    }


# --- Informe -------------------------------------------------------------------------------------


def leer_advertencias(raiz: Path) -> dict[str, dict[str, Any]]:
    """Por baseline: archivos y advertencias de DesignReviewer, en total y por analizador."""
    resultado = {}
    carpeta = raiz / "quality" / "reports" / "designreviewer"
    for ruta in sorted(carpeta.glob("BL-*-designreviewer.json")):
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        hallazgos = datos["results"]
        if isinstance(hallazgos, dict):
            hallazgos = [h for lista in hallazgos.values() for h in lista]
        resultado[ruta.name[:6]] = {
            "archivos": datos["summary"]["total_files"],
            "total": datos["summary"]["warnings"],
            "bloqueantes": datos["summary"]["blocking_issues"],
            "tipos": Counter(h["analyzer"].removesuffix("Analyzer") for h in hallazgos),
        }
    return resultado


def leer_umbrales(raiz: Path) -> dict[str, int]:
    """Los topes del proyecto para las métricas de clases y de función."""
    herramientas = tomllib.loads((raiz / "pyproject.toml").read_text(encoding="utf-8"))["tool"]
    diseno = herramientas["designreviewer"]
    return {
        "cc": herramientas["codeguard"]["max_cyclomatic_complexity"],
        "wmc": diseno["max_wmc"],
        "cbo": diseno["max_cbo"],
        "lcom": diseno.get("max_lcom", 1),
        "dit": diseno.get("max_dit", 5),
    }


def _celda(valor: Any) -> str:
    if valor is None:
        return "—"
    return str(valor).replace(".", ",") if isinstance(valor, float) else str(valor)


def _tabla(encabezado: list[str], filas: list[list[Any]]) -> list[str]:
    lineas = ["| " + " | ".join(encabezado) + " |", "|" + "---|" * len(encabezado)]
    return [*lineas, *("| " + " | ".join(map(_celda, fila)) + " |" for fila in filas), ""]


def _evolucion(instantaneas: dict[str, dict[str, Any]]) -> list[str]:
    filas = []
    for baseline, m in instantaneas.items():
        paquetes = [p["d"] for p in m["acoplamiento"]["paquetes"].values() if p["d"] is not None]
        filas.append(
            [
                baseline,
                m["tamano"]["archivos"],
                m["tamano"]["sloc"],
                m["complejidad"]["promedio"],
                m["complejidad"]["max"],
                m["mantenibilidad"]["min"],
                m["clases"]["cbo"]["max"],
                m["clases"]["wmc"]["max"],
                round(statistics.mean(paquetes), 2),
                len(m["acoplamiento"]["ciclos"]["modulos"]),
                len(m["acoplamiento"]["ciclos"]["contextos"]),
                len(m["arquitectura"]["violaciones_de_capas"]),
                m["verificacion"]["tests_por_codigo"],
            ]
        )
    encabezado = ["Baseline", "Archivos", "SLOC", "CC media", "CC máx.", "MI mín.", "CBO máx."]
    encabezado += [
        "WMC máx.",
        "D' media",
        "Ciclos entre módulos",
        "Ciclos entre contextos",
        "Violaciones de capas",
        "Tests/código",
    ]
    return ["## Evolución", "", *_tabla(encabezado, filas)]


def _advertencias(advertencias: dict[str, dict[str, Any]]) -> list[str]:
    tipos = sorted({t for a in advertencias.values() for t in a["tipos"]})
    filas = [
        [
            baseline,
            a["bloqueantes"],
            a["total"],
            round(100 * a["total"] / a["archivos"], 1),
            *[a["tipos"][t] for t in tipos],
        ]
        for baseline, a in advertencias.items()
    ]
    return [
        "## Advertencias de DesignReviewer",
        "",
        "La baja de `BL-018` a `BL-019` incluye un cambio de umbrales (`IQ-02`: método largo de 20 a "
        "40 líneas y Demeter de 1 a 2): no es toda mejora del código.",
        "",
        *_tabla(["Baseline", "Bloqueantes", "Total", "Cada 100 archivos", *tipos], filas),
    ]


def _clases(m: dict[str, Any], umbrales: dict[str, int]) -> list[str]:
    catalogo = {"wmc": 20, "cbo": 5, "lcom": 1, "dit": 5}
    nombres = {"wmc": "WMC", "cbo": "CBO", "lcom": "LCOM4", "dit": "DIT"}

    def sobre(metrica: str, tope: int) -> int:
        return sum(n for v, n in m["clases"][metrica]["conteo"].items() if int(v) > tope)

    filas = [
        [
            nombres[k],
            m["clases"][k]["mediana"],
            m["clases"][k]["p90"],
            m["clases"][k]["max"],
            f"{sobre(k, umbrales[k])} (> {umbrales[k]})",
            f"{sobre(k, catalogo[k])} (> {catalogo[k]})",
            f"`{m['clases'][k]['mayores'][0][1].removeprefix('src.')}`",
        ]
        for k in nombres
    ]
    encabezado = ["Métrica", "Mediana", "P90", "Máx.", "Sobre el tope del proyecto"]
    return [
        "## Clases: cohesión, acoplamiento y herencia",
        "",
        "CBO, WMC y LCOM4 usan los analizadores de DesignReviewer. DIT sigue la herencia entre "
        "módulos; una clase sin bases vale 1.",
        "",
        *_tabla([*encabezado, "Sobre el valor de catálogo", "La mayor"], filas),
    ]


def _paquetes(m: dict[str, Any]) -> list[str]:
    acoplado = m["acoplamiento"]
    filas = [
        [f"`{nombre}`", p["ca"], p["ce"], p["i"], p["a"], p["d"]]
        for nombre, p in acoplado["paquetes"].items()
    ]
    lineas = [
        "## Paquetes",
        "",
        "Un paquete es una capa de un contexto. `Ca` y `Ce` cuentan paquetes que dependen de él y de "
        "los que depende; `I = Ce / (Ca + Ce)`; `A` es la proporción de clases abstractas; "
        "`D' = |A + I - 1|`. En Clean Architecture se espera que `I` crezca hacia afuera. Un "
        "`entities` con `D'` alta no es un defecto por sí solo: es concreto y estable a propósito.",
        "",
        *_tabla(["Paquete", "Ca", "Ce", "I", "A", "D'"], filas),
        "### Entre contextos",
        "",
        *_tabla(
            ["Contexto", "Depende de"],
            [[f"`{c}`", ", ".join(d) or "—"] for c, d in acoplado["contextos"].items()],
        ),
        "### Ciclos",
        "",
    ]
    for nivel, titulo in (
        ("modulos", "módulos"),
        ("paquetes", "paquetes"),
        ("contextos", "contextos"),
    ):
        grupos = acoplado["ciclos"][nivel]
        lineas.append(f"- Entre {titulo}: {len(grupos)}")
        lineas += [f"  - {', '.join(f'`{n}`' for n in grupo)}" for grupo in grupos]
    return [*lineas, ""]


def _arquitectura(m: dict[str, Any]) -> list[str]:
    a = m["arquitectura"]
    return [
        "## Arquitectura limpia",
        "",
        *_tabla(
            ["Casos de uso", "Entidades", "Puertos", "Adaptadores", "Repositorios"],
            [
                [
                    a[k]
                    for k in ("casos_de_uso", "entidades", "puertos", "adaptadores", "repositorios")
                ]
            ],
        ),
        "«Entidades» son las clases de `entities/` sin puertos ni errores: incluye eventos y objetos "
        "de valor.",
        "",
        f"- Violaciones de capas: {len(a['violaciones_de_capas'])}",
        *[f"  - `{v}`" for v in a["violaciones_de_capas"]],
        f"- Módulos de `entities/` sin dependencias de terceros: {_celda(a['pureza_del_dominio'])} %",
        *[f"  - Con terceros: `{v}`" for v in a["dominio_con_terceros"]],
        "",
    ]


def _verificacion(m: dict[str, Any]) -> list[str]:
    v = m["verificacion"]
    lineas = ["## Verificación", ""]
    if v["cobertura"]:
        c = v["cobertura"]
        lineas += [
            f"Cobertura de sentencias (medida el {c['fecha']}):",
            "",
            *_tabla(["Total", *(f"`{k}`" for k in CAPAS)], [[c.get(k) for k in ("total", *CAPAS)]]),
        ]
    else:
        lineas += ["Sin `coverage.json` de este código: no se informa la cobertura.", ""]
    por_codigo = _celda(v["tests_por_codigo"])
    return [*lineas, f"SLOC de tests: {v['sloc_tests']} ({por_codigo} por línea de código).", ""]


def informe(
    instantaneas: dict[str, dict[str, Any]],
    advertencias: dict[str, dict[str, Any]],
    umbrales: dict[str, int],
) -> str:
    """El informe en Markdown: evolución y detalle de la última baseline."""
    ultima = max(instantaneas)
    m = instantaneas[ultima]
    cc, mi = m["complejidad"], m["mantenibilidad"]

    def rangos(valores: dict[str, int]) -> str:
        return " · ".join(f"{rango}: {n}" for rango, n in valores.items())

    lineas = [
        "# Métricas de diseño",
        "",
        "> Generado por `scripts/metricas_de_diseno.py`. No editar a mano.",
        "",
        f"Backend (`src/`). El detalle es de `{ultima}`; las instantáneas están en `diseno/`. "
        "Es un informe: lo que bloquea son los gates (DesignReviewer, su trinquete e `import-linter`).",
        "",
        *_evolucion(instantaneas),
        *_advertencias(advertencias),
        f"# Detalle de {ultima}",
        "",
        "## Tamaño, complejidad y mantenibilidad",
        "",
        f"- **Tamaño:** {m['tamano']['archivos']} archivos, {m['tamano']['sloc']} SLOC, "
        f"{m['tamano']['clases']} clases y {cc['funciones']} funciones o métodos.",
        f"- **Complejidad ciclomática:** media {_celda(cc['promedio'])}, P90 {cc['p90']}, máxima "
        f"{cc['max']} (tope {umbrales['cc']}). Rangos: {rangos(cc['rangos'])}.",
        f"- **Índice de mantenibilidad** (0 a 100; rango A desde 20): mediana "
        f"{_celda(mi['mediana'])}, mínimo {_celda(mi['min'])}. Rangos: {rangos(mi['rangos'])}.",
        "",
        *_tabla(
            ["Función más compleja", "CC", "Módulo menos mantenible", "MI"],
            [
                [f"`{f.removeprefix('src.')}`", v, f"`{modulo.removeprefix('src.')}`", indice]
                for (v, f), (indice, modulo) in zip(cc["mayores"], mi["menores"], strict=False)
            ],
        ),
        *_clases(m, umbrales),
        *_paquetes(m),
        *_arquitectura(m),
        *_verificacion(m),
    ]
    return "\n".join(lineas).rstrip() + "\n"


def pagina(
    instantaneas: dict[str, dict[str, Any]],
    advertencias: dict[str, dict[str, Any]],
    umbrales: dict[str, int],
) -> str:
    """Los gráficos: la plantilla HTML con los datos incrustados."""
    datos = json.dumps(
        {"instantaneas": instantaneas, "advertencias": advertencias, "umbrales": umbrales},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    # `</` cerraría el `<script>` que contiene los datos.
    return PLANTILLA.read_text(encoding="utf-8").replace("__DATOS__", datos.replace("</", "<\\/"))


def main(argumentos: list[str] | None = None) -> int:
    """Mide si se pide una baseline y rearma el informe."""
    analizador = argparse.ArgumentParser(description="Métricas de diseño de Cognión.")
    analizador.add_argument("baseline", nargs="?", help="BL-NNN que se mide")
    analizador.add_argument("--codigo", type=Path, default=RAIZ, help="carpeta con `src/`")
    analizador.add_argument("--raiz", type=Path, default=RAIZ, help="repositorio donde se escribe")
    opciones = analizador.parse_args(argumentos)
    salida = opciones.raiz / CARPETA
    (salida / "diseno").mkdir(parents=True, exist_ok=True)
    if opciones.baseline:
        if not re.fullmatch(r"BL-\d{3}", opciones.baseline):
            analizador.error("la baseline se escribe BL-NNN")
        datos = json.dumps(medir(opciones.codigo.resolve()), ensure_ascii=False, indent=2) + "\n"
        (salida / "diseno" / f"{opciones.baseline}.json").write_text(datos, encoding="utf-8")
    instantaneas = {
        ruta.stem: json.loads(ruta.read_text(encoding="utf-8"))
        for ruta in sorted((salida / "diseno").glob("BL-*.json"))
    }
    if not instantaneas:
        print("No hay instantáneas: indicá una baseline (BL-NNN).", file=sys.stderr)
        return 1
    datos_del_informe = (
        instantaneas,
        leer_advertencias(opciones.raiz),
        leer_umbrales(opciones.raiz),
    )
    (salida / "diseno.md").write_text(informe(*datos_del_informe), encoding="utf-8")
    (salida / "diseno.html").write_text(pagina(*datos_del_informe), encoding="utf-8")
    print(f"Escrito en {salida}: diseno.md y diseno.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
