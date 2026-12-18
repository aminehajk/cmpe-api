"""increase_distribution_list_length

Revision ID: 7463c90ab19b
Revises: dce857f9703f
Create Date: 2026-05-13 16:12:24.301630

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7463c90ab19b'
down_revision: Union[str, None] = 'dce857f9703f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('projects', 'distribution_list', type_=sa.String(length=100))


def downgrade() -> None:
    op.alter_column('projects', 'distribution_list', type_=sa.String(length=25))
