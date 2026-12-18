"""
Module for the definition of the Artifact model

An Artifact represents the module created from the collections of services
An artifact can have multiple artifact archives (artifactory archives) every single one is based on
user inputs ans a specific stage
"""

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base


class Artifact(Base):
    __tablename__ = "artifacts"
    __mapper_args__ = {"confirm_deleted_rows": False}

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    plan_id: Mapped[int] = mapped_column(Integer, ForeignKey("plans.id"))
    directory_path: Mapped[str | None] = mapped_column(String(255), nullable=True, unique=True)
    validated: Mapped[bool] = mapped_column(Boolean, default=False)
    plan: Mapped["Plan"] = relationship(back_populates="artifacts")  # type: ignore[name-defined]
    artifact_archives: Mapped[list["ArtifactArchive"]] = relationship(  # type: ignore[name-defined]
        back_populates="artifact", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (
            "<Artifact("
            f"id={self.id}, "
            f"plan_id={self.plan_id}, "
            f"directory_path={self.directory_path}, "
            f"validated={self.validated}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}"
            ")>"
        )

    @property
    def version(self) -> str:
        """
        Property that generates the version based on plan_id and artifact id.
        :return: A string in the format "plan_id.artifact_id".
        """
        if self.plan_id is None or self.id is None:
            raise ValueError("Both plan_id and id must be defined to generate the version.")
        return f"{self.plan_id}.{self.id}"
