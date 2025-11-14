"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/models/parsing_job.py
Description  : SQLAlchemy model for parsing job tracking
Language     : Python 3.11+
Schema       : tse.parsing_jobs

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Dr. Aisha Patel (Database Architect)
Cost              : $150 (1 hour × $150/hour)

================================================================================
"""

from datetime import datetime
from typing import Optional, List, Dict, Any, TYPE_CHECKING
from enum import Enum as PyEnum

if TYPE_CHECKING:
    from .financial_report import FinancialReport

from sqlalchemy import (
    Integer,
    String,
    Text,
    DateTime,
    Enum as SQLEnum,
    Index,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ParsingJobStatus(str, PyEnum):
    """Parsing job status enumeration."""
    PENDING = "PENDING"  # Job created, not started
    RUNNING = "RUNNING"  # Job in progress
    COMPLETED = "COMPLETED"  # Job completed successfully
    FAILED = "FAILED"  # Job failed with errors
    CANCELLED = "CANCELLED"  # Job cancelled by user


class ParsingJob(Base):
    """
    Parsing job tracking table.
    
    Tracks MHTML parsing jobs for bulk imports and background processing.
    Records start time, end time, status, and any errors encountered.
    
    Table: tse.parsing_jobs
    
    Relationships:
        - reports: One-to-many to FinancialReport
    """

    __tablename__ = "parsing_jobs"
    __table_args__ = (
        Index("idx_parsing_jobs_status", "status"),
        Index("idx_parsing_jobs_created", "created_at"),
        {"schema": "tse"},
    )

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Job identification
    job_name: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Human-readable job name",
    )

    # Job status
    status: Mapped[ParsingJobStatus] = mapped_column(
        SQLEnum(ParsingJobStatus, name="parsing_job_status", schema="tse"),
        nullable=False,
        default=ParsingJobStatus.PENDING,
        comment="Job status (PENDING, RUNNING, COMPLETED, FAILED, CANCELLED)",
    )

    # File information
    total_files: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Total number of files to process",
    )
    processed_files: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Number of files processed so far",
    )
    successful_files: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Number of successfully processed files",
    )
    failed_files: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Number of failed files",
    )

    # Error tracking
    error_message: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Error message if job failed",
    )
    error_details: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Detailed error information (stack trace, file names, etc.)",
    )

    # Job metadata
    job_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Additional job metadata (parser config, filters, etc.)",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Job creation timestamp",
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="Job start timestamp",
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="Job completion timestamp",
    )

    # Relationships
    reports: Mapped[List["FinancialReport"]] = relationship(
        "FinancialReport",
        back_populates="parsing_job",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<ParsingJob(id={self.id}, status='{self.status.value}', "
            f"processed={self.processed_files}/{self.total_files})>"
        )

    @property
    def progress_percentage(self) -> float:
        """Calculate job progress percentage."""
        if self.total_files > 0:
            return (self.processed_files / self.total_files) * 100
        return 0.0

    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage."""
        if self.processed_files > 0:
            return (self.successful_files / self.processed_files) * 100
        return 0.0

    @property
    def duration_seconds(self) -> Optional[float]:
        """Calculate job duration in seconds."""
        if self.started_at and self.completed_at:
            delta = self.completed_at - self.started_at
            return delta.total_seconds()
        return None
