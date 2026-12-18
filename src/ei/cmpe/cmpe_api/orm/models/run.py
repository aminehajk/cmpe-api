"""
Definition of the model Run, describing the table "runs".

A run describe the execution of the deployment of an artifact on a stage.
"""

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ei.cmpe.cmpe_api.orm.models.base import Base
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum, RunTypeEnum


class Run(Base):
    __tablename__ = "runs"
    __mapper_args__ = {"confirm_deleted_rows": False}

    id: Mapped[int] = mapped_column(autoincrement=True, index=True, primary_key=True)
    artifact_archive_id: Mapped[int] = mapped_column(ForeignKey("artifact_archives.id"), nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=True)
    applicant: Mapped[str] = mapped_column(String)
    last_run_date: Mapped[datetime] = mapped_column(DateTime)
    workspace_id: Mapped[str] = mapped_column(String(50), nullable=True)
    workspace_name: Mapped[str] = mapped_column(String(255), nullable=True)
    terraform_run_id: Mapped[str] = mapped_column(String(50), nullable=True)
    stage: Mapped[RegionStageEnum] = mapped_column(Enum(RegionStageEnum), nullable=True)
    run_type: Mapped[RunTypeEnum] = mapped_column(Enum(RunTypeEnum), nullable=True)

    artifact_archive: Mapped["ArtifactArchive"] = relationship(back_populates="runs")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return (
            "<Run("
            f"id={self.id}, "
            f"artifact_archive_id={self.artifact_archive_id}, "
            f"status={self.status}, "
            f"applicant={self.applicant}, "
            f"last_run_date={self.last_run_date}, "
            f"workspace_id={self.workspace_id}, "
            f"workspace_name={self.workspace_name}, "
            f"terraform_run_id={self.terraform_run_id}, "
            f"stage={self.stage}, "
            f"run_type={self.run_type}, "
            f"added_at={self.added_at}, "
            f"updated_at={self.updated_at}"
            ")>"
        )
