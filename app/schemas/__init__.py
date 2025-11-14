"""
Pydantic schemas for request/response validation.

This package contains all Pydantic v2 schemas for:
- Request validation (Create, Update operations)
- Response serialization (database model → API response)
- Type hints and IDE support
- Automatic OpenAPI documentation
"""

from .company import CompanyCreate, CompanyUpdate, CompanyResponse
from .report_type import ReportTypeResponse
from .financial_report import FinancialReportCreate, FinancialReportResponse
from .balance_sheet import BalanceSheetResponse
from .income_statement import IncomeStatementResponse
from .financial_ratios import FinancialRatiosResponse
from .parsing_job import ParsingJobCreate, ParsingJobResponse, ParsingJobStatus
from .upload import FileUploadResponse, BatchUploadResponse

__all__ = [
    # Company schemas
    "CompanyCreate",
    "CompanyUpdate",
    "CompanyResponse",
    
    # Report type schema
    "ReportTypeResponse",
    
    # Financial report schemas
    "FinancialReportCreate",
    "FinancialReportResponse",
    
    # Financial statement schemas
    "BalanceSheetResponse",
    "IncomeStatementResponse",
    "FinancialRatiosResponse",
    
    # Parsing job schemas
    "ParsingJobCreate",
    "ParsingJobResponse",
    "ParsingJobStatus",
    
    # Upload schemas
    "FileUploadResponse",
    "BatchUploadResponse",
]
