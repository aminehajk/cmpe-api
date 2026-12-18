"""add created_by, last_updated_by and other fields

Revision ID: 843955ec78f5
Revises: a5c4d4f67a23
Create Date: 2025-04-09 15:39:46.853715

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '843955ec78f5'
down_revision: Union[str, None] = 'a5c4d4f67a23'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column('projects', sa.Column('administration_group', sa.String(length=25), nullable=True))
    op.add_column('projects', sa.Column('distribution_list', sa.String(length=25), nullable=True))
    op.add_column('projects', sa.Column('ad_organizational_unit', sa.String(length=100), nullable=True))
    op.add_column('projects', sa.Column('ci_service_account', sa.String(length=25), nullable=True))
    op.add_column('projects', sa.Column('created_by', sa.String(length=50), nullable=True))
    op.add_column('projects', sa.Column('last_updated_by', sa.String(length=50), nullable=True))
    
    op.execute("ALTER TABLE projects DROP CONSTRAINT chk_projects_tenant")
    op.drop_column('projects', 'tenant')

def downgrade():
    op.drop_column('projects', 'last_updated_by')
    op.drop_column('projects', 'created_by')
    op.drop_column('projects', 'ci_service_account')
    op.drop_column('projects', 'ad_organizational_unit')
    op.drop_column('projects', 'distribution_list')
    op.drop_column('projects', 'administration_group')
    
    op.add_column('projects', sa.Column('tenant', sa.String(25), nullable=True))
    op.execute("UPDATE projects SET tenant = 'Banque' WHERE tenant IS NULL")
    op.execute("""
        ALTER TABLE projects ADD CONSTRAINT chk_projects_tenant
        CHECK (tenant IN ('Banque', 'Lyf', 'Presse'))
    """)