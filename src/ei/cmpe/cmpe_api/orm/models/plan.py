"""
Module for the definition of the model Plan

A Plan is the representation of the collection of services to deploy.
"""

from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base


class Plan(Base):
    __tablename__ = "plans"
    __mapper_args__ = {"confirm_deleted_rows": False}

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))

    project: Mapped["Project"] = relationship(back_populates="plans")  # type: ignore[name-defined]
    services: Mapped[list["PlanService"]] = relationship(  # type: ignore[name-defined]
        back_populates="plan", cascade="all, delete-orphan"
    )
    artifacts: Mapped[list["Artifact"]] = relationship(  # type: ignore[name-defined]
        back_populates="plan", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (
            "<Plan("
            f"id={self.id}, "
            f"project_id={self.project_id}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}"
            ")>"
        )
