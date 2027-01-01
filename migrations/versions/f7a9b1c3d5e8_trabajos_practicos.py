"""trabajos_practicos

Revision ID: f7a9b1c3d5e8
Revises: e6f8a0b2c4d7
Create Date: 2027-01-01 11:00:00.000000

Migración de `US-14.1.1`: las cinco tablas del trabajo práctico (`RF-27`). Solo agrega. Los identificadores de
materias, comisiones y docentes no llevan clave foránea: son de otros contextos (`ADR-044`).
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f7a9b1c3d5e8"
down_revision: Union[str, Sequence[str], None] = "e6f8a0b2c4d7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "trabajo_practico",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("materia_id", sa.UUID(), nullable=False),
        sa.Column("nombre", sa.String(length=200), nullable=False),
        sa.Column("peso_entregas", sa.Integer(), nullable=False),
        sa.Column("peso_oral", sa.Integer(), nullable=False),
        sa.Column("peso_material", sa.Integer(), nullable=False),
        sa.Column("creado_por", sa.UUID(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_trabajo_practico_materia_id", "trabajo_practico", ["materia_id"])
    op.create_table(
        "trabajo_practico_entrega",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("trabajo_id", sa.UUID(), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=200), nullable=False),
        sa.Column("consigna", sa.String(length=2000), nullable=False),
        sa.Column("rubrica_fija", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["trabajo_id"], ["trabajo_practico.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("trabajo_id", "orden"),
    )
    op.create_table(
        "trabajo_practico_criterio",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("texto", sa.String(length=500), nullable=False),
        sa.ForeignKeyConstraint(["entrega_id"], ["trabajo_practico_entrega.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_trabajo_practico_criterio_entrega_id", "trabajo_practico_criterio", ["entrega_id"]
    )
    op.create_table(
        "trabajo_practico_aplicacion",
        sa.Column("trabajo_id", sa.UUID(), nullable=False),
        sa.Column("comision_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(["trabajo_id"], ["trabajo_practico.id"]),
        sa.PrimaryKeyConstraint("trabajo_id", "comision_id"),
        sa.UniqueConstraint("comision_id", name="uq_trabajo_practico_aplicacion_comision"),
    )
    op.create_table(
        "trabajo_practico_anulacion",
        sa.Column("trabajo_id", sa.UUID(), nullable=False),
        sa.Column("comision_id", sa.UUID(), nullable=False),
        sa.Column("entrega_id", sa.UUID(), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.Column("anulada_en", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["trabajo_id", "comision_id"],
            ["trabajo_practico_aplicacion.trabajo_id", "trabajo_practico_aplicacion.comision_id"],
        ),
        sa.ForeignKeyConstraint(["entrega_id"], ["trabajo_practico_entrega.id"]),
        sa.PrimaryKeyConstraint("trabajo_id", "comision_id", "entrega_id"),
    )


def downgrade() -> None:
    """Downgrade schema: se pierden los trabajos prácticos."""
    op.drop_table("trabajo_practico_anulacion")
    op.drop_table("trabajo_practico_aplicacion")
    op.drop_table("trabajo_practico_criterio")
    op.drop_table("trabajo_practico_entrega")
    op.drop_table("trabajo_practico")
