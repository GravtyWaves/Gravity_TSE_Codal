"""
API Response Schemas

This module defines standard response formats for all API endpoints
following JSON:API standards approved in Vote #005.
"""

from typing import Any, Dict, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field


# Generic type for data payload
T = TypeVar("T")


class PaginationMeta(BaseModel):
    """Pagination metadata for list responses."""
    
    total: int = Field(..., description="Total number of items available")
    limit: int = Field(..., description="Number of items per page", ge=1, le=1000)
    offset: int = Field(..., description="Number of items to skip", ge=0)
    has_next: bool = Field(..., description="Whether there are more items available")
    has_previous: bool = Field(..., description="Whether there are previous items")


class ErrorDetail(BaseModel):
    """Detailed error information."""
    
    field: Optional[str] = Field(None, description="Field name that caused the error (for validation errors)")
    message: str = Field(..., description="Human-readable error message")
    code: Optional[str] = Field(None, description="Machine-readable error code")


class ErrorResponse(BaseModel):
    """Standard error response format."""
    
    success: bool = Field(False, description="Always false for error responses")
    error: Dict[str, Any] = Field(..., description="Error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid input data",
                    "details": [
                        {
                            "field": "symbol",
                            "message": "Symbol must be 1-20 characters",
                            "code": "value_error.str.max_length"
                        }
                    ]
                }
            }
        }


class SuccessResponse(BaseModel, Generic[T]):
    """Standard success response format for single item."""
    
    success: bool = Field(True, description="Always true for success responses")
    data: T = Field(..., description="Response data payload")
    meta: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "id": 1,
                    "symbol": "کاوه",
                    "name_fa": "کاوه پارس"
                },
                "meta": {
                    "timestamp": "2025-11-13T10:30:00Z"
                }
            }
        }


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated response format for list endpoints."""
    
    success: bool = Field(True, description="Always true for success responses")
    data: List[T] = Field(..., description="Array of items for current page")
    meta: PaginationMeta = Field(..., description="Pagination metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": [
                    {"id": 1, "symbol": "کاوه", "name_fa": "کاوه پارس"},
                    {"id": 2, "symbol": "فولاد", "name_fa": "فولاد مبارکه"}
                ],
                "meta": {
                    "total": 425,
                    "limit": 50,
                    "offset": 0,
                    "has_next": True,
                    "has_previous": False
                }
            }
        }


class MessageResponse(BaseModel):
    """Simple message response for operations without data payload."""
    
    success: bool = Field(True, description="Operation success status")
    message: str = Field(..., description="Human-readable message")
    meta: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Company deleted successfully",
                "meta": {
                    "deleted_id": 123,
                    "timestamp": "2025-11-13T10:30:00Z"
                }
            }
        }


# Common pagination query parameters
class PaginationParams(BaseModel):
    """Common pagination query parameters."""
    
    limit: int = Field(50, ge=1, le=1000, description="Number of items to return")
    offset: int = Field(0, ge=0, description="Number of items to skip")
    
    class Config:
        json_schema_extra = {
            "example": {
                "limit": 50,
                "offset": 0
            }
        }


# Helper function to create paginated metadata
def create_pagination_meta(
    total: int,
    limit: int,
    offset: int
) -> PaginationMeta:
    """
    Create pagination metadata object.
    
    Args:
        total: Total number of items available
        limit: Number of items per page
        offset: Number of items to skip
        
    Returns:
        PaginationMeta object with calculated has_next and has_previous
    """
    return PaginationMeta(
        total=total,
        limit=limit,
        offset=offset,
        has_next=offset + limit < total,
        has_previous=offset > 0
    )
