"""Add storage balance and supply payment statuses."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b4f8c2d1a9e6"
down_revision: Union[str, Sequence[str], None] = "a6c5e1b93f42"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "supplies",
        sa.Column(
            "status_delivery",
            sa.String(),
            server_default="В обработке",
            nullable=False,
        ),
    )
    op.add_column(
        "supplies",
        sa.Column(
            "status_payment",
            sa.String(),
            server_default="Не оплачен",
            nullable=False,
        ),
    )

    op.create_table(
        "storage_balance",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("balance", sa.Numeric(18, 2), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "storage_balance_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("supply_id", sa.Integer(), nullable=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("balance_before", sa.Numeric(18, 2), nullable=False),
        sa.Column("balance_after", sa.Numeric(18, 2), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["supply_id"], ["supplies.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["UserProfile.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.execute(
        sa.text(
            "INSERT INTO storage_balance (id, balance) "
            "VALUES (1, 0)"
        )
    )


def downgrade() -> None:
    op.drop_table("storage_balance_history")
    op.drop_table("storage_balance")
    op.drop_column("supplies", "status_payment")
    op.drop_column("supplies", "status_delivery")
