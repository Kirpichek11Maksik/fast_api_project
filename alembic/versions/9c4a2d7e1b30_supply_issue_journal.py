"""Add bracket supply issue journal."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9c4a2d7e1b30"
down_revision: Union[str, Sequence[str], None] = "f65ca167c78c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "supply_issues",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("supply_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("issued_by", sa.Integer(), nullable=False),
        sa.Column("issued_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "quantity > 0",
            name="ck_supply_issues_quantity_positive",
        ),
        sa.ForeignKeyConstraint(["issued_by"], ["UserProfile.id"]),
        sa.ForeignKeyConstraint(["supply_id"], ["supplies.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_supply_issues_supply_id",
        "supply_issues",
        ["supply_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_supply_issues_supply_id", table_name="supply_issues")
    op.drop_table("supply_issues")
