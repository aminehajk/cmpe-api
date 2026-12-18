from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base


class TeamToService(Base):
    __tablename__ = "team_to_services"
    __mapper_args__ = {"confirm_deleted_rows": False}

    astro_team_name: Mapped[str] = mapped_column(ForeignKey("astro_teams.name"), primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"), primary_key=True)

    service: Mapped["Service"] = relationship(back_populates="teams")  # type: ignore[name-defined]
    team: Mapped["AstroTeam"] = relationship(back_populates="services")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return (
            "<TeamToService("
            f"astro_team_name={self.astro_team_name}, "
            f"service_id={self.service_id}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}"
            ")>"
        )
