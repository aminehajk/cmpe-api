"""
Module for the definition of the Project model
"""

from sqlalchemy import Enum, ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base
from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum


class Project(Base):
    __tablename__ = "projects"
    __mapper_args__ = {"confirm_deleted_rows": False}

    id: Mapped[int] = mapped_column(autoincrement=True, index=True, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), index=True)  # TODO Could be primary key
    suffix: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(String(100))
    administration_group: Mapped[str] = mapped_column(String(50))
    distribution_list: Mapped[str] = mapped_column(String(100))
    ad_organizational_unit: Mapped[str] = mapped_column(String(100))
    ci_service_account: Mapped[str] = mapped_column(String(25))
    created_by: Mapped[str] = mapped_column(String(50))
    last_updated_by: Mapped[str] = mapped_column(String(50))
    deleted: Mapped[bool] = mapped_column(default=False)
    responsible_team_name: Mapped[str] = mapped_column(String(4), ForeignKey("astro_teams.name"), nullable=True)
    responsible_robin_name: Mapped[str] = mapped_column(String(4), ForeignKey("robin_applications.name"), nullable=True)
    type: Mapped[ProjectTypeEnum] = mapped_column(Enum(ProjectTypeEnum))

    astro_responsible_team: Mapped["AstroTeam"] = relationship(  # type: ignore[name-defined]
        foreign_keys=[responsible_team_name], back_populates="responsible_team_projects"
    )
    responsible_robin: Mapped["RobinApplication"] = relationship(  # type: ignore[name-defined]
        foreign_keys=[responsible_robin_name],
        back_populates="responsible_robin_projects",
    )
    plans: Mapped[list["Plan"]] = relationship(  # type: ignore[name-defined]
        back_populates="project", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index(
            "uix_projetcs_name_active",
            "name",
            unique=True,
            mssql_where=text("deleted = 0"),
            sqlite_where=text("deleted = 0"),
        ),
    )

    def __repr__(self) -> str:
        return (
            "<Project("
            f"id={self.id}, "
            f"name={self.name}, "
            f"suffix={self.suffix}, "
            f"description={self.description}, "
            f"created_by={self.created_by}, "
            f"last_updated_by={self.last_updated_by}, "
            f"administration_group={self.administration_group}, "
            f"distribution_list={self.distribution_list}, "
            f"ad_organizational_unit={self.ad_organizational_unit}, "
            f"ci_service_account={self.ci_service_account}, "
            f"type={self.type}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}, "
            f"deleted={self.deleted}"
            ")>"
        )
