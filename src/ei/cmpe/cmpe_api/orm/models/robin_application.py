from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base


class RobinApplication(Base):
    __tablename__ = "robin_applications"
    __mapper_args__ = {"confirm_deleted_rows": False}

    name: Mapped[str] = mapped_column(String(4), primary_key=True, index=True)
    description: Mapped[str] = mapped_column(String(100), index=True)
    astro_team_name: Mapped[str] = mapped_column(String(4), ForeignKey("astro_teams.name"))

    responsible_robin_projects: Mapped[list["Project"]] = relationship(  # type: ignore[name-defined]
        foreign_keys="Project.responsible_robin_name",
        back_populates="responsible_robin",
    )
    astro_team: Mapped["AstroTeam"] = relationship(back_populates="robins")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return (
            "<RobinApplication("
            f"name={self.name}, "
            f"description={self.description}, "
            f"astro_team_name={self.astro_team_name}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}"
            ")>"
        )
