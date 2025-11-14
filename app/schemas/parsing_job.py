"""
ParsingJob Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, ConfigDict, computed_field


class ParsingJobStatus(str, Enum):
    """Parsing job status enum matching SQLAlchemy model."""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ParsingJobBase(BaseModel):
    """Base schema with common parsing job fields."""
    
    file_path: str
    status: ParsingJobStatus = ParsingJobStatus.PENDING
    total_files: int = 1
    processed_files: int = 0
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ParsingJobCreate(ParsingJobBase):
    """Schema for creating a new parsing job."""
    pass


class ParsingJobResponse(ParsingJobBase):
    """Schema for parsing job API responses with progress calculation."""
    
    id: int
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
    
    @computed_field
    @property
    def progress_percentage(self) -> float:
        """
        Calculate job progress percentage: (processed / total) * 100.
        
        Returns:
            Float percentage (0.0 to 100.0)
        """
        if self.total_files > 0:
            return (self.processed_files / self.total_files) * 100.0
        return 0.0
    
    @computed_field
    @property
    def is_complete(self) -> bool:
        """Check if job is in a terminal state (completed or failed)."""
        return self.status in (ParsingJobStatus.COMPLETED, ParsingJobStatus.FAILED)
    
    @computed_field
    @property
    def duration_seconds(self) -> Optional[float]:
        """
        Calculate job duration in seconds.
        
        Returns:
            Float seconds or None if job not started/completed
        """
        if self.started_at and self.completed_at:
            delta = self.completed_at - self.started_at
            return delta.total_seconds()
        return None
