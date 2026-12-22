"""Add recipient fullname to issue records."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d7418fe20abc"
down_revision: Union[str, Sequence[str], None] = "dea7501d12fe"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "device_issues",
        sa.Column("fullname", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "supply_issues",
        sa.Column("fullname", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("supply_issues", "fullname")
    op.drop_column("device_issues", "fullname")
