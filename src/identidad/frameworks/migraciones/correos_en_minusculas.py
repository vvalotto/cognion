"""Migración de datos de `US-RT-04`: los correos de las cuentas pasan a minúsculas (`IDE-DI-07`).

Antes de cambiar nada busca cuentas cuyo correo choque al pasarlo a minúsculas (`Ana@x.com` y
`ana@x.com`): si las hay, aborta sin tocar la base y las lista para resolverlas a mano. Si no, pasa todo
a minúsculas y agrega la restricción `usuario_email_minusculas`, para que no vuelva a pasar. Lo usa la
revisión de migración y se prueba sin ella.
"""

from __future__ import annotations

from sqlalchemy import Connection, text

RESTRICCION = "usuario_email_minusculas"

_COLISIONES = """
    SELECT lower(email) AS correo, array_agg(id::text ORDER BY creado_en) AS cuentas
      FROM usuario
     GROUP BY lower(email)
    HAVING count(*) > 1
     ORDER BY lower(email)
"""


class CorreosEnConflicto(RuntimeError):
    """Hay cuentas cuyo correo coincide al pasarlo a minúsculas: no se migra nada."""

    def __init__(self, conflictos: dict[str, list[str]]) -> None:
        """Guarda los conflictos (correo en minúsculas → ids de cuenta) y arma el mensaje."""
        self.conflictos = conflictos
        detalle = "; ".join(f"{correo}: {', '.join(ids)}" for correo, ids in conflictos.items())
        super().__init__(
            "No se puede pasar los correos a minúsculas: hay cuentas que chocan. "
            f"Resolvelas a mano (cambiá o dá de baja una de cada par) y volvé a migrar. {detalle}"
        )


def buscar_colisiones(conexion: Connection) -> dict[str, list[str]]:
    """Correos que dos o más cuentas comparten al pasarlos a minúsculas, con los ids de esas cuentas."""
    filas = conexion.execute(text(_COLISIONES)).all()
    return {fila.correo: list(fila.cuentas) for fila in filas}


def pasar_correos_a_minusculas(conexion: Connection) -> None:
    """Pasa los correos a minúsculas y agrega la restricción; lanza `CorreosEnConflicto` si hay choques."""
    conflictos = buscar_colisiones(conexion)
    if conflictos:
        raise CorreosEnConflicto(conflictos)
    conexion.execute(text("UPDATE usuario SET email = lower(email) WHERE email <> lower(email)"))
    quitar_restriccion(conexion)  # se puede repetir
    conexion.execute(
        text(f"ALTER TABLE usuario ADD CONSTRAINT {RESTRICCION} CHECK (email = lower(email))")
    )


def quitar_restriccion(conexion: Connection) -> None:
    """Quita la restricción si existe; los correos ya pasados a minúsculas se quedan así."""
    conexion.execute(text(f"ALTER TABLE usuario DROP CONSTRAINT IF EXISTS {RESTRICCION}"))
