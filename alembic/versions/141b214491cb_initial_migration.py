"""Initial migration

Revision ID: 141b214491cb
Revises: 
Create Date: 2025-03-03 09:55:38.785496

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '141b214491cb'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # Tables creation
    print("Creating table: astro_teams")
    op.create_table(
        'astro_teams',
        sa.Column('name', sa.String(4), primary_key=True),
    )
    
    print("Creating table: allowed_teams")
    op.create_table(
        'allowed_teams',
        sa.Column('code', sa.String(4), nullable=False),
        sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()),
        sa.PrimaryKeyConstraint('code')
    )

    print("Creating table: robin_applications")
    op.create_table(
        'robin_applications',
        sa.Column('name', sa.String(4), nullable=False),
        sa.Column('description', sa.String(100), nullable=True),
        sa.Column('astro_team_name', sa.String(4), sa.ForeignKey('astro_teams.name'), nullable=True),
        sa.PrimaryKeyConstraint('name')
    )

    print("Creating table: projects")
    op.create_table(
        'projects',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(50), nullable=False, unique=True),
        sa.Column('suffix', sa.String(50), nullable=False),
        sa.Column('description', sa.String(100), nullable=False),
        sa.Column('deleted', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.Column('owner_team_name', sa.String(4), sa.ForeignKey('astro_teams.name'), nullable=True),
        sa.Column('responsible_team_name', sa.String(4), sa.ForeignKey('astro_teams.name'), nullable=True),
        sa.Column('tenant', sa.String(25), nullable=False),
        sa.Column('owner_robin_application_name', sa.String(4), sa.ForeignKey('robin_applications.name'), nullable=True),
        sa.Column('responsible_robin_application_name', sa.String(4), sa.ForeignKey('robin_applications.name'), nullable=True),
        sa.Column('type', sa.String(15), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    # add CHECK CONSTRAINT for MSSQL
    op.execute("""
    ALTER TABLE projects ADD CONSTRAINT chk_projects_tenant
    CHECK (tenant IN ('Banque', 'Lyf', 'Presse'))
    """)
    op.execute("""
    ALTER TABLE projects ADD CONSTRAINT chk_projects_type
    CHECK (type IN ('APP', 'TEAM'))
    """)

    print("Creating table: plans")
    op.create_table(
        'plans',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id']),
        sa.PrimaryKeyConstraint('id')
    )

    print("Creating table: artifacts")
    op.create_table(
        'artifacts',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('plan_id', sa.Integer(), nullable=False),
        sa.Column('directory_path', sa.String(255), nullable=True, unique=True),
        sa.Column('validated', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()),
        sa.ForeignKeyConstraint(['plan_id'], ['plans.id']),
        sa.PrimaryKeyConstraint('id')
    )

    print("Creating table: artifact_archives")
    op.create_table(
        'artifact_archives',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('artifact_id', sa.Integer(), nullable=False),
        sa.Column('artifactory_url', sa.String(255), nullable=True),
        sa.Column('input_request', sa.JSON(), nullable=True),
        sa.Column('stage', sa.String(15), nullable=False),
        sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()),
        sa.ForeignKeyConstraint(['artifact_id'], ['artifacts.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('artifact_id', 'stage', name='uq_artifact_stage')
    )
    # add CHECK CONSTRAINT for MSSQL
    op.execute("""
    ALTER TABLE artifact_archives ADD CONSTRAINT chk_artifact_archives_stage
    CHECK (stage IN ('SDEV', 'SSIT', 'SUAT', 'LUAT', 'SPRD', 'LPRD'))
    """)
    
    print("Creating table: runs")
    op.create_table(
        'runs',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('artifact_archive_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('applicant', sa.String(), nullable=False),
        sa.Column('last_run_date', sa.DateTime(), nullable=True),
        sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()),
        sa.ForeignKeyConstraint(['artifact_archive_id'], ['artifact_archives.id']),
        sa.PrimaryKeyConstraint('id')
    )

    print("Creating table: services")
    op.create_table(
        'services',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(25), nullable=False),
        sa.Column('artifactory_url', sa.String(255), nullable=False),
        sa.Column('version', sa.String(6), nullable=False),
        sa.Column('pipeline', sa.String(50), nullable=False),
        sa.Column('stage', sa.String(15), nullable=False, default='PRD'),
        sa.Column('input_form', sa.JSON(), nullable=True),
        sa.Column('owner_team_name', sa.String(4), sa.ForeignKey('astro_teams.name'), nullable=True),
        sa.Column('platform', sa.String(25), nullable=False),
        sa.Column('tool', sa.String(25), nullable=False),
        sa.Column('category', sa.String(25), nullable=False),
        sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name', 'version', name='uq_service_version')
    )
    op.execute("""
    ALTER TABLE services ADD CONSTRAINT chk_services_stage
    CHECK (stage IN ('DEV', 'SIT', 'UAT', 'PRD'))
    """)
    op.execute("""
    ALTER TABLE services ADD CONSTRAINT chk_services_platform
    CHECK (platform IN ('BareMetal', 'container', 'Virtual machine', 'Config'))
    """)
    op.execute("""
    ALTER TABLE services ADD CONSTRAINT chk_services_tool
    CHECK (tool IN ('Ansible', 'ARIA AUTOMATION', 'Helm', 'TERRAFORM'))
    """)
    op.execute("""
    ALTER TABLE services ADD CONSTRAINT chk_services_category
    CHECK (category IN ('Compute', 'Database', 'Network', 'Security', 'Storage'))
    """)

    print("Creating table: plan_services")
    op.create_table(
        'plan_services',
        sa.Column('plan_id', sa.Integer(), nullable=False),
        sa.Column('service_id', sa.Integer(), nullable=False),
        sa.Column('count', sa.Integer(), nullable=False),
        sa.Column('added_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.getdate(), onupdate=sa.func.getdate()),
        sa.ForeignKeyConstraint(['plan_id'], ['plans.id']),
        sa.ForeignKeyConstraint(['service_id'], ['services.id']),
        sa.PrimaryKeyConstraint('plan_id', 'service_id')
    )

    print("Creating table: team_to_services")
    op.create_table(
        'team_to_services',
        sa.Column('astro_team_name', sa.String(4), sa.ForeignKey('astro_teams.name'), primary_key=True),
        sa.Column('service_id', sa.Integer(), sa.ForeignKey('services.id'), primary_key=True),
        sa.PrimaryKeyConstraint('astro_team_name', 'service_id')
    )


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
    op.execute("""
    ALTER TABLE projects DROP CONSTRAINT chk_projects_tenant
    """)    
    op.execute("""
    ALTER TABLE projects DROP CONSTRAINT chk_projects_type
    """)    
    op.execute("""
    ALTER TABLE artifact_archives DROP CONSTRAINT chk_artifact_archives_stage
    """)
    op.execute("""
    ALTER TABLE services DROP CONSTRAINT chk_services_stage
    """)
    op.execute("""
    ALTER TABLE services DROP CONSTRAINT chk_services_platform
    """)
    op.execute("""
    ALTER TABLE services DROP CONSTRAINT chk_services_tool
    """)
    op.execute("""
    ALTER TABLE services DROP CONSTRAINT chk_services_category
    """)
    
    drop_default_constraint('allowed_teams', 'added_at')
    drop_default_constraint('allowed_teams', 'updated_at')

    drop_default_constraint('plans', 'added_at')
    drop_default_constraint('plans', 'updated_at')

    drop_default_constraint('artifacts', 'added_at')
    drop_default_constraint('artifacts', 'updated_at')

    drop_default_constraint('artifact_archives', 'added_at')
    drop_default_constraint('artifact_archives', 'updated_at')

    drop_default_constraint('runs', 'added_at')
    drop_default_constraint('runs', 'updated_at')

    drop_default_constraint('services', 'added_at')
    drop_default_constraint('services', 'updated_at')

    drop_default_constraint('plan_services', 'added_at')
    drop_default_constraint('plan_services', 'updated_at')

    drop_default_constraint('team_to_services', 'added_at')
    drop_default_constraint('team_to_services', 'updated_at')
    
    op.drop_table('team_to_services')
    op.drop_table('plan_services')
    op.drop_table('services')
    op.drop_table('runs')
    op.drop_table('artifact_archives')
    op.drop_table('artifacts')
    op.drop_table('plans')
    op.drop_table('projects')
    op.drop_table('robin_applications')
    op.drop_table('allowed_teams')
    op.drop_table('astro_teams')

