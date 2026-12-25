#!/usr/bin/env python3
"""Métricas del proceso: tiempos de `implement-us` y causa de los ajustes (`PR-01`, `PR-05`).

Lee los trackers de `.claude/tracking/`, las especificaciones de `docs/specs/` y la tabla
`docs/specs/ajustes/ajustes-por-causa.csv`, y escribe `implement-us-tiempos.json` y
`implement-us-tiempos.md` en `quality/reports/metricas/`.

Uso: `python3 scripts/metricas_de_proceso.py` (sin dependencias fuera de la biblioteca estándar).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]

CAUSAS = {
    "especificacion": "Especificación incompleta",
    "ux": "Diseño de UX",
    "integracion": "Integración o entorno",
    "regresion": "Regresión",
    "mejora": "Mejora (no corrige un defecto)",
}
# Fases que toda historia recorre aunque no lleve BDD ni tests nuevos.
FASES_MINIMAS = {0, 2, 3, 7, 9}
# Una jornada: un tracker que dura más quedó abierto.
MINUTOS_DE_UNA_JORNADA = 8 * 60
# Historias cuyo número no coincide con la iteración en que se hicieron.
OTRA_ITERACION = {f"US-1.1.{n}": "Inc1-Iter2" for n in range(6, 10)}


# El plan de mejoras sobre `v1.1.0` (`US-MF-NN`) no es un incremento: se agrupa aparte, al final.
ETIQUETA_MEJORAS = "Mejoras"
GRUPO_MEJORAS = 99
# Las correctivas de la revisión técnica (`US-RT-NN`) tampoco son un incremento.
ETIQUETA_CORRECTIVA = "Correctiva"
GRUPO_CORRECTIVA = 100
# Versión en que salió cada correctiva (`BL-021` a `BL-024`).
VERSION_DE_CORRECTIVA = {
    **dict.fromkeys(("US-RT-01", "US-RT-02", "US-RT-03", "US-RT-04"), "v1.2.1"),
    **dict.fromkeys(("US-RT-05", "US-RT-06", "US-RT-07"), "v1.2.2"),
    **dict.fromkeys(("US-RT-08", "US-RT-10", "US-RT-11"), "v1.2.3"),
    "US-RT-09": "v1.3.0",
}


def leer_ajustes(raiz: Path) -> dict[str, dict[str, str]]:
    """La tabla de ajustes por causa, una fila por `US-ADJ-NN`.

    Levanta `ValueError` si una especificación de ajuste no tiene fila, si una fila no tiene
    especificación o si la causa no es una de `CAUSAS`.
    """
    carpeta = raiz / "docs" / "specs" / "ajustes"
    with (carpeta / "ajustes-por-causa.csv").open(encoding="utf-8", newline="") as archivo:
        filas = {fila["id"]: fila for fila in csv.DictReader(archivo)}
    especificados = {ruta.stem for ruta in carpeta.glob("US-ADJ-*.md")}
    errores = [
        f"{i}: sin fila en ajustes-por-causa.csv" for i in sorted(especificados - set(filas))
    ]
    errores += [f"{i}: fila sin especificación" for i in sorted(set(filas) - especificados)]
    errores += [
        f"{i}: causa desconocida {fila['causa']!r}"
        for i, fila in sorted(filas.items())
        if fila["causa"] not in CAUSAS
    ]
    if errores:
        raise ValueError("\n".join(errores))
    return filas


def ubicar(us_id: str, ajustes: dict[str, dict[str, str]]) -> tuple[str, str]:
    """Incremento e iteración de una historia."""
    if us_id in ajustes:
        return ajustes[us_id]["incremento"], ajustes[us_id]["iteracion"]
    if re.fullmatch(r"US-MF-\d+[a-z]?", us_id):
        return ETIQUETA_MEJORAS, "Mejoras-v1.2.0"
    if re.fullmatch(r"US-RT-\d+", us_id):
        version = VERSION_DE_CORRECTIVA.get(us_id)
        return ETIQUETA_CORRECTIVA, f"Correctiva-{version}" if version else ETIQUETA_CORRECTIVA
    partes = re.fullmatch(r"US-(\d+)\.(\d+)\.\d+", us_id)
    if partes is None:
        raise ValueError(f"{us_id}: no se puede deducir su incremento")
    incremento, iteracion = partes.groups()
    return f"Inc{incremento}", OTRA_ITERACION.get(us_id, f"Inc{incremento}-Iter{iteracion}")


def leer_historias(raiz: Path, ajustes: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    """Una entrada por tracker cerrado, en orden de inicio."""
    historias = []
    for ruta in (raiz / ".claude" / "tracking").glob("*-tracking.json"):
        tracker = json.loads(ruta.read_text(encoding="utf-8"))
        if not tracker["timeline"].get("completed_at"):
            continue
        us_id = tracker["metadata"]["us_id"]
        fases = tracker["phases"]
        numeros = {
            f["phase_number"] for f in (fases.values() if isinstance(fases, dict) else fases)
        }
        incremento, iteracion = ubicar(us_id, ajustes)
        historias.append(
            {
                "id": us_id,
                "title": tracker["metadata"]["us_title"],
                "points": tracker["metadata"]["us_points"],
                "seconds": tracker["timeline"]["effective_seconds"],
                "start": tracker["timeline"]["started_at"],
                "inc": incremento,
                "iter": iteracion,
                "parcial": not FASES_MINIMAS <= numeros,
            }
        )
    return sorted(historias, key=lambda h: str(h["start"]))


def resumir(historias: list[dict[str, Any]]) -> dict[str, Any]:
    """Estadísticas en minutos (total en horas)."""
    minutos = [h["seconds"] / 60 for h in historias]
    cuartiles = statistics.quantiles(minutos, n=4) if len(minutos) > 1 else minutos * 3
    return {
        "n": len(minutos),
        "mean": round(statistics.mean(minutos), 1),
        "median": round(statistics.median(minutos), 1),
        "stdev": round(statistics.stdev(minutos), 1) if len(minutos) > 1 else 0.0,
        "min": round(min(minutos), 1),
        "max": round(max(minutos), 1),
        "q1": round(cuartiles[0], 1),
        "q3": round(cuartiles[2], 1),
        "total_h": round(sum(minutos) / 60, 1),
        "min_id": min(historias, key=lambda h: h["seconds"])["id"],
        "max_id": max(historias, key=lambda h: h["seconds"])["id"],
        "parciales": sum(h["parcial"] for h in historias),
    }


def numero_de_incremento(etiqueta: str) -> int:
    """El incremento al que pertenece una etiqueta (`SP-ADJ` fue el ajuste del 2)."""
    if etiqueta == "SP-ADJ":
        return 2
    if etiqueta == ETIQUETA_MEJORAS:
        return GRUPO_MEJORAS
    if etiqueta == ETIQUETA_CORRECTIVA:
        return GRUPO_CORRECTIVA
    partes = re.match(r"Inc(\d+)", etiqueta)
    if partes is None:
        raise ValueError(f"Etiqueta de incremento desconocida: {etiqueta!r}")
    return int(partes.group(1))


def ajustes_por_incremento(raiz: Path, ajustes: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    """Por incremento: historias especificadas, ajustes y ajustes por causa."""
    especificadas: Counter[int] = Counter()
    for carpeta in (raiz / "docs" / "specs").glob("inc*"):
        especificadas[int(carpeta.name.removeprefix("inc"))] += len(list(carpeta.glob("US-*.md")))
    causas: dict[int, Counter[str]] = {}
    for fila in ajustes.values():
        causas.setdefault(numero_de_incremento(fila["incremento"]), Counter())[fila["causa"]] += 1
    filas = []
    for numero in sorted(set(especificadas) | set(causas)):
        del_incremento = causas.get(numero, Counter())
        total = especificadas[numero] + sum(del_incremento.values())
        filas.append(
            {
                "incremento": numero,
                "especificaciones": total,
                "ajustes": sum(del_incremento.values()),
                "defectos": sum(n for causa, n in del_incremento.items() if causa != "mejora"),
                **{causa: del_incremento[causa] for causa in CAUSAS},
            }
        )
    return filas


def _tabla(encabezado: list[str], filas: list[list[Any]]) -> list[str]:
    lineas = ["| " + " | ".join(encabezado) + " |", "|" + "---|" * len(encabezado)]
    return lineas + ["| " + " | ".join(str(c) for c in fila) + " |" for fila in filas]


def _porcentaje(parte: int, total: int) -> str:
    return f"{parte} ({round(100 * parte / total)} %)" if total else "0"


def informe(historias: list[dict[str, Any]], por_incremento: list[dict[str, Any]]) -> str:
    """El informe en Markdown."""
    resumen = resumir(historias)
    por_inc: dict[int, list[dict[str, Any]]] = {}
    for historia in historias:
        por_inc.setdefault(numero_de_incremento(historia["inc"]), []).append(historia)
    total = {clave: sum(f[clave] for f in por_incremento) for clave in por_incremento[0]}
    total["incremento"] = "Total"
    largos = sum(h["seconds"] > MINUTOS_DE_UNA_JORNADA * 60 for h in historias)

    lineas = [
        "# Métricas del proceso",
        "",
        "> Generado por `scripts/metricas_de_proceso.py`. No editar a mano.",
        "",
        "## Tiempo de `implement-us`",
        "",
        "Son tiempos de reloj entre el inicio y el cierre del tracker: incluyen las esperas de "
        "tests y de aprobaciones. "
        f"{largos} duran más de una jornada (quedaron abiertos) e inflan la media y el total: "
        "comparar por la mediana. "
        f"{resumen['parciales']} de {resumen['n']} trackers no registran todas las fases "
        "básicas; se cuentan igual.",
        "",
        *_tabla(
            ["Historias", "Mediana (min)", "Media (min)", "Q1–Q3 (min)", "Total (h)"],
            [
                [
                    resumen["n"],
                    resumen["median"],
                    resumen["mean"],
                    f"{resumen['q1']}–{resumen['q3']}",
                    resumen["total_h"],
                ]
            ],
        ),
        "",
        *_tabla(
            ["Incremento", "Historias medidas", "Mediana (min)", "Total (h)", "Parciales"],
            [
                [
                    {GRUPO_MEJORAS: ETIQUETA_MEJORAS, GRUPO_CORRECTIVA: ETIQUETA_CORRECTIVA}.get(
                        numero, numero
                    ),
                    len(grupo),
                    resumir(grupo)["median"],
                    resumir(grupo)["total_h"],
                    resumir(grupo)["parciales"],
                ]
                for numero, grupo in sorted(por_inc.items())
            ],
        ),
        "",
        "El `.html` de esta carpeta es la foto del 2026-09-17 (102 historias); no se regenera.",
        "",
        "## Ajustes por causa",
        "",
        "La causa de cada ajuste está en `docs/specs/ajustes/ajustes-por-causa.csv`. "
        "«Defectos» son los ajustes que corrigen algo: todos menos las mejoras.",
        "",
        *_tabla(
            ["Incremento", "Especificaciones", "Ajustes", "Defectos", *CAUSAS.values()],
            [
                [
                    f["incremento"],
                    f["especificaciones"],
                    _porcentaje(f["ajustes"], f["especificaciones"]),
                    _porcentaje(f["defectos"], f["especificaciones"]),
                    *[f[causa] for causa in CAUSAS],
                ]
                for f in [*por_incremento, total]
            ],
        ),
        "",
    ]
    return "\n".join(lineas)


def generar(raiz: Path) -> tuple[str, str]:
    """El contenido del JSON y del Markdown."""
    ajustes = leer_ajustes(raiz)
    historias = leer_historias(raiz, ajustes)
    por_incremento = ajustes_por_incremento(raiz, ajustes)
    datos = {"summary": resumir(historias), "ajustes": por_incremento, "us": historias}
    return (
        json.dumps(datos, ensure_ascii=False, indent=2) + "\n",
        informe(historias, por_incremento),
    )


def main(argumentos: list[str] | None = None) -> int:
    """Escribe los dos archivos en la carpeta de métricas."""
    analizador = argparse.ArgumentParser(description="Métricas del proceso de Cognión.")
    analizador.add_argument("--raiz", type=Path, default=RAIZ, help="raíz del repositorio")
    raiz = analizador.parse_args(argumentos).raiz
    try:
        datos, texto = generar(raiz)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    carpeta = raiz / "quality" / "reports" / "metricas"
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "implement-us-tiempos.json").write_text(datos, encoding="utf-8")
    (carpeta / "implement-us-tiempos.md").write_text(texto, encoding="utf-8")
    print(f"Escrito en {carpeta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
