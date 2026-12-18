"""
Module for the definition of the ArtifactArchive model

An ArtifactArchive represents the artifactory archive created from the collections of services
with user inputs and a stage
"""

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum


class ArtifactArchive(Base):
    __tablename__ = "artifact_archives"
    __mapper_args__ = {"confirm_deleted_rows": False}

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    artifact_id: Mapped[int] = mapped_column(Integer, ForeignKey("artifacts.id"))
    artifact: Mapped["Artifact"] = relationship(back_populates="artifact_archives")  # type: ignore[name-defined]
    artifactory_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    input_request: Mapped[dict] = mapped_column(JSON, nullable=True)
    stage: Mapped[RegionStageEnum] = mapped_column(Enum(RegionStageEnum))
    runs: Mapped[list["Run"]] = relationship(  # type: ignore[name-defined]
        back_populates="artifact_archive", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("artifact_id", "stage", name="uq_artifact_stage"),)

    def __repr__(self) -> str:
        return (
            "<ArtifactArchive("
            f"id={self.id}, "
            f"artifact_id={self.artifact_id}, "
            f"artifactory_url={self.artifactory_url}, "
            f"input_request={self.input_request}, "
            f"stage={self.stage}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}"
            ")>"
        )
