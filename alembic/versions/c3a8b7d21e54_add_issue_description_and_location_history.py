"""Add issue description and location history."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c3a8b7d21e54"
down_revision: Union[str, Sequence[str], None] = "d7418fe20abc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "device_issues",
        sa.Column("description", sa.String(length=1000), nullable=True),
    )
    op.add_column(
        "supply_issues",
        sa.Column("description", sa.String(length=1000), nullable=True),
    )
    op.create_table(
        "issue_location_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("device_issue_id", sa.Integer(), nullable=True),
        sa.Column("supply_issue_id", sa.Integer(), nullable=True),
        sa.Column("location", sa.String(length=255), nullable=False),
        sa.Column("changed_by_id", sa.Integer(), nullable=False),
        sa.Column("changed_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["changed_by_id"], ["UserProfile.id"]),
        sa.ForeignKeyConstraint(
            ["device_issue_id"],
            ["device_issues.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["supply_issue_id"],
            ["supply_issues.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("issue_location_history")
    op.drop_column("supply_issues", "description")
    op.drop_column("device_issues", "description")
