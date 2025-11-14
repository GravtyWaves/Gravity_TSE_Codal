"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/models/__init__.py
Description  : SQLAlchemy models package for database entities
Language     : Python 3.11+

================================================================================
"""

# Import all models
from app.models.company import Company
from app.models.report_type import ReportType
from app.models.financial_report import FinancialReport
from app.models.balance_sheet import BalanceSheet
from app.models.income_statement import IncomeStatement
from app.models.financial_ratios import FinancialRatios
from app.models.parsing_job import ParsingJob

__all__ = [
    "Company",
    "ReportType",
    "FinancialReport",
    "BalanceSheet",
    "IncomeStatement",
    "FinancialRatios",
    "ParsingJob",
]

__version__ = "1.0.0"
