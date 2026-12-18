"""Modify CHECK constraint on artifact_archives.stage

Revision ID: dce857f9703f
Revises: c51e1788582e
Create Date: 2026-03-06 09:13:49.905480

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'dce857f9703f'
down_revision: Union[str, None] = 'c51e1788582e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Drop the existing CHECK constraint
    op.execute("""
    ALTER TABLE artifact_archives DROP CONSTRAINT chk_artifact_archives_stage
    """)

    # Add the new CHECK constraint with the updated values
    op.execute("""
    ALTER TABLE artifact_archives ADD CONSTRAINT chk_artifact_archives_stage
    CHECK (stage IN ('SDEV', 'SSIT', 'DSIT', 'SUAT', 'DUAT', 'LUAT', 'SPRD', 'LPRD'))
    """)


def downgrade() -> None:
    # Drop the new CHECK constraint
    op.execute("""
    ALTER TABLE artifact_archives DROP CONSTRAINT chk_artifact_archives_stage
    """)

    # Add the original CHECK constraint
    op.execute("""
    ALTER TABLE artifact_archives ADD CONSTRAINT chk_artifact_archives_stage
    CHECK (stage IN ('SDEV', 'SSIT', 'SUAT', 'LUAT', 'SPRD', 'LPRD'))
    """)
