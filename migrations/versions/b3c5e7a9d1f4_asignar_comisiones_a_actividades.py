"""asignar_comisiones_a_actividades

Revision ID: b3c5e7a9d1f4
Revises: d7e9a1c3b246
Create Date: 2026-12-10 12:00:00.000000

Migración de datos de `US-RT-02` (`ADR-040`): cada actividad de período abierto sin comisiones recibe un
evento `ComisionesAsignadas` con todas las comisiones de su materia. No cambia el esquema ni reescribe
eventos. La bajada borra esos eventos.
"""

from typing import Sequence, Union

from alembic import op

from src.actividad_evaluativa.frameworks.migraciones.asignar_comisiones import (
    asignar_comisiones,
    quitar_comisiones_asignadas,
)

# revision identifiers, used by Alembic.
revision: str = "b3c5e7a9d1f4"
down_revision: Union[str, Sequence[str], None] = "d7e9a1c3b246"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Asigna comisiones a las actividades que no tienen y avisa de las que no se pudo."""
    sin_comisiones = asignar_comisiones(op.get_bind())
    for actividad_id in sin_comisiones:
        print(f"US-RT-02: la actividad {actividad_id} sigue sin comisiones (su materia no tiene).")


def downgrade() -> None:
    """Quita los eventos que agregó la subida."""
    quitar_comisiones_asignadas(op.get_bind())
