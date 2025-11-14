"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/models/financial_ratios.py
Description  : SQLAlchemy model for financial ratios (calculated metrics)
Language     : Python 3.11+
Schema       : tse.financial_ratios

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Dr. Aisha Patel (Database Architect)
Cost              : $150 (1 hour × $150/hour)

================================================================================
"""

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


class FinancialRatios(Base):
    """
    Financial ratios table for calculated metrics.
    
    Stores calculated financial ratios from نسبت‌های مالی reports and
    derived from balance sheet and income statement data.
    
    Table: tse.financial_ratios
    
    Relationships:
        - report: One-to-one to FinancialReport
    """

    __tablename__ = "financial_ratios"
    __table_args__ = (
        Index("idx_financial_ratios_report", "report_id"),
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

    # Liquidity Ratios (نسبت‌های نقدینگی)
    current_ratio: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="Current ratio (نسبت جاری)",
    )
    quick_ratio: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="Quick ratio (نسبت آنی)",
    )

    # Profitability Ratios (نسبت‌های سودآوری)
    return_on_assets: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="ROA - Return on assets (بازده دارایی‌ها)",
    )
    return_on_equity: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="ROE - Return on equity (بازده حقوق صاحبان سهام)",
    )
    profit_margin: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="Profit margin (حاشیه سود)",
    )

    # Leverage Ratios (نسبت‌های اهرمی)
    debt_to_equity: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="Debt to equity ratio (نسبت بدهی به حقوق صاحبان سهام)",
    )
    debt_to_assets: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="Debt to assets ratio (نسبت بدهی به دارایی)",
    )

    # Efficiency Ratios (نسبت‌های کارایی)
    asset_turnover: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="Asset turnover (گردش دارایی‌ها)",
    )
    inventory_turnover: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 4),
        nullable=True,
        comment="Inventory turnover (گردش موجودی کالا)",
    )

    # Market Ratios (نسبت‌های بازار)
    earnings_per_share: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2),
        nullable=True,
        comment="EPS - Earnings per share (سود هر سهم)",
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
        back_populates="financial_ratios",
        lazy="joined",
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<FinancialRatios(id={self.id}, report_id={self.report_id}, "
            f"roe={self.return_on_equity}, current_ratio={self.current_ratio})>"
        )
