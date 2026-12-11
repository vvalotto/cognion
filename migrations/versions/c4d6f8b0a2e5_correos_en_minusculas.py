"""correos_en_minusculas

Revision ID: c4d6f8b0a2e5
Revises: b3c5e7a9d1f4
Create Date: 2026-12-11 12:00:00.000000

Migración de datos de `US-RT-04` (`IDE-DI-07`): los correos de las cuentas pasan a minúsculas y se agrega
la restricción `usuario_email_minusculas`. Si dos cuentas chocan al pasarlas, aborta sin cambiar nada y las
lista. La bajada solo quita la restricción.
"""

from typing import Sequence, Union

from alembic import op

from src.identidad.frameworks.migraciones.correos_en_minusculas import (
    pasar_correos_a_minusculas,
    quitar_restriccion,
)

# revision identifiers, used by Alembic.
revision: str = "c4d6f8b0a2e5"
down_revision: Union[str, Sequence[str], None] = "b3c5e7a9d1f4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Pasa los correos a minúsculas y agrega la restricción, o aborta si hay choques."""
    pasar_correos_a_minusculas(op.get_bind())


def downgrade() -> None:
    """Quita la restricción."""
    quitar_restriccion(op.get_bind())
