"""Remove issue location history."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9c2d6e8f4a10"
down_revision: Union[str, Sequence[str], None] = "74bd1faa4d94"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_table("issue_location_history")


def downgrade() -> None:
    op.create_table(
        "issue_location_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("device_issue_id", sa.Integer(), nullable=True),
        sa.Column("supply_issue_id", sa.Integer(), nullable=True),
        sa.Column("location", sa.String(length=255), nullable=False),
        sa.Column("changed_by_id", sa.Integer(), nullable=False),
        sa.Column(
            "changed_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["changed_by_id"],
            ["UserProfile.id"],
            name="issue_location_history_changed_by_id_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["device_issue_id"],
            ["device_issues.id"],
            name="issue_location_history_device_issue_id_fkey",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["supply_issue_id"],
            ["supply_issues.id"],
            name="issue_location_history_supply_issue_id_fkey",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="issue_location_history_pkey"),
    )
