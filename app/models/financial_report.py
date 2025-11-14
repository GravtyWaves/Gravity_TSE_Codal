"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/models/financial_report.py
Description  : SQLAlchemy model for financial reports (main table)
Language     : Python 3.11+
Schema       : tse.financial_reports

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Dr. Aisha Patel (Database Architect)
Cost              : $225 (1.5 hours × $150/hour)

================================================================================
"""

from datetime import datetime, date
from typing import Optional, Dict, Any, List, TYPE_CHECKING
import enum

if TYPE_CHECKING:
    from .company import Company
    from .report_type import ReportType
    from .balance_sheet import BalanceSheet
    from .income_statement import IncomeStatement
    from .financial_ratios import FinancialRatios
    from .parsing_job import ParsingJob

from sqlalchemy import (
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    Index,
    CheckConstraint,
    Enum as SQLEnum,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.core.database import Base


class FiscalPeriod(str, enum.Enum):
    """Fiscal period enumeration."""
    Q1 = "Q1"  # First quarter
    Q2 = "Q2"  # Second quarter
    Q3 = "Q3"  # Third quarter
    Q4 = "Q4"  # Fourth quarter / Annual
    ANNUAL = "ANNUAL"  # Full year
    MONTHLY = "MONTHLY"  # Monthly reports


class FinancialReport(Base):
    """
    Main financial reports table storing all report types.
    
    Stores financial data from MHTML files with flexible JSONB column
    for report-specific data. Links to Company and ReportType via foreign keys.
    
    Table: tse.financial_reports
    
    Relationships:
        - company: Many-to-one to Company
        - report_type: Many-to-one to ReportType
        - balance_sheet: One-to-one to BalanceSheet
        - income_statement: One-to-one to IncomeStatement
        - financial_ratios: One-to-one to FinancialRatios
        - parsing_job: Many-to-one to ParsingJob
    """

    __tablename__ = "financial_reports"
    __table_args__ = (
        Index("idx_financial_reports_company", "company_id"),
        Index("idx_financial_reports_type", "report_type_id"),
        Index("idx_financial_reports_year", "fiscal_year"),
        Index("idx_financial_reports_period", "period"),
        Index("idx_financial_reports_date", "report_date"),
        CheckConstraint(
            "fiscal_year >= 1300 AND fiscal_year <= 1500",
            name="check_fiscal_year_range"
        ),
        {"schema": "tse"},
    )

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Foreign keys
    company_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("tse.companies.id", ondelete="CASCADE"),
        nullable=False,
        comment="Reference to tse.companies",
    )
    report_type_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("tse.report_types.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Reference to tse.report_types",
    )

    # Report identification
    fiscal_year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Fiscal year (Persian/Shamsi calendar, e.g., 1402)",
    )
    period: Mapped[FiscalPeriod] = mapped_column(
        SQLEnum(FiscalPeriod, name="fiscal_period", schema="tse"),
        nullable=False,
        comment="Fiscal period (Q1, Q2, Q3, Q4, ANNUAL, MONTHLY)",
    )
    report_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="Report publication date",
    )

    # File information
    source_file_path: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Original MHTML file path",
    )
    source_file_hash: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        comment="SHA-256 hash of source file for deduplication",
    )

    # Flexible data storage (JSONB for report-specific data)
    raw_data: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Raw parsed data from MHTML (flexible structure)",
    )
    report_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Additional metadata (parser version, warnings, etc.)",
    )

    # Processing information
    parsing_job_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("tse.parsing_jobs.id", ondelete="SET NULL"),
        nullable=True,
        comment="Reference to parsing job that created this report",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Record creation timestamp",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Record last update timestamp",
    )

    # Relationships
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="financial_reports",
        lazy="joined",
    )
    report_type: Mapped["ReportType"] = relationship(
        "ReportType",
        back_populates="financial_reports",
        lazy="joined",
    )
    balance_sheet: Mapped[Optional["BalanceSheet"]] = relationship(
        "BalanceSheet",
        back_populates="report",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    income_statement: Mapped[Optional["IncomeStatement"]] = relationship(
        "IncomeStatement",
        back_populates="report",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    financial_ratios: Mapped[Optional["FinancialRatios"]] = relationship(
        "FinancialRatios",
        back_populates="report",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    parsing_job: Mapped[Optional["ParsingJob"]] = relationship(
        "ParsingJob",
        back_populates="reports",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<FinancialReport(id={self.id}, company_id={self.company_id}, "
            f"report_type_id={self.report_type_id}, fiscal_year={self.fiscal_year}, "
            f"period='{self.period}')>"
        )

    def __str__(self) -> str:
        """Human-readable string."""
        company_symbol = self.company.symbol if self.company else "Unknown"
        report_type_name = self.report_type.name_fa if self.report_type else "Unknown"
        return f"{company_symbol} - {report_type_name} - {self.fiscal_year} {self.period.value}"
