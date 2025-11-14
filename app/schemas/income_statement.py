"""
IncomeStatement Pydantic schemas for API responses.
"""

from datetime import datetime
from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, computed_field


class IncomeStatementResponse(BaseModel):
    """Schema for income statement API responses with calculated margins."""
    
    id: int
    financial_report_id: int
    
    # Revenue
    revenue: Optional[Decimal] = None
    cost_of_goods_sold: Optional[Decimal] = None
    gross_profit: Optional[Decimal] = None
    
    # Operating
    operating_expenses: Optional[Decimal] = None
    operating_income: Optional[Decimal] = None
    
    # Other income/expenses
    other_income: Optional[Decimal] = None
    other_expenses: Optional[Decimal] = None
    financial_costs: Optional[Decimal] = None
    
    # Profit
    profit_before_tax: Optional[Decimal] = None
    tax_expense: Optional[Decimal] = None
    net_profit: Optional[Decimal] = None
    
    # Per share
    earnings_per_share: Optional[Decimal] = None
    
    # Metadata
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
    
    @computed_field
    @property
    def gross_margin(self) -> Optional[Decimal]:
        """
        Calculate gross profit margin: (Gross Profit / Revenue) * 100.
        
        Returns:
            Decimal percentage or None if data unavailable
        """
        if (self.gross_profit is not None and 
            self.revenue is not None and 
            self.revenue != 0):
            return (self.gross_profit / self.revenue) * 100
        return None
    
    @computed_field
    @property
    def operating_margin(self) -> Optional[Decimal]:
        """
        Calculate operating profit margin: (Operating Income / Revenue) * 100.
        
        Returns:
            Decimal percentage or None if data unavailable
        """
        if (self.operating_income is not None and 
            self.revenue is not None and 
            self.revenue != 0):
            return (self.operating_income / self.revenue) * 100
        return None
    
    @computed_field
    @property
    def net_margin(self) -> Optional[Decimal]:
        """
        Calculate net profit margin: (Net Profit / Revenue) * 100.
        
        Returns:
            Decimal percentage or None if data unavailable
        """
        if (self.net_profit is not None and 
            self.revenue is not None and 
            self.revenue != 0):
            return (self.net_profit / self.revenue) * 100
        return None
