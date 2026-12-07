"""resultado_de_cierre

Revision ID: c4d6f8b2a135
Revises: b3c5e7a91d24
Create Date: 2026-12-07 12:00:00.000000

Foto inmutable del resultado final de una comisión al cerrarse (`US-MF-04b`, `ADR-038`). Tabla nueva y
aditiva: no toca ninguna existente. Una fila por `(comision_id, cerrada_en)`.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "c4d6f8b2a135"
down_revision: Union[str, Sequence[str], None] = "b3c5e7a91d24"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "resultado_de_cierre",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("comision_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cerrada_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("politica_id", sa.String(length=50), nullable=False),
        sa.Column("parametros", postgresql.JSONB(), nullable=False),
        sa.Column("calculado_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resultado", postgresql.JSONB(), nullable=False),
        sa.UniqueConstraint("comision_id", "cerrada_en", name="uq_resultado_de_cierre"),
    )
    op.create_index("ix_resultado_de_cierre_comision_id", "resultado_de_cierre", ["comision_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_resultado_de_cierre_comision_id", table_name="resultado_de_cierre")
    op.drop_table("resultado_de_cierre")
