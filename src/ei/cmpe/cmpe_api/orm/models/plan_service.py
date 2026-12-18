"""
Module for the definition of the model PlanService

A PlanService is the representation of the link between a plan and a service,
or the collection of services of a plan.
"""

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base


class PlanService(Base):
    __tablename__ = "plan_services"
    __mapper_args__ = {"confirm_deleted_rows": False}

    plan_id: Mapped[int] = mapped_column(ForeignKey("plans.id"), primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"), primary_key=True)
    count: Mapped[int]

    plan: Mapped["Plan"] = relationship(back_populates="services")  # type: ignore[name-defined]
    service: Mapped["Service"] = relationship(back_populates="plans")  # type: ignore[name-defined]
    # artifact: Mapped["Artifact"] = relationship(back_populates="plans")

    def __repr__(self) -> str:
        return (
            "<PlanService("
            f"plan_id={self.plan_id}, "
            f"service_id={self.service_id}, "
            f"count={self.count}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}"
            ")>"
        )
