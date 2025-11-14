"""
ReportType Pydantic schemas for API responses.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class ReportTypeResponse(BaseModel):
    """Schema for report type API responses."""
    
    id: int
    code: str
    name_fa: str
    name_en: str
    description_fa: Optional[str] = None
    description_en: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
