"""
Company Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, field_validator


class CompanyBase(BaseModel):
    """Base schema with common company fields."""
    
    symbol: str
    name_fa: str
    name_en: Optional[str] = None
    industry_fa: Optional[str] = None
    industry_en: Optional[str] = None
    gravity_tse_company_id: Optional[int] = None


class CompanyCreate(CompanyBase):
    """Schema for creating a new company."""
    
    @field_validator('symbol')
    @classmethod
    def validate_symbol(cls, v: str) -> str:
        """Validate symbol is not empty and trimmed."""
        if not v or not v.strip():
            raise ValueError('Symbol cannot be empty')
        return v.strip()
    
    @field_validator('name_fa')
    @classmethod
    def validate_name_fa(cls, v: str) -> str:
        """Validate Persian name is not empty."""
        if not v or not v.strip():
            raise ValueError('Persian name (name_fa) cannot be empty')
        return v.strip()
    
    @field_validator('name_en')
    @classmethod
    def validate_name_en(cls, v: Optional[str]) -> Optional[str]:
        """Validate English name if provided."""
        if v is not None and v.strip():
            return v.strip()
        return None


class CompanyUpdate(BaseModel):
    """Schema for updating an existing company (all fields optional)."""
    
    symbol: Optional[str] = None
    name_fa: Optional[str] = None
    name_en: Optional[str] = None
    industry_fa: Optional[str] = None
    industry_en: Optional[str] = None
    gravity_tse_company_id: Optional[int] = None
    
    @field_validator('symbol', 'name_fa', 'name_en', 'industry_fa', 'industry_en')
    @classmethod
    def validate_strings(cls, v: Optional[str]) -> Optional[str]:
        """Trim strings if provided."""
        if v is not None and isinstance(v, str) and v.strip():
            return v.strip()
        return v if v is None else None


class CompanyResponse(CompanyBase):
    """Schema for company API responses."""
    
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
