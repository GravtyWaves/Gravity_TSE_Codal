"""
BalanceSheet Pydantic schemas for API responses.
"""

from datetime import datetime
from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, computed_field


class BalanceSheetResponse(BaseModel):
    """Schema for balance sheet API responses with calculated fields."""
    
    id: int
    financial_report_id: int
    
    # Assets
    current_assets: Optional[Decimal] = None
    non_current_assets: Optional[Decimal] = None
    total_assets: Optional[Decimal] = None
    
    # Liabilities
    current_liabilities: Optional[Decimal] = None
    non_current_liabilities: Optional[Decimal] = None
    total_liabilities: Optional[Decimal] = None
    
    # Equity
    shareholders_equity: Optional[Decimal] = None
    
    # Metadata
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
    
    @computed_field
    @property
    def working_capital(self) -> Optional[Decimal]:
        """
        Calculate working capital: Current Assets - Current Liabilities.
        
        Returns:
            Decimal or None if data unavailable
        """
        if self.current_assets is not None and self.current_liabilities is not None:
            return self.current_assets - self.current_liabilities
        return None
    
    @computed_field
    @property
    def current_ratio(self) -> Optional[Decimal]:
        """
        Calculate current ratio: Current Assets / Current Liabilities.
        
        Returns:
            Decimal or None if data unavailable or division by zero
        """
        if (self.current_assets is not None and 
            self.current_liabilities is not None and 
            self.current_liabilities != 0):
            return self.current_assets / self.current_liabilities
        return None
    
    @computed_field
    @property
    def debt_to_equity(self) -> Optional[Decimal]:
        """
        Calculate debt-to-equity ratio: Total Liabilities / Shareholders Equity.
        
        Returns:
            Decimal or None if data unavailable or division by zero
        """
        if (self.total_liabilities is not None and 
            self.shareholders_equity is not None and 
            self.shareholders_equity != 0):
            return self.total_liabilities / self.shareholders_equity
        return None
