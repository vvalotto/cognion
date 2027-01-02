"""grupos_y_reparto

Revision ID: a8b0c2d4e6f9
Revises: f7a9b1c3d5e8
Create Date: 2027-01-01 15:00:00.000000

Migración de `US-14.1.2`: los grupos de un trabajo práctico, quién los evalúa y el historial de
cambios (`RF-28`, `RF-29`). Solo agrega. Las cuentas no llevan clave foránea: son de otro contexto
(`ADR-044`).
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "a8b0c2d4e6f9"
down_revision: Union[str, Sequence[str], None] = "f7a9b1c3d5e8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "trabajo_practico_grupo",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("trabajo_id", sa.UUID(), nullable=False),
        sa.Column("comision_id", sa.UUID(), nullable=False),
        sa.Column("numero", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["trabajo_id", "comision_id"],
            ["trabajo_practico_aplicacion.trabajo_id", "trabajo_practico_aplicacion.comision_id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("trabajo_id", "comision_id", "numero"),
    )
    op.create_table(
        "trabajo_practico_integrante",
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("estudiante_id", sa.UUID(), nullable=False),
        sa.Column("comision_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(["grupo_id"], ["trabajo_practico_grupo.id"]),
        sa.PrimaryKeyConstraint("grupo_id", "estudiante_id"),
        sa.UniqueConstraint(
            "comision_id", "estudiante_id", name="uq_trabajo_practico_integrante_estudiante"
        ),
    )
    op.create_table(
        "trabajo_practico_grupo_docente",
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(["grupo_id"], ["trabajo_practico_grupo.id"]),
        sa.PrimaryKeyConstraint("grupo_id", "docente_id"),
    )
    op.create_table(
        "trabajo_practico_entrega_docente",
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(["grupo_id"], ["trabajo_practico_grupo.id"]),
        sa.ForeignKeyConstraint(["entrega_id"], ["trabajo_practico_entrega.id"]),
        sa.PrimaryKeyConstraint("grupo_id", "entrega_id", "docente_id"),
    )
    op.create_table(
        "trabajo_practico_historial",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("grupo_id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=True),
        sa.Column("hecho", sa.String(length=50), nullable=False),
        sa.Column("anterior", postgresql.JSONB(), nullable=False),
        sa.Column("nuevo", postgresql.JSONB(), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.Column("en", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["grupo_id"], ["trabajo_practico_grupo.id"]),
        sa.ForeignKeyConstraint(["entrega_id"], ["trabajo_practico_entrega.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_trabajo_practico_historial_grupo_id", "trabajo_practico_historial", ["grupo_id"]
    )


def downgrade() -> None:
    """Downgrade schema: se pierden los grupos y su historial."""
    op.drop_table("trabajo_practico_historial")
    op.drop_table("trabajo_practico_entrega_docente")
    op.drop_table("trabajo_practico_grupo_docente")
    op.drop_table("trabajo_practico_integrante")
    op.drop_table("trabajo_practico_grupo")
