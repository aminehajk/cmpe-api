"""delete owner team and owner robin

Revision ID: c51e1788582e
Revises: 843955ec78f5
Create Date: 2025-04-16 10:41:44.881826

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c51e1788582e'
down_revision: Union[str, None] = '843955ec78f5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def drop_foreign_key_constraints(table: str, column: str):
    # Requête pour récupérer les noms des contraintes FK liées à une colonne spécifique
    sql = f"""
    SELECT fk.name 
    FROM sys.foreign_keys AS fk
    INNER JOIN sys.foreign_key_columns AS fkc ON fk.object_id = fkc.constraint_object_id
    INNER JOIN sys.columns AS col ON fkc.parent_column_id = col.column_id AND fkc.parent_object_id = col.object_id
    WHERE col.name = '{column}' AND col.object_id = OBJECT_ID('{table}')
    """
    connection = op.get_bind()
    results = connection.execute(sa.text(sql)).fetchall()

    for row in results:
        constraint_name = row[0]
        op.execute(f'ALTER TABLE {table} DROP CONSTRAINT {constraint_name}')


def upgrade() -> None:
    # Drop foeign key constraints
    drop_foreign_key_constraints("projects", "owner_team_name")
    drop_foreign_key_constraints("projects", "owner_robin_application_name")
    
    # Drop or alter columns
    with op.batch_alter_table("projects") as batch_op:
        batch_op.drop_column("owner_team_name")
        batch_op.drop_column("owner_robin_application_name")
        batch_op.alter_column(
            "responsible_robin_application_name",
            new_column_name="responsible_robin_name"
        )


def downgrade() -> None:
    with op.batch_alter_table("projects") as batch_op:
        batch_op.add_column(sa.Column(
            "owner_team_name",
            sa.String(4),
            sa.ForeignKey("astro_teams.name"),
            nullable=True
        ))
        batch_op.add_column(sa.Column(
            "owner_robin_application_name",
            sa.String(4),
            sa.ForeignKey("robin_applications.name"),
            nullable=True
        ))
        batch_op.alter_column(
            "responsible_robin_name",
            new_column_name="responsible_robin_application_name"
        )
