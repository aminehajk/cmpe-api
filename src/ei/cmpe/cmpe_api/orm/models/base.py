from datetime import UTC, datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    added_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False), default=datetime.now(UTC), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.now(UTC),
        server_default=func.now(),
        onupdate=func.now(),
    )
