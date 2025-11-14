"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/models/balance_sheet.py
Description  : SQLAlchemy model for balance sheet details (denormalized)
Language     : Python 3.11+
Schema       : tse.balance_sheets

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Dr. Aisha Patel (Database Architect)
Cost              : $187.50 (1.25 hours × $150/hour)

================================================================================
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional, TYPE_CHECKING
from decimal import Decimal

if TYPE_CHECKING:
    from .financial_report import FinancialReport

from sqlalchemy import (
    Integer,
    Numeric,
    DateTime,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class BalanceSheet(Base):
    """
    Balance sheet details (denormalized for query performance).
    
    Stores key balance sheet figures extracted from ترازنامه reports.
    Denormalized table for fast queries on assets, liabilities, and equity.
    
    Table: tse.balance_sheets
    
    Relationships:
        - report: One-to-one to FinancialReport
    """

    __tablename__ = "balance_sheets"
    __table_args__ = (
        Index("idx_balance_sheets_report", "report_id"),
        {"schema": "tse"},
    )

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Foreign key to financial_reports
    report_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("tse.financial_reports.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        comment="One-to-one reference to financial_reports",
    )

    # Assets (دارایی‌ها)
    total_assets: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Total assets (مجموع دارایی‌ها)",
    )
    current_assets: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Current assets (دارایی‌های جاری)",
    )
    non_current_assets: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Non-current assets (دارایی‌های غیرجاری)",
    )

    # Liabilities (بدهی‌ها)
    total_liabilities: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Total liabilities (مجموع بدهی‌ها)",
    )
    current_liabilities: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Current liabilities (بدهی‌های جاری)",
    )
    non_current_liabilities: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Non-current liabilities (بدهی‌های غیرجاری)",
    )

    # Equity (حقوق صاحبان سهام)
    total_equity: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Total equity (مجموع حقوق صاحبان سهام)",
    )
    retained_earnings: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Retained earnings (سود انباشته)",
    )
    share_capital: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Share capital (سرمایه)",
    )

    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Record creation timestamp",
    )

    # Relationships
    report: Mapped["FinancialReport"] = relationship(
        "FinancialReport",
        back_populates="balance_sheet",
        lazy="joined",
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<BalanceSheet(id={self.id}, report_id={self.report_id}, "
            f"total_assets={self.total_assets}, total_liabilities={self.total_liabilities}, "
            f"total_equity={self.total_equity})>"
        )

    @property
    def debt_to_equity_ratio(self) -> Optional[float]:
        """Calculate debt-to-equity ratio."""
        if self.total_equity and self.total_equity != 0:
            return float(self.total_liabilities / self.total_equity)
        return None

    @property
    def current_ratio(self) -> Optional[float]:
        """Calculate current ratio (current assets / current liabilities)."""
        if self.current_liabilities and self.current_liabilities != 0:
            return float(self.current_assets / self.current_liabilities)
        return None
