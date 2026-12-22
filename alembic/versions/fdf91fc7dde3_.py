"""

Revision ID: fdf91fc7dde3
Revises: 7de1ee1135e9
Create Date: 2026-12-22 17:02:11.864840

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fdf91fc7dde3'
down_revision: Union[str, Sequence[str], None] = '7de1ee1135e9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "supply_issues",
        "issued_by",
        new_column_name="issued_by_user_id",
        existing_type=sa.Integer(),
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "supply_issues",
        "issued_by_user_id",
        new_column_name="issued_by",
        existing_type=sa.Integer(),
        existing_nullable=False,
    )
