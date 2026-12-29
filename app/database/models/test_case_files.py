"""TestCaseFile SQLAlchemy model."""

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import mapped_column

from app.database.models.base import Base


class TestCaseFile(Base):
    """A problem's test cases, stored as one JSON document."""

    __tablename__ = "test_case_files"

    path = mapped_column(String(512), primary_key=True)
    content = mapped_column(Text, nullable=False)
    updated_at = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
