"""
API Error Codes and Custom Exceptions

Standardized error codes and exception classes for the TSE Codal API.
Approved in Vote #005: API Architecture & Design Standards.
"""

from enum import Enum
from typing import Any, Dict, List, Optional


class ErrorCode(str, Enum):
    """Standard error codes for API responses."""
    
    # Validation Errors (400)
    VALIDATION_ERROR = "VALIDATION_ERROR"
    INVALID_INPUT = "INVALID_INPUT"
    MISSING_REQUIRED_FIELD = "MISSING_REQUIRED_FIELD"
    
    # Resource Errors (404)
    NOT_FOUND = "NOT_FOUND"
    COMPANY_NOT_FOUND = "COMPANY_NOT_FOUND"
    REPORT_NOT_FOUND = "REPORT_NOT_FOUND"
    
    # Database Errors (500)
    DATABASE_ERROR = "DATABASE_ERROR"
    DATABASE_CONNECTION_ERROR = "DATABASE_CONNECTION_ERROR"
    DUPLICATE_ENTRY = "DUPLICATE_ENTRY"
    
    # Parser Errors (422)
    PARSER_ERROR = "PARSER_ERROR"
    INVALID_MHTML_FORMAT = "INVALID_MHTML_FORMAT"
    MISSING_METADATA = "MISSING_METADATA"
    PARSE_TABLE_ERROR = "PARSE_TABLE_ERROR"
    
    # File Upload Errors (400, 413)
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    INVALID_FILE_TYPE = "INVALID_FILE_TYPE"
    FILE_UPLOAD_ERROR = "FILE_UPLOAD_ERROR"
    
    # Rate Limiting (429)
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    
    # Internal Errors (500)
    INTERNAL_ERROR = "INTERNAL_ERROR"
    UNEXPECTED_ERROR = "UNEXPECTED_ERROR"


class TSECodalException(Exception):
    """Base exception for TSE Codal API."""
    
    def __init__(
        self,
        message: str,
        code: ErrorCode,
        status_code: int = 500,
        details: Optional[List[Dict[str, Any]]] = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or []
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for API response."""
        return {
            "code": self.code.value,
            "message": self.message,
            "details": self.details
        }


class ValidationException(TSECodalException):
    """Raised when input validation fails."""
    
    def __init__(
        self,
        message: str = "Validation error",
        details: Optional[List[Dict[str, Any]]] = None
    ):
        super().__init__(
            message=message,
            code=ErrorCode.VALIDATION_ERROR,
            status_code=400,
            details=details
        )


class NotFoundException(TSECodalException):
    """Raised when requested resource is not found."""
    
    def __init__(
        self,
        message: str = "Resource not found",
        code: ErrorCode = ErrorCode.NOT_FOUND
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=404
        )


class DatabaseException(TSECodalException):
    """Raised when database operation fails."""
    
    def __init__(
        self,
        message: str = "Database operation failed",
        code: ErrorCode = ErrorCode.DATABASE_ERROR
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=500
        )


class ParserException(TSECodalException):
    """Raised when MHTML parsing fails."""
    
    def __init__(
        self,
        message: str = "MHTML parsing failed",
        code: ErrorCode = ErrorCode.PARSER_ERROR,
        details: Optional[List[Dict[str, Any]]] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=422,
            details=details
        )


class FileUploadException(TSECodalException):
    """Raised when file upload fails."""
    
    def __init__(
        self,
        message: str = "File upload failed",
        code: ErrorCode = ErrorCode.FILE_UPLOAD_ERROR,
        status_code: int = 400
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status_code
        )


class RateLimitException(TSECodalException):
    """Raised when rate limit is exceeded."""
    
    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = None
    ):
        details = []
        if retry_after:
            details.append({"retry_after": retry_after})
        
        super().__init__(
            message=message,
            code=ErrorCode.RATE_LIMIT_EXCEEDED,
            status_code=429,
            details=details
        )
