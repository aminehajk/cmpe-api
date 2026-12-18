"""Update runs management

Revision ID: 2fa425853e1b
Revises: a5abfcf4e9c9
Create Date: 2026-06-02 10:30:40.614845

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2fa425853e1b'
down_revision: Union[str, None] = 'a5abfcf4e9c9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Ajouter les colonnes en nullable=True pour pouvoir exécuter des mises à jour
    op.add_column('runs', sa.Column('workspace_id', sa.String(length=50), nullable=True))
    op.add_column('runs', sa.Column('workspace_name', sa.String(length=255), nullable=True))
    op.add_column('runs', sa.Column('terraform_run_id', sa.String(length=50), nullable=True))
    
    # Correction run_type : on garde server_default pour éviter le crash (données hétérogènes)
    op.add_column('runs', sa.Column('run_type', sa.String(length=20), nullable=False, server_default='APPLY'))
    
    # Correction stage : ajout nullable d'abord (pour ne pas bloquer)
    op.add_column('runs', sa.Column('stage', sa.String(length=10), nullable=True)) 

    # 2. Mettre à jour les données existantes pour stage depuis artifact_archives
    op.execute("""
        UPDATE R 
        SET R.stage = AA.stage
        FROM runs R
        INNER JOIN artifact_archives AA ON R.artifact_archive_id = AA.id
    """)
    
    # 3. Passer la colonne stage en NOT NULL maintenant qu'elle est remplie
    op.alter_column('runs', 'stage', existing_type=sa.String(length=10), nullable=False)

    # 4. Mettre à jour last_run_date (comme avant)
    op.execute("UPDATE runs SET last_run_date = added_at WHERE last_run_date IS NULL")
    op.alter_column('runs', 'last_run_date', existing_type=sa.DATETIME(), nullable=False)

    # 5. Ajouter les contraintes de validation
    op.execute("""
    ALTER TABLE runs ADD CONSTRAINT chk_runs_stage
    CHECK (stage IS NULL OR stage IN ('SDEV', 'SSIT', 'DSIT', 'SUAT', 'DUAT', 'LUAT', 'SPRD', 'LPRD'))
    """)

    op.execute("""
    ALTER TABLE runs ADD CONSTRAINT chk_runs_run_type
    CHECK (run_type IS NULL OR run_type IN ('APPLY', 'DESTROY'))
    """)


def downgrade() -> None:
    op.execute("ALTER TABLE runs DROP CONSTRAINT chk_runs_run_type")
    op.execute("ALTER TABLE runs DROP CONSTRAINT chk_runs_stage")

    op.alter_column('runs', 'last_run_date', existing_type=sa.DATETIME(), nullable=True)
    
    op.drop_column('runs', 'terraform_run_id')
    op.drop_column('runs', 'workspace_name')
    op.drop_column('runs', 'workspace_id')
    op.drop_column('runs', 'run_type')
    op.drop_column('runs', 'stage')