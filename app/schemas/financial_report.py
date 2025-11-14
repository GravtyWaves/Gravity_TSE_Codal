"""
FinancialReport Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, ConfigDict, field_validator


class FiscalPeriod(str, Enum):
    """Fiscal period enum matching SQLAlchemy model."""
    Q1 = "Q1"
    Q2 = "Q2"
    Q3 = "Q3"
    Q4 = "Q4"
    ANNUAL = "ANNUAL"


class FinancialReportBase(BaseModel):
    """Base schema with common financial report fields."""
    
    company_id: int
    report_type_id: int
    fiscal_year: int
    fiscal_period: FiscalPeriod
    report_date: datetime
    data: Dict[str, Any]
    source_file: Optional[str] = None
    parsing_job_id: Optional[int] = None


class FinancialReportCreate(FinancialReportBase):
    """Schema for creating a new financial report."""
    
    @field_validator('fiscal_year')
    @classmethod
    def validate_fiscal_year(cls, v: int) -> int:
        """Validate fiscal year is reasonable (1300-1500 for Persian calendar)."""
        if v < 1300 or v > 1500:
            raise ValueError(f'Fiscal year must be between 1300 and 1500 (Persian calendar), got {v}')
        return v
    
    @field_validator('data')
    @classmethod
    def validate_data(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        """Validate data is not empty."""
        if not v or len(v) == 0:
            raise ValueError('Financial report data cannot be empty')
        return v


class FinancialReportResponse(FinancialReportBase):
    """Schema for financial report API responses."""
    
    id: int
    created_at: datetime
    updated_at: datetime
    
    # Optional nested relationships (can be loaded separately)
    company: Optional[Any] = None
    report_type: Optional[Any] = None
    balance_sheet: Optional[Any] = None
    income_statement: Optional[Any] = None
    financial_ratios: Optional[Any] = None
    
    model_config = ConfigDict(from_attributes=True)
