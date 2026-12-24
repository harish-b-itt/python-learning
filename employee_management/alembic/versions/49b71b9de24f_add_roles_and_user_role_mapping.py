"""add roles and user role mapping

Revision ID: 49b71b9de24f
Revises: b18ceadf00c3
Create Date: 2026-12-23 14:28:19.998380

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '49b71b9de24f'
down_revision: Union[str, Sequence[str], None] = 'b18ceadf00c3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    roles_table = op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name")
    )

    op.create_table(
        "user_roles",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),

        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE"
        ),

        sa.ForeignKeyConstraint(
            ["role_id"],
            ["roles.id"],
            ondelete="CASCADE"
        ),

        sa.PrimaryKeyConstraint("user_id", "role_id")
    )

    # Seed the predefined roles
    op.bulk_insert(
        roles_table,
        [
            {"name": "admin"},
            {"name": "manager"},
            {"name": "developer"},
            {"name": "tester"},
            {"name": "hr"}
        ]
    )

    # Migrate existing supported roles
    op.execute("""
        INSERT INTO user_roles (user_id, role_id)
        SELECT u.id, r.id
        FROM users u
        JOIN roles r ON u.role = r.name
    """)


def downgrade() -> None:

    op.drop_table("user_roles")
    op.drop_table("roles")