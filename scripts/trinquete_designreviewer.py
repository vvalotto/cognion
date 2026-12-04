#!/usr/bin/env python3
"""Trinquete de las advertencias de DesignReviewer (`IQ-02`).

Corre DesignReviewer en formato JSON y compara con el tope guardado en
`quality/designreviewer-limite.json`: el total de advertencias y el de cada tipo no pueden subir. Los
bloqueantes (CRITICAL) siguen bloqueando. Subir un tope es una decisión deliberada que se escribe a mano
en ese archivo, con su motivo; bajarlo se hace con `--bajar` cuando el reporte mejora.

    python scripts/trinquete_designreviewer.py             compara y sale con 1 si algo subió
    python scripts/trinquete_designreviewer.py --bajar     además baja el tope a lo que mejoró
    python scripts/trinquete_designreviewer.py --informe R compara contra un informe JSON ya generado
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
LIMITE = RAIZ / "quality" / "designreviewer-limite.json"


def contar(informe: dict[str, Any]) -> dict[str, Any]:
    """Resume un informe JSON de DesignReviewer: bloqueantes, total de advertencias y por tipo."""
    por_tipo = Counter(r["analyzer"] for r in informe["results"] if r["severity"] == "warning")
    return {
        "bloqueantes": informe["summary"]["blocking_issues"],
        "total": sum(por_tipo.values()),
        "por_analizador": dict(sorted(por_tipo.items())),
    }


def comparar(actual: dict[str, Any], limite: dict[str, Any]) -> list[str]:
    """Qué subió respecto del tope; lista vacía si todo está igual o mejor."""
    problemas: list[str] = []
    if actual["bloqueantes"]:
        problemas.append(f"{actual['bloqueantes']} violaciones CRITICAL (bloquean).")
    if actual["total"] > limite["total"]:
        problemas.append(f"Advertencias: {actual['total']} (tope {limite['total']}).")
    for tipo, cantidad in actual["por_analizador"].items():
        tope = limite["por_analizador"].get(tipo, 0)
        if cantidad > tope:
            problemas.append(f"{tipo}: {cantidad} (tope {tope}).")
    return problemas


def bajar(actual: dict[str, Any], limite: dict[str, Any]) -> dict[str, Any]:
    """El tope nuevo: lo que mejoró baja; nunca sube."""
    tipos = set(limite["por_analizador"]) | set(actual["por_analizador"])
    return {
        **limite,
        "total": min(actual["total"], limite["total"]),
        "por_analizador": {
            t: min(actual["por_analizador"].get(t, 0), limite["por_analizador"].get(t, 0))
            for t in sorted(tipos)
        },
    }


def _informe(ruta: str | None) -> dict[str, Any]:
    """Lee el informe de `ruta` o corre DesignReviewer con la configuración del proyecto."""
    if ruta:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    ejecutable = Path(sys.executable).parent / "designreviewer"
    corrida = subprocess.run(
        [str(ejecutable), "src/", "--config", "pyproject.toml", "--format", "json", "--no-ai"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return json.loads(corrida.stdout)
    except json.JSONDecodeError:
        sys.stderr.write(corrida.stdout[-1500:] + corrida.stderr[-1500:])
        raise SystemExit("DesignReviewer no devolvió un informe JSON.") from None


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada; devuelve el código de salida."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--bajar", action="store_true", help="baja el tope a lo que mejoró")
    parser.add_argument("--informe", help="informe JSON ya generado (si no, corre DesignReviewer)")
    args = parser.parse_args(argv)

    limite = json.loads(LIMITE.read_text(encoding="utf-8"))
    actual = contar(_informe(args.informe))
    problemas = comparar(actual, limite)

    print(
        f"DesignReviewer: {actual['total']} advertencias (tope {limite['total']}), {actual['bloqueantes']} bloqueantes."
    )
    for tipo, cantidad in actual["por_analizador"].items():
        print(f"  {tipo}: {cantidad} (tope {limite['por_analizador'].get(tipo, 0)})")
    if problemas:
        print("\nSubió lo que no puede subir:")
        print("\n".join(f"  - {p}" for p in problemas))
        return 1
    if args.bajar:
        nuevo = bajar(actual, limite)
        if nuevo != limite:
            LIMITE.write_text(
                json.dumps(nuevo, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(f"\nTope bajado a {nuevo['total']}: commiteá quality/designreviewer-limite.json.")
    elif actual["total"] < limite["total"]:
        print(f"\nMejoró: podés bajar el tope a {actual['total']} con --bajar.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
