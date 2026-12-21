"""Nada del código vuelve a hablar de invitaciones (`US-13.3.4`).

El link de invitación se retiró: el estudiante crea su cuenta solo y se anota desde «Mis materias».
Solo queda el aviso para quien abre un link viejo y los tests y comentarios que lo explican.
"""

from __future__ import annotations

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]

PERMITIDOS_EN_EL_FRONTEND = {
    "frontend/src/pages/identidad/LinkDeInvitacionViejo.tsx",
    "frontend/src/pages/identidad/LinkDeInvitacionViejo.test.tsx",
    "frontend/src/pages/actividad-evaluativa/ComisionDetalleDocente.tsx",
    "frontend/src/pages/actividad-evaluativa/ComisionDetalleDocente.test.tsx",
    "frontend/src/pages/identidad/ComisionDetalle.test.tsx",
    "frontend/src/router.tsx",
    "frontend/src/router.test.tsx",
}


def _menciones(carpeta: str, patrones: tuple[str, ...]) -> set[str]:
    encontrados = set()
    for patron in patrones:
        for archivo in (RAIZ / carpeta).rglob(patron):
            if "node_modules" in archivo.parts:
                continue
            if "invitaci" in archivo.read_text(encoding="utf-8").lower():
                encontrados.add(str(archivo.relative_to(RAIZ)))
    return encontrados


def test_el_backend_no_habla_de_invitaciones() -> None:
    """Ni un módulo de `src/` nombra invitaciones."""
    assert _menciones("src", ("*.py",)) == set()


def test_el_frontend_solo_las_nombra_en_el_aviso_del_link_viejo() -> None:
    """Salvo el aviso y lo que lo explica, `frontend/src/` no las nombra."""
    assert _menciones("frontend/src", ("*.ts", "*.tsx")) <= PERMITIDOS_EN_EL_FRONTEND
