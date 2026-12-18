"""Manage soft-delete on Project.name for recreation

Revision ID: cedad64d8cc3
Revises: 17da5bdaa53c
Create Date: 2026-06-02 16:26:49.739418

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cedad64d8cc3'
down_revision: Union[str, None] = '17da5bdaa53c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # DROP the global unique constraint on projects.name
    op.execute("""
    DECLARE @constraint_name NVARCHAR(255);
    SELECT TOP 1 @constraint_name = kc.name
    FROM sys.key_constraints kc
    JOIN sys.index_columns ic 
        ON ic.object_id = kc.parent_object_id 
        AND ic.index_id = kc.unique_index_id
    JOIN sys.columns c
        ON c.object_id = ic.object_id 
        AND c.column_id = ic.column_id
    WHERE kc.parent_object_id = OBJECT_ID('projects')
        AND kc.type = 'UQ'
        AND c.name = 'name';
    IF @constraint_name IS NOT NULL
        EXEC('ALTER TABLE projects DROP CONSTRAINT [' + @constraint_name + ']');
    """)
    # Create partial unique index: only with non-deleted projects
    op.execute("""
    CREATE UNIQUE INDEX uix_projects_name_active ON projects (name) WHERE deleted = 0
    """)

def downgrade() -> None:
    op.execute("DROP INDEX uix_projects_name active ON projects")
    op.execute("ALTER TABLE projects ADD CONTRAINT uq_projects_name UNIQUE (name)")
