"""
ORM model for Team entity
A "Team" is a EID/EIP team registered in Astro.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base


class AstroTeam(Base):
    __tablename__ = "astro_teams"
    __mapper_args__ = {"confirm_deleted_rows": False}

    name: Mapped[str] = mapped_column(String(4), primary_key=True, index=True)
    responsible_team_projects: Mapped[list["Project"]] = relationship(  # type: ignore[name-defined]
        foreign_keys="Project.responsible_team_name", back_populates="astro_responsible_team"
    )
    robins: Mapped[list["RobinApplication"]] = relationship(  # type: ignore[name-defined]
        back_populates="astro_team", cascade="all, delete-orphan"
    )
    services: Mapped[list["TeamToService"]] = relationship(  # type: ignore[name-defined]
        back_populates="team", cascade="all, delete-orphan"
    )
    owned_services: Mapped[list["Service"]] = relationship(  # type: ignore[name-defined]
        foreign_keys="Service.owner_team_name", back_populates="owner_team"
    )

    def __repr__(self) -> str:
        return f"<AstroTeam(name={self.name}, added_at={self.added_at}, updated_at={self.updated_at})>"
