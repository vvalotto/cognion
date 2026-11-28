"""version_de_esquema_de_eventos

Revision ID: a2b8d4f61c09
Revises: f7a3c9d15e82
Create Date: 2026-11-28 12:00:00.000000

Agrega `events.schema_version` (`US-12.3.1`, `ADR-002`). Los eventos ya guardados quedan en la versión 1
por el valor por defecto: no se reescribe ningún payload. El valor por defecto se conserva para que la
versión anterior de la aplicación, que no menciona la columna, pueda seguir insertando.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a2b8d4f61c09"
down_revision: Union[str, Sequence[str], None] = "f7a3c9d15e82"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "events",
        sa.Column("schema_version", sa.Integer(), server_default="1", nullable=False),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("events", "schema_version")
