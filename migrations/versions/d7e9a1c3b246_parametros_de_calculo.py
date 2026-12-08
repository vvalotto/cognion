"""parametros_de_calculo

Revision ID: d7e9a1c3b246
Revises: c4d6f8b2a135
Create Date: 2026-12-07 18:00:00.000000

Parámetros del cálculo del resultado final por comisión (`US-MF-04c`, `ADR-038`). Tabla nueva y
aditiva: una comisión sin fila usa los valores por defecto de la política.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "d7e9a1c3b246"
down_revision: str | Sequence[str] | None = "c4d6f8b2a135"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "parametros_de_calculo",
        sa.Column("comision_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("peso_evaluaciones", sa.Numeric(3, 2), nullable=False),
        sa.Column("no_realizada_cuenta_cero", sa.Boolean(), nullable=False),
        sa.Column("actualizado_por", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("parametros_de_calculo")
