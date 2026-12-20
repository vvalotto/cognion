"""retiro_de_invitaciones

Revision ID: e6f8a0b2c4d7
Revises: d5e7a9c1b3f6
Create Date: 2026-12-20 18:00:00.000000

Migración de `US-13.3.4`: se borra la tabla `invitacion` (el link de invitación se retiró). Los links
emitidos dejan de servir y sus datos se pierden. La bajada vuelve a crear la tabla, vacía.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e6f8a0b2c4d7"
down_revision: Union[str, Sequence[str], None] = "d5e7a9c1b3f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_table("invitacion")


def downgrade() -> None:
    """Downgrade schema: la tabla vuelve vacía, con las columnas del link grupal."""
    op.create_table(
        "invitacion",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("comision_id", sa.UUID(), nullable=False),
        sa.Column("docente_id", sa.UUID(), nullable=False),
        sa.Column("token", sa.String(length=255), nullable=False),
        sa.Column("generada_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expira_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("usada_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("grupal", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("usos", sa.Integer(), server_default="0", nullable=False),
        sa.Column("revocada_en", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["comision_id"], ["comision.id"]),
        sa.ForeignKeyConstraint(["docente_id"], ["docente.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token"),
    )
