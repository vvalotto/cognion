"""Paso de `estudiante.comision_id` a la tabla `inscripcion`, y su vuelta atrás (`US-13.1.1`).

Corre dentro de la transacción de la migración: si una verificación falla, no queda nada cambiado.
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.engine import Connection


def _contar(conexion: Connection, consulta: str) -> int:
    """Resultado entero de una consulta de conteo."""
    return int(conexion.execute(sa.text(consulta)).scalar_one())


def pasar_a_inscripciones(conexion: Connection) -> None:
    """Crea `inscripcion`, copia la comisión de cada estudiante y quita la columna."""
    conexion.execute(
        sa.text(
            "CREATE TABLE inscripcion ("
            " estudiante_id uuid NOT NULL,"
            " comision_id uuid NOT NULL,"
            " estado varchar(20) NOT NULL,"
            " inscripta_en timestamptz NOT NULL,"
            " baja_en timestamptz,"
            " baja_por uuid,"
            " CONSTRAINT inscripcion_pkey PRIMARY KEY (estudiante_id, comision_id),"
            " CONSTRAINT inscripcion_estudiante_id_fkey FOREIGN KEY (estudiante_id)"
            "  REFERENCES estudiante (id) ON DELETE CASCADE,"
            " CONSTRAINT inscripcion_comision_id_fkey FOREIGN KEY (comision_id)"
            "  REFERENCES comision (id))"
        )
    )
    conexion.execute(
        sa.text("CREATE INDEX ix_inscripcion_comision_id ON inscripcion (comision_id)")
    )
    conexion.execute(
        sa.text(
            "INSERT INTO inscripcion (estudiante_id, comision_id, estado, inscripta_en) "
            "SELECT e.id, e.comision_id, 'activa', u.creado_en "
            "FROM estudiante e JOIN usuario u ON u.id = e.id"
        )
    )
    estudiantes = _contar(conexion, "SELECT count(*) FROM estudiante")
    inscripciones = _contar(conexion, "SELECT count(*) FROM inscripcion")
    if estudiantes != inscripciones:
        raise RuntimeError(
            f"Hay {estudiantes} estudiantes y se copiaron {inscripciones} inscripciones. "
            "No se cambió nada."
        )
    conexion.execute(sa.text("ALTER TABLE estudiante DROP COLUMN comision_id"))


def volver_a_comision_unica(conexion: Connection) -> None:
    """Recompone `estudiante.comision_id`, solo si cada estudiante tiene una sola inscripción."""
    sin_una = _contar(
        conexion,
        "SELECT count(*) FROM estudiante e WHERE "
        "(SELECT count(*) FROM inscripcion i WHERE i.estudiante_id = e.id) <> 1",
    )
    if sin_una:
        raise RuntimeError(
            f"No se puede volver atrás: {sin_una} estudiante(s) no tienen exactamente una "
            "inscripción, y la versión anterior admite una sola comisión por estudiante. "
            "Restaurá el respaldo previo a la actualización. No se cambió nada."
        )
    conexion.execute(sa.text("ALTER TABLE estudiante ADD COLUMN comision_id uuid"))
    conexion.execute(
        sa.text(
            "UPDATE estudiante e SET comision_id = i.comision_id "
            "FROM inscripcion i WHERE i.estudiante_id = e.id"
        )
    )
    conexion.execute(sa.text("ALTER TABLE estudiante ALTER COLUMN comision_id SET NOT NULL"))
    conexion.execute(
        sa.text(
            "ALTER TABLE estudiante ADD CONSTRAINT estudiante_comision_id_fkey "
            "FOREIGN KEY (comision_id) REFERENCES comision (id)"
        )
    )
    conexion.execute(sa.text("DROP TABLE inscripcion"))
