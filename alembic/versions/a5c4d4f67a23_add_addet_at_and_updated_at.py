"""Add addet_at and updated_at

Revision ID: a5c4d4f67a23
Revises: 141b214491cb
Create Date: 2025-03-05 15:28:00.088095

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a5c4d4f67a23'
down_revision: Union[str, None] = '141b214491cb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # add columns added_at and updated_at
    op.add_column('astro_teams', sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()))
    op.add_column('astro_teams', sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()))

    op.add_column('robin_applications', sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()))
    op.add_column('robin_applications', sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()))

    op.add_column('projects', sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()))
    op.add_column('projects', sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()))

    op.add_column('team_to_services', sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()))
    op.add_column('team_to_services', sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()))

def drop_default_constraint(table_name, column_name):
    """Removes the default constraint of a SQL Server column before dropping it"""
    conn = op.get_bind()
    
    result = conn.execute(
        sa.text(f"""
        SELECT dc.name 
        FROM sys.default_constraints dc
        JOIN sys.columns c ON c.default_object_id = dc.object_id
        JOIN sys.tables t ON t.object_id = c.object_id
        WHERE t.name = :table AND c.name = :column
        """),
        {"table": table_name, "column": column_name}
    ).fetchone()
    
    if result:
        constraint_name = result[0]
        conn.execute(sa.text(f"ALTER TABLE {table_name} DROP CONSTRAINT {constraint_name}"))
        
def downgrade():
    # delete columns in case of rollback
    drop_default_constraint('astro_teams', 'added_at')
    drop_default_constraint('astro_teams', 'updated_at')

    drop_default_constraint('robin_applications', 'added_at')
    drop_default_constraint('robin_applications', 'updated_at')

    drop_default_constraint('projects', 'added_at')
    drop_default_constraint('projects', 'updated_at')

    drop_default_constraint('team_to_services', 'added_at')
    drop_default_constraint('team_to_services', 'updated_at')
    
    op.drop_column('astro_teams', 'added_at')
    op.drop_column('astro_teams', 'updated_at')

    op.drop_column('robin_applications', 'added_at')
    op.drop_column('robin_applications', 'updated_at')

    op.drop_column('projects', 'added_at')
    op.drop_column('projects', 'updated_at')
    
    op.drop_column('team_to_services', 'added_at')
    op.drop_column('team_to_services', 'updated_at')