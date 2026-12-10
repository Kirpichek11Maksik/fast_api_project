"""Store the destination on per-device issue records."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a6c5e1b93f42"
down_revision: Union[str, Sequence[str], None] = "5072b8dca1e1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "device_issues",
        sa.Column("location", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("device_issues", "location")
