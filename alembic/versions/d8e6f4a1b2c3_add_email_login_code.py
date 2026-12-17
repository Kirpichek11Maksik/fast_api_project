"""Add an email login code to user profiles."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d8e6f4a1b2c3"
down_revision: Union[str, Sequence[str], None] = "9c2d6e8f4a10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "UserProfile",
        sa.Column("login_code", sa.String(length=6), nullable=True),
    )

def downgrade() -> None:
    op.drop_column("UserProfile", "login_code")
