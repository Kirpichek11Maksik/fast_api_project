"""Cascade delete issue location history."""

from typing import Sequence, Union

from alembic import op


revision: str = "e4f2a1c9d8b7"
down_revision: Union[str, Sequence[str], None] = "c3a8b7d21e54"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "issue_location_history_device_issue_id_fkey",
        "issue_location_history",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "issue_location_history_device_issue_id_fkey",
        "issue_location_history",
        "device_issues",
        ["device_issue_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.drop_constraint(
        "issue_location_history_supply_issue_id_fkey",
        "issue_location_history",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "issue_location_history_supply_issue_id_fkey",
        "issue_location_history",
        "supply_issues",
        ["supply_issue_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint(
        "issue_location_history_device_issue_id_fkey",
        "issue_location_history",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "issue_location_history_device_issue_id_fkey",
        "issue_location_history",
        "device_issues",
        ["device_issue_id"],
        ["id"],
    )

    op.drop_constraint(
        "issue_location_history_supply_issue_id_fkey",
        "issue_location_history",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "issue_location_history_supply_issue_id_fkey",
        "issue_location_history",
        "supply_issues",
        ["supply_issue_id"],
        ["id"],
    )
