"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/models/company.py
Description  : SQLAlchemy model for TSE companies/symbols
Language     : Python 3.11+
Schema       : tse.companies

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Dr. Aisha Patel (Database Architect)
Contributors      : Dr. Sarah Chen (Schema design)
Cost              : $150 (1 hour × $150/hour)

================================================================================
"""

from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .financial_report import FinancialReport

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    Index,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Company(Base):
    """
    TSE company/symbol information.
    
    Stores information about Tehran Stock Exchange companies with optional
    foreign key to GravityTSE microservice if integration is enabled.
    
    Table: tse.companies
    
    Relationships:
        - financial_reports: One-to-many to FinancialReport
        - gravitytse_company: Many-to-one to gravitytse.companies (optional)
    """

    __tablename__ = "companies"
    __table_args__ = (
        Index("idx_companies_symbol", "symbol"),
        Index("idx_companies_isin", "isin"),
        Index("idx_companies_symbol_latin", "symbol_latin"),
        CheckConstraint("LENGTH(symbol) > 0", name="check_symbol_not_empty"),
        CheckConstraint("LENGTH(isin) = 12", name="check_isin_length"),
        {"schema": "tse"},
    )

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Symbol information (bilingual)
    symbol: Mapped[str] = mapped_column(
        String(10),
        unique=True,
        nullable=False,
        comment="Persian stock symbol (e.g., کاوه)",
    )
    symbol_latin: Mapped[Optional[str]] = mapped_column(
        String(10),
        unique=True,
        nullable=True,
        comment="Latin stock symbol (e.g., KAVEH)",
    )

    # Company name (bilingual)
    company_name_fa: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Persian company name (e.g., کاوه صنعت)",
    )
    company_name_en: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="English company name (e.g., Kaveh Industries)",
    )

    # ISIN (International Securities Identification Number)
    isin: Mapped[str] = mapped_column(
        String(12),
        unique=True,
        nullable=False,
        comment="12-character ISIN code",
    )

    # Industry classification (bilingual)
    industry_fa: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Persian industry name (e.g., فلزات اساسی)",
    )
    industry_en: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="English industry name (e.g., Basic Metals)",
    )

    # Optional foreign key to GravityTSE (conditional integration)
    gravitytse_company_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("gravitytse.companies.id", ondelete="SET NULL"),
        nullable=True,
        comment="Foreign key to gravitytse.companies if integration enabled",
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
    financial_reports: Mapped[List["FinancialReport"]] = relationship(
        "FinancialReport",
        back_populates="company",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<Company(id={self.id}, symbol='{self.symbol}', "
            f"symbol_latin='{self.symbol_latin}', isin='{self.isin}')>"
        )

    def __str__(self) -> str:
        """Human-readable string."""
        return f"{self.symbol} - {self.company_name_fa}"
