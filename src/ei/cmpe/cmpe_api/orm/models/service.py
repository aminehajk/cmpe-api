"""
Module for the definition of the model Service

A Service is the representation of an entity such as :
- VM Rhel8
- VM Postgres
- ...
"""

from typing import Optional

from sqlalchemy import JSON, Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base
from ei.cmpe.cmpe_api.orm.types import CategoryEnum, PlatformEnum, StageEnum, ToolEnum


class Service(Base):
    __tablename__ = "services"
    __mapper_args__ = {"confirm_deleted_rows": False}

    id: Mapped[int] = mapped_column(autoincrement=True, index=True, primary_key=True)
    name: Mapped[str] = mapped_column(String(25), index=True)
    artifactory_url: Mapped[str] = mapped_column(String(255))
    version: Mapped[str] = mapped_column(String(6))
    pipeline: Mapped[str] = mapped_column(String(50))
    stage: Mapped[StageEnum] = mapped_column(Enum(StageEnum), default=StageEnum.PRD)
    input_form: Mapped[list[dict]] = mapped_column(JSON)
    owner_team_name: Mapped[str] = mapped_column(String(4), ForeignKey("astro_teams.name"), nullable=True)
    platform: Mapped[PlatformEnum] = mapped_column(Enum(PlatformEnum, values_callable=lambda x: [e.value for e in x]))
    tool: Mapped[ToolEnum] = mapped_column(Enum(ToolEnum, values_callable=lambda x: [e.value for e in x]))
    category: Mapped[CategoryEnum] = mapped_column(Enum(CategoryEnum, values_callable=lambda x: [e.value for e in x]))

    owner_team: Mapped[Optional["AstroTeam"]] = relationship(  # type: ignore[name-defined]
        foreign_keys=[owner_team_name], back_populates="owned_services"
    )
    plans: Mapped[list["PlanService"]] = relationship(  # type: ignore[name-defined]
        back_populates="service", cascade="all, delete-orphan"
    )
    teams: Mapped[list["TeamToService"]] = relationship(  # type: ignore[name-defined]
        back_populates="service", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("name", "version", name="uq_service_version"),)

    def __repr__(self) -> str:
        return (
            "<Service("
            f"id={self.id}, "
            f"name={self.name}, "
            f"artifactory_url={self.artifactory_url}, "
            f"version={self.version}, "
            f"pipeline={self.pipeline}, "
            f"stage={self.stage}, "
            f"input_form={self.input_form}, "
            f"owner_team_name={self.owner_team_name}, "
            f"platform={self.platform}, "
            f"tool={self.tool}, "
            f"category={self.category}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}"
            ")>"
        )
