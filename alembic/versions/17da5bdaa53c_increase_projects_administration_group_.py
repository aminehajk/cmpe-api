"""Increase projects.administration_group length

Revision ID: 17da5bdaa53c
Revises: 7463c90ab19b
Create Date: 2026-05-31 15:17:05.456144

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '17da5bdaa53c'
down_revision: Union[str, None] = '7463c90ab19b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('projects', 'administration_group', type_=sa.String(length=50))


def downgrade() -> None:
    op.alter_column('projects', 'administration_group', type_=sa.String(length=25))
