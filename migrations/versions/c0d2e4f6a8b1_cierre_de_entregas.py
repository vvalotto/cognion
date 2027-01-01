"""cierre de entregas

Revision ID: c0d2e4f6a8b1
Revises: b9c1d3e5f7a0
Create Date: 2027-01-01 22:00:00.000000

Migración de `US-14.2.2`: el estado de la entrega de cada grupo, cuándo se cerró por primera vez, para
qué estudiantes vale la nota, qué docentes contaron y la nota que dejó cada cambio (`RF-31`). Solo
agrega; lo que ya estaba evaluado queda en curso.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c0d2e4f6a8b1"
down_revision: Union[str, Sequence[str], None] = "b9c1d3e5f7a0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

EVALUACION = "trabajo_practico_evaluacion"
DOCENTE = "trabajo_practico_evaluacion_docente"
HISTORIAL = "trabajo_practico_evaluacion_historial"
INTEGRANTE = "trabajo_practico_evaluacion_integrante"


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        EVALUACION,
        sa.Column("estado", sa.String(length=20), nullable=False, server_default="en_curso"),
    )
    op.alter_column(EVALUACION, "estado", server_default=None)
    op.add_column(
        EVALUACION, sa.Column("primer_cierre_en", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        DOCENTE,
        sa.Column("conto_al_cerrar", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.alter_column(DOCENTE, "conto_al_cerrar", server_default=None)
    op.add_column(HISTORIAL, sa.Column("nota", sa.Numeric(precision=4, scale=2), nullable=True))
    op.create_table(
        INTEGRANTE,
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=False),
        sa.Column("estudiante_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(
            ["grupo_id", "entrega_id"], [f"{EVALUACION}.grupo_id", f"{EVALUACION}.entrega_id"]
        ),
        sa.PrimaryKeyConstraint("grupo_id", "entrega_id", "estudiante_id"),
    )
    op.create_index(f"ix_{INTEGRANTE}_estudiante_id", INTEGRANTE, ["estudiante_id"])


def downgrade() -> None:
    """Downgrade schema: se pierde qué entregas estaban cerradas y con quiénes."""
    op.drop_table(INTEGRANTE)
    op.drop_column(HISTORIAL, "nota")
    op.drop_column(DOCENTE, "conto_al_cerrar")
    op.drop_column(EVALUACION, "primer_cierre_en")
    op.drop_column(EVALUACION, "estado")
