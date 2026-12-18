"""
An AllowedTeam represents a team allowed to use the application.

It is composed of multiples attributes :
- code : code of the team, for example 3P30 (our team)
- added_at : date of addition of the team
- updated_at : date of last update of the team (might never happen)
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ei.cmpe.cmpe_api.orm.models.base import Base


class AllowedTeam(Base):
    __tablename__ = "allowed_teams"
    __mapper_args__ = {"confirm_deleted_rows": False}

    code: Mapped[str] = mapped_column(String(4), primary_key=True, index=True)

    def __repr__(self) -> str:
        return f"<AllowedTeam(code={self.code}, added_at={self.added_at}, updated_at={self.updated_at})>"
