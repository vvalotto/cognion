"""cierre_de_comision

Revision ID: b3c5e7a91d24
Revises: a2b8d4f61c09
Create Date: 2026-12-06 19:00:00.000000

Agrega el estado de cierre de la comisión (`US-MF-04a`): `cerrada` y quién y cuándo la cerró y la reabrió.
Aditiva: las comisiones existentes quedan abiertas (`cerrada = false`, el resto nulo). El valor por defecto
se conserva para que la versión anterior de la aplicación, que no menciona la columna, pueda seguir insertando.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "b3c5e7a91d24"
down_revision: Union[str, Sequence[str], None] = "a2b8d4f61c09"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "comision", sa.Column("cerrada", sa.Boolean(), server_default="false", nullable=False)
    )
    op.add_column(
        "comision", sa.Column("cerrada_por", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.add_column("comision", sa.Column("cerrada_en", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "comision", sa.Column("reabierta_por", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.add_column("comision", sa.Column("reabierta_en", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("comision", "reabierta_en")
    op.drop_column("comision", "reabierta_por")
    op.drop_column("comision", "cerrada_en")
    op.drop_column("comision", "cerrada_por")
    op.drop_column("comision", "cerrada")
