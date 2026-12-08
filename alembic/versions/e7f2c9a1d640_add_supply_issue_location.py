"""Add destination location to supply issue records."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e7f2c9a1d640"
down_revision: Union[str, Sequence[str], None] = "9c4a2d7e1b30"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "supply_issues",
        sa.Column("location", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("supply_issues", "location")
