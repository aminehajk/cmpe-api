"""Align ProjectType

Revision ID: a5abfcf4e9c9
Revises: 9f521d97f14d
Create Date: 2026-06-05 13:53:31.144129

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a5abfcf4e9c9'
down_revision: Union[str, None] = '9f521d97f14d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
    ALTER TABLE projects DROP CONSTRAINT chk_projects_type
    """)

    # Update existing values
    op.execute("UPDATE projects SET type = 'ROBIN' WHERE type = 'APP'")

    # Add the new CHECK constraint with the updated values
    op.execute("""
    ALTER TABLE projects ADD CONSTRAINT chk_projects_type
    CHECK (type IN ('ROBIN', 'TEAM', 'DEVSERVER'))
    """)


def downgrade() -> None:
    op.execute("""
    ALTER TABLE projects DROP CONSTRAINT chk_projects_type
    """)
    
    op.execute("UPDATE projects SET type = 'APP' WHERE type = 'ROBIN'")

    # Add the new CHECK constraint with the updated values
    op.execute("""
    ALTER TABLE projects ADD CONSTRAINT chk_projects_type
    CHECK (type IN ('APP', 'TEAM'))
    """)