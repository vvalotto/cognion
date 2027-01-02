"""evaluacion final

Revision ID: d1e3f5a7b9c2
Revises: c0d2e4f6a8b1
Create Date: 2027-01-01 23:00:00.000000

Migración de `US-14.3.1`: el material de cada grupo, el oral y las ausencias de cada estudiante, la nota
que quedó al cerrar y el historial (`RF-32`, `RF-33`). Solo agrega tablas.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d1e3f5a7b9c2"
down_revision: Union[str, Sequence[str], None] = "c0d2e4f6a8b1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

FINAL = "trabajo_practico_final"
ESTUDIANTE = "trabajo_practico_final_estudiante"
ORAL = "trabajo_practico_final_oral"
HISTORIAL = "trabajo_practico_final_historial"


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        FINAL,
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("estado", sa.String(length=20), nullable=False),
        sa.Column("material", sa.String(length=20), nullable=True),
        sa.ForeignKeyConstraint(["grupo_id"], ["trabajo_practico_grupo.id"]),
        sa.PrimaryKeyConstraint("grupo_id"),
    )
    op.create_table(
        ESTUDIANTE,
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("estudiante_id", sa.UUID(), nullable=False),
        sa.Column("ausente", sa.Boolean(), nullable=False),
        sa.Column("nota", sa.SmallInteger(), nullable=True),
        sa.ForeignKeyConstraint(["grupo_id"], [f"{FINAL}.grupo_id"]),
        sa.PrimaryKeyConstraint("grupo_id", "estudiante_id"),
    )
    op.create_index(f"ix_{ESTUDIANTE}_estudiante_id", ESTUDIANTE, ["estudiante_id"])
    op.create_table(
        ORAL,
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("estudiante_id", sa.UUID(), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.Column("nota", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint("nota BETWEEN 1 AND 10", name=f"ck_{ORAL}_nota"),
        sa.ForeignKeyConstraint(
            ["grupo_id", "estudiante_id"], [f"{ESTUDIANTE}.grupo_id", f"{ESTUDIANTE}.estudiante_id"]
        ),
        sa.PrimaryKeyConstraint("grupo_id", "estudiante_id", "docente_id"),
    )
    op.create_table(
        HISTORIAL,
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("hecho", sa.String(length=50), nullable=False),
        sa.Column("estudiante_id", sa.UUID(), nullable=True),
        sa.Column("anterior", sa.String(length=20), nullable=False),
        sa.Column("nuevo", sa.String(length=20), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.Column("en", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["grupo_id"], [f"{FINAL}.grupo_id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(f"ix_{HISTORIAL}_grupo_id", HISTORIAL, ["grupo_id"])


def downgrade() -> None:
    """Downgrade schema: se pierden las notas finales."""
    op.drop_table(HISTORIAL)
    op.drop_table(ORAL)
    op.drop_table(ESTUDIANTE)
    op.drop_table(FINAL)
