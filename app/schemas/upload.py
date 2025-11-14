"""
File upload response schemas for API endpoints.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class FileUploadResponse(BaseModel):
    """Schema for single file upload response."""
    
    success: bool
    message: str
    file_name: str
    symbol: Optional[str] = None
    report_type: Optional[str] = None
    report_type_fa: Optional[str] = None
    parsing_job_id: Optional[int] = None
    financial_report_id: Optional[int] = None
    error: Optional[str] = None


class FileUploadError(BaseModel):
    """Schema for file upload error details."""
    
    file_name: str
    error: str


class BatchUploadResponse(BaseModel):
    """Schema for batch file upload response."""
    
    total_files: int
    successful: int
    failed: int
    parsing_job_id: Optional[int] = None
    results: List[FileUploadResponse]
    errors: List[FileUploadError]
    summary: Dict[str, Any]
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage."""
        if self.total_files > 0:
            return (self.successful / self.total_files) * 100.0
        return 0.0
