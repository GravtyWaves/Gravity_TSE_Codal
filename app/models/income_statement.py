"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/models/income_statement.py
Description  : SQLAlchemy model for income statement details (denormalized)
Language     : Python 3.11+
Schema       : tse.income_statements

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Dr. Aisha Patel (Database Architect)
Cost              : $187.50 (1.25 hours × $150/hour)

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


class IncomeStatement(Base):
    """
    Income statement details (denormalized for query performance).
    
    Stores key income statement figures extracted from سود و زیان reports.
    Denormalized table for fast queries on revenue, expenses, and profit.
    
    Table: tse.income_statements
    
    Relationships:
        - report: One-to-one to FinancialReport
    """

    __tablename__ = "income_statements"
    __table_args__ = (
        Index("idx_income_statements_report", "report_id"),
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

    # Revenue (درآمد)
    total_revenue: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Total revenue (مجموع درآمد)",
    )
    operating_revenue: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Operating revenue (درآمد عملیاتی)",
    )
    non_operating_revenue: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Non-operating revenue (درآمد غیرعملیاتی)",
    )

    # Cost of Goods Sold (بهای تمام شده)
    cost_of_goods_sold: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Cost of goods sold (بهای تمام شده کالای فروش رفته)",
    )

    # Gross Profit (سود ناخالص)
    gross_profit: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Gross profit (سود ناخالص)",
    )

    # Operating Expenses (هزینه‌های عملیاتی)
    operating_expenses: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Operating expenses (مجموع هزینه‌های عملیاتی)",
    )
    selling_expenses: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Selling expenses (هزینه‌های فروش)",
    )
    administrative_expenses: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Administrative expenses (هزینه‌های اداری)",
    )

    # Operating Profit (سود عملیاتی)
    operating_profit: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Operating profit (سود عملیاتی)",
    )

    # Net Profit (سود خالص)
    net_profit: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(20, 2),
        nullable=True,
        comment="Net profit (سود خالص)",
    )

    # Earnings Per Share (سود هر سهم)
    earnings_per_share: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2),
        nullable=True,
        comment="Earnings per share (سود هر سهم)",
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
        back_populates="income_statement",
        lazy="joined",
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<IncomeStatement(id={self.id}, report_id={self.report_id}, "
            f"total_revenue={self.total_revenue}, net_profit={self.net_profit}, "
            f"eps={self.earnings_per_share})>"
        )

    @property
    def profit_margin(self) -> Optional[float]:
        """Calculate profit margin (net_profit / total_revenue)."""
        if self.total_revenue and self.total_revenue != 0:
            return float(self.net_profit / self.total_revenue) * 100
        return None

    @property
    def gross_margin(self) -> Optional[float]:
        """Calculate gross margin (gross_profit / total_revenue)."""
        if self.total_revenue and self.total_revenue != 0:
            return float(self.gross_profit / self.total_revenue) * 100
        return None
