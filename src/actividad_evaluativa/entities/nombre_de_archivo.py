"""Nombre del archivo PDF de la constancia (`US-MF-03`)."""

from __future__ import annotations

import re
import unicodedata


def nombre_de_archivo(titulo: str) -> str:
    """`evaluacion-{título}.pdf`: minúsculas, sin tildes ni símbolos, separado por guiones.

    Si del título no queda nada, el archivo se llama `evaluacion.pdf`.
    """
    sin_tildes = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode("ascii")
    corto = re.sub(r"[^a-z0-9]+", "-", sin_tildes.lower()).strip("-")
    return f"evaluacion-{corto}.pdf" if corto else "evaluacion.pdf"
