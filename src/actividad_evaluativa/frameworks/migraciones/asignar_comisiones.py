"""Migración de datos de `US-RT-02`: asigna comisiones a las actividades que no tienen ninguna.

El almacén de eventos es append-only (`ADR-002`): no se reescribe `ActividadEvaluativaCreada`; se
agrega un `ComisionesAsignadas` con todas las comisiones que la materia de la actividad tiene hoy,
que es lo que la actividad «sin restricción» alcanzaba hasta ahora. Lo usa la revisión de migración
y se prueba sin ella.
"""

from __future__ import annotations

from sqlalchemy import Connection, text

_ACTIVIDADES_SIN_COMISIONES = """
    SELECT creada.aggregate_id AS actividad_id,
           creada.payload ->> 'materia_id' AS materia_id,
           (SELECT max(e.sequence_number) FROM events e
             WHERE e.aggregate_type = creada.aggregate_type
               AND e.aggregate_id = creada.aggregate_id) AS ultima_secuencia
      FROM events creada
     WHERE creada.aggregate_type = 'ActividadEvaluativaPeriodoAbierto'
       AND creada.event_type = 'ActividadEvaluativaCreada'
       AND jsonb_array_length(creada.payload -> 'comisiones_ids') = 0
       AND NOT EXISTS (
           SELECT 1 FROM events asignada
            WHERE asignada.aggregate_type = creada.aggregate_type
              AND asignada.aggregate_id = creada.aggregate_id
              AND asignada.event_type = 'ComisionesAsignadas')
"""

_INSERTAR = """
    INSERT INTO events (id, aggregate_type, aggregate_id, sequence_number, event_type,
                        payload, occurred_at, schema_version)
    SELECT gen_random_uuid(), 'ActividadEvaluativaPeriodoAbierto',
           CAST(:actividad_id AS uuid), :secuencia,
           'ComisionesAsignadas',
           jsonb_build_object('actividad_id', CAST(CAST(:actividad_id AS uuid) AS text),
                              'comisiones_ids', to_jsonb(CAST(:comisiones AS text[])),
                              'ocurrido_en', to_char(now() AT TIME ZONE 'UTC',
                                                     'YYYY-MM-DD"T"HH24:MI:SS.US"+00:00"')),
           now(), 1
"""


def asignar_comisiones(conexion: Connection) -> list[str]:
    """Agrega `ComisionesAsignadas` a cada actividad sin comisiones; devuelve las que no pudo.

    Idempotente: solo toca actividades sin comisiones y sin el evento. Las que pertenecen a una
    materia sin comisiones quedan igual y sus ids se devuelven para informarlas.
    """
    sin_comisiones: list[str] = []
    for fila in conexion.execute(text(_ACTIVIDADES_SIN_COMISIONES)).mappings().all():
        comisiones = [
            str(c)
            for c in conexion.execute(
                text("SELECT id FROM comision WHERE materia_id = CAST(:m AS uuid) ORDER BY id"),
                {"m": fila["materia_id"]},
            ).scalars()
        ]
        if not comisiones:
            sin_comisiones.append(str(fila["actividad_id"]))
            continue
        conexion.execute(
            text(_INSERTAR),
            {
                "actividad_id": str(fila["actividad_id"]),
                "secuencia": fila["ultima_secuencia"] + 1,
                "comisiones": comisiones,
            },
        )
    return sin_comisiones


def quitar_comisiones_asignadas(conexion: Connection) -> None:
    """Borra los `ComisionesAsignadas` que agregó `asignar_comisiones` (bajada de la revisión)."""
    conexion.execute(
        text(
            "DELETE FROM events WHERE aggregate_type = 'ActividadEvaluativaPeriodoAbierto' "
            "AND event_type = 'ComisionesAsignadas'"
        )
    )
