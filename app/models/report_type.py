"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/models/report_type.py
Description  : SQLAlchemy model for financial report types lookup table
Language     : Python 3.11+
Schema       : tse.report_types

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Dr. Aisha Patel (Database Architect)
Cost              : $75 (0.5 hours × $150/hour)

================================================================================
"""

from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .financial_report import FinancialReport

from sqlalchemy import Integer, String, DateTime, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ReportType(Base):
    """
    Financial report types lookup table.
    
    Stores the 10 types of financial reports supported by the system:
    1. Balance Sheet (ترازنامه)
    2. Income Statement (سود و زیان)
    3. Cost of Goods Sold (بهای تمام شده)
    4. Operating Revenue (درآمدهای عملیاتی)
    5. Overhead Costs (سربار)
    6. Monthly Performance (عملکرد ماهانه)
    7. Inventory Turnover (گردش موجودی)
    8. Raw Materials (مواد اولیه)
    9. Financial Ratios (نسبت‌های مالی)
    10. General Expenses (هزینه‌های عمومی)
    
    Table: tse.report_types
    
    Relationships:
        - financial_reports: One-to-many to FinancialReport
    """

    __tablename__ = "report_types"
    __table_args__ = (
        CheckConstraint("LENGTH(code) > 0", name="check_code_not_empty"),
        CheckConstraint("LENGTH(name_fa) > 0", name="check_name_fa_not_empty"),
        {"schema": "tse"},
    )

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Report type code (English, unique)
    code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        comment="Unique report type code (e.g., 'balance_sheet')",
    )

    # Report type name (bilingual)
    name_fa: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Persian report type name (e.g., 'ترازنامه')",
    )
    name_en: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="English report type name (e.g., 'Balance Sheet')",
    )

    # Description (bilingual)
    description_fa: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Persian description",
    )
    description_en: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="English description",
    )

    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Record creation timestamp",
    )

    # Relationships
    financial_reports: Mapped[List["FinancialReport"]] = relationship(
        "FinancialReport",
        back_populates="report_type",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<ReportType(id={self.id}, code='{self.code}', name_fa='{self.name_fa}')>"

    def __str__(self) -> str:
        """Human-readable string."""
        return f"{self.code} - {self.name_fa}"
