"""Data correction for Enum

Revision ID: 9f521d97f14d
Revises: cedad64d8cc3
Create Date: 2026-06-05 15:33:05.649130

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9f521d97f14d'
down_revision: Union[str, None] = 'cedad64d8cc3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
      # platform: noms → valeurs
      op.execute("UPDATE services SET platform = 'BareMetal' WHERE platform = 'BAREMETAL'")
      op.execute("UPDATE services SET platform = 'container' WHERE platform = 'CONTAINER'")
      op.execute("UPDATE services SET platform = 'Virtual machine' WHERE platform = 'VIRTUAL_MACHINE'")
      op.execute("UPDATE services SET platform = 'Config' WHERE platform = 'CONFIG'")

      # tool: noms → valeurs
      op.execute("UPDATE services SET tool = 'Ansible' WHERE tool = 'ANSIBLE'")
      op.execute("UPDATE services SET tool = 'ARIA AUTOMATION' WHERE tool = 'ARIA_AUTOMATION'")
      op.execute("UPDATE services SET tool = 'Helm' WHERE tool = 'HELM'")
      # tool=TERRAFORM : nom = valeur, rien à faire

      # category: noms → valeurs
      op.execute("UPDATE services SET category = 'Compute' WHERE category = 'COMPUTE'")
      op.execute("UPDATE services SET category = 'Database' WHERE category = 'DATABASE'")
      op.execute("UPDATE services SET category = 'Network' WHERE category = 'NETWORK'")
      op.execute("UPDATE services SET category = 'Security' WHERE category = 'SECURITY'")
      op.execute("UPDATE services SET category = 'Storage' WHERE category = 'STORAGE'")

def downgrade() -> None:
      # platform: valeurs → noms
      op.execute("UPDATE services SET platform = 'BAREMETAL' WHERE platform = 'BareMetal'")
      op.execute("UPDATE services SET platform = 'CONTAINER' WHERE platform = 'container'")
      op.execute("UPDATE services SET platform = 'VIRTUAL_MACHINE' WHERE platform = 'Virtual machine'")
      op.execute("UPDATE services SET platform = 'CONFIG' WHERE platform = 'Config'")

      # tool: valeurs → noms
      op.execute("UPDATE services SET tool = 'ANSIBLE' WHERE tool = 'Ansible'")
      op.execute("UPDATE services SET tool = 'ARIA_AUTOMATION' WHERE tool = 'ARIA AUTOMATION'")
      op.execute("UPDATE services SET tool = 'HELM' WHERE tool = 'Helm'")

      # category: valeurs → noms
      op.execute("UPDATE services SET category = 'COMPUTE' WHERE category = 'Compute'")
      op.execute("UPDATE services SET category = 'DATABASE' WHERE category = 'Database'")
      op.execute("UPDATE services SET category = 'NETWORK' WHERE category = 'Network'")
      op.execute("UPDATE services SET category = 'SECURITY' WHERE category = 'Security'")
      op.execute("UPDATE services SET category = 'STORAGE' WHERE category = 'Storage'")
