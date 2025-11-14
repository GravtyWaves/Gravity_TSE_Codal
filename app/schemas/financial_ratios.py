"""
FinancialRatios Pydantic schemas for API responses.
"""

from datetime import datetime
from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class FinancialRatiosResponse(BaseModel):
    """Schema for financial ratios API responses."""
    
    id: int
    financial_report_id: int
    
    # Liquidity ratios
    current_ratio: Optional[Decimal] = None
    quick_ratio: Optional[Decimal] = None
    cash_ratio: Optional[Decimal] = None
    
    # Profitability ratios
    return_on_assets: Optional[Decimal] = None
    return_on_equity: Optional[Decimal] = None
    gross_profit_margin: Optional[Decimal] = None
    net_profit_margin: Optional[Decimal] = None
    
    # Leverage ratios
    debt_to_equity: Optional[Decimal] = None
    debt_to_assets: Optional[Decimal] = None
    equity_multiplier: Optional[Decimal] = None
    
    # Efficiency ratios
    asset_turnover: Optional[Decimal] = None
    inventory_turnover: Optional[Decimal] = None
    receivables_turnover: Optional[Decimal] = None
    
    # Market ratios
    price_to_earnings: Optional[Decimal] = None
    price_to_book: Optional[Decimal] = None
    earnings_per_share: Optional[Decimal] = None
    
    # Metadata
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
