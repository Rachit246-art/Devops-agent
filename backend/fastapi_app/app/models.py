# We are creating a Python representation of the table we already created manually in SSMS.
# We are mapping our existing SSMS table to Python.




from sqlalchemy import Column, Integer, String, DateTime, Text, UniqueConstraint
from sqlalchemy.sql import func

from app.database import Base


class ErrorLog(Base):

    __tablename__ = "ErrorLogs"

    __table_args__ = (
        UniqueConstraint(
            "source",
            "run_id",
            name="uq_errorlogs_source_run"
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # Common error information
    error_message = Column(
        String,
        nullable=False
    )

    solution = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    # CI/CD incident information
    source = Column(
        String(50),
        nullable=True
    )

    workflow_name = Column(
        String(255),
        nullable=True
    )

    job_name = Column(
        String(255),
        nullable=True
    )

    run_id = Column(
        String(100),
        nullable=True
    )

    run_number = Column(
        Integer,
        nullable=True
    )

    repository = Column(
        String(500),
        nullable=True
    )

    branch = Column(
        String(255),
        nullable=True
    )

    commit_sha = Column(
        String(100),
        nullable=True
    )

    failed_stage = Column(
        String(255),
        nullable=True
    )

    build_url = Column(
        String(1000),
        nullable=True
    )

    # Complete CI/CD pipeline logs
    pipeline_logs = Column(
        Text,
        nullable=True
    )
