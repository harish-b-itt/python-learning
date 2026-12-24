"""add employee user relationship

Revision ID: b18ceadf00c3
Revises: eceb7407bcdd
Create Date: 2026-12-23 11:36:03.732196

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b18ceadf00c3'
down_revision: Union[str, Sequence[str], None] = 'eceb7407bcdd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.add_column(
        'employees',
        sa.Column('user_id', sa.Integer(), nullable=True)
    )

    op.create_unique_constraint(
        'uq_employees_user_id',
        'employees',
        ['user_id']
    )

    op.create_foreign_key(
        'fk_employees_user_id',
        'employees',
        'users',
        ['user_id'],
        ['id'],
        ondelete='SET NULL'
    )


def downgrade() -> None:

    op.drop_constraint(
        'fk_employees_user_id',
        'employees',
        type_='foreignkey'
    )

    op.drop_constraint(
        'uq_employees_user_id',
        'employees',
        type_='unique'
    )

    op.drop_column('employees', 'user_id')
