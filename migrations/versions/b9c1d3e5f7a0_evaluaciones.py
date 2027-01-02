"""evaluaciones

Revision ID: b9c1d3e5f7a0
Revises: a8b0c2d4e6f9
Create Date: 2027-01-01 19:00:00.000000

Migración de `US-14.2.1`: lo que evaluó cada docente de un grupo en una entrega, y su historial
(`RF-30`). Solo agrega. Las cuentas no llevan clave foránea: son de otro contexto (`ADR-044`). Un
valor se borra con su criterio: así editar una rúbrica que no quedó fija borra lo marcado con ella.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b9c1d3e5f7a0"
down_revision: Union[str, Sequence[str], None] = "a8b0c2d4e6f9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

EVALUACION = "trabajo_practico_evaluacion"
DOCENTE = "trabajo_practico_evaluacion_docente"
VALOR = "trabajo_practico_evaluacion_valor"
HISTORIAL = "trabajo_practico_evaluacion_historial"


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        EVALUACION,
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(["grupo_id"], ["trabajo_practico_grupo.id"]),
        sa.ForeignKeyConstraint(["entrega_id"], ["trabajo_practico_entrega.id"]),
        sa.PrimaryKeyConstraint("grupo_id", "entrega_id"),
    )
    op.create_table(
        DOCENTE,
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.Column("observacion", sa.String(length=2000), nullable=False),
        sa.Column("confirmada", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["grupo_id", "entrega_id"], [f"{EVALUACION}.grupo_id", f"{EVALUACION}.entrega_id"]
        ),
        sa.PrimaryKeyConstraint("grupo_id", "entrega_id", "docente_id"),
    )
    op.create_table(
        VALOR,
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.Column("criterio_id", sa.UUID(), nullable=False),
        sa.Column("valor", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(
            ["grupo_id", "entrega_id", "docente_id"],
            [f"{DOCENTE}.grupo_id", f"{DOCENTE}.entrega_id", f"{DOCENTE}.docente_id"],
        ),
        sa.ForeignKeyConstraint(
            ["criterio_id"], ["trabajo_practico_criterio.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("grupo_id", "entrega_id", "docente_id", "criterio_id"),
    )
    op.create_index(f"ix_{VALOR}_criterio_id", VALOR, ["criterio_id"])
    op.create_table(
        HISTORIAL,
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=False),
        sa.Column("hecho", sa.String(length=50), nullable=False),
        sa.Column("criterio_id", sa.UUID(), nullable=True),
        sa.Column("anterior", sa.String(length=2000), nullable=False),
        sa.Column("nuevo", sa.String(length=2000), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.Column("en", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["grupo_id", "entrega_id"], [f"{EVALUACION}.grupo_id", f"{EVALUACION}.entrega_id"]
        ),
        sa.ForeignKeyConstraint(["criterio_id"], ["trabajo_practico_criterio.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(f"ix_{HISTORIAL}", HISTORIAL, ["grupo_id", "entrega_id"])


def downgrade() -> None:
    """Downgrade schema: se pierden las evaluaciones y su historial."""
    op.drop_table(HISTORIAL)
    op.drop_table(VALOR)
    op.drop_table(DOCENTE)
    op.drop_table(EVALUACION)
