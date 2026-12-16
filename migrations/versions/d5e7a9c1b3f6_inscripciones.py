"""inscripciones

Revision ID: d5e7a9c1b3f6
Revises: c4d6f8b0a2e5
Create Date: 2026-12-16 12:00:00.000000

Migración de `US-13.1.1` (`ADR-042`): `estudiante.comision_id` pasa a ser una fila de la tabla
`inscripcion`. La bajada se niega si algún estudiante no tiene exactamente una inscripción.
"""

from typing import Sequence, Union

from alembic import op

from src.identidad.frameworks.migraciones.inscripciones import (
    pasar_a_inscripciones,
    volver_a_comision_unica,
)

# revision identifiers, used by Alembic.
revision: str = "d5e7a9c1b3f6"
down_revision: Union[str, Sequence[str], None] = "c4d6f8b0a2e5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Crea `inscripcion`, copia la comisión de cada estudiante y quita la columna."""
    pasar_a_inscripciones(op.get_bind())


def downgrade() -> None:
    """Recompone la columna, o aborta si se perderían inscripciones."""
    volver_a_comision_unica(op.get_bind())
