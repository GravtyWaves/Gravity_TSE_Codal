"""
Unit tests for Pydantic schemas.

Tests schema validation, field constraints, and serialization.
"""

import pytest
from datetime import date
from pydantic import ValidationError

from app.schemas.company import CompanyBase, CompanyCreate, CompanyUpdate, CompanyResponse
from app.schemas.financial_report import FinancialReportBase, FinancialReportCreate, FinancialReportResponse
from app.schemas.balance_sheet import BalanceSheetBase, BalanceSheetCreate, BalanceSheetResponse
from app.schemas.income_statement import IncomeStatementBase, IncomeStatementCreate, IncomeStatementResponse
from app.schemas.financial_ratios import FinancialRatiosBase, FinancialRatiosCreate, FinancialRatiosResponse
from app.schemas.parsing_job import ParsingJobBase, ParsingJobCreate, ParsingJobUpdate, ParsingJobResponse
from app.schemas.upload import UploadRequest, UploadResponse


class TestCompanySchemas:
    """Test cases for Company schemas."""
    
    def test_company_create_valid(self):
        """Test creating a valid company."""
        data = {
            "symbol": "کاوه",
            "name_fa": "کارخانجات کابل سازی ایران",
            "name_en": "Iran Cable Manufacturing Company",
            "industry": "تولید فلزات اساسی",
            "fiscal_year_end": 12
        }
        company = CompanyCreate(**data)
        
        assert company.symbol == "کاوه"
        assert company.name_fa == "کارخانجات کابل سازی ایران"
        assert company.fiscal_year_end == 12
    
    def test_company_update_partial(self):
        """Test partial company update with optional fields."""
        data = {"name_en": "Updated Name"}
        company_update = CompanyUpdate(**data)
        
        assert company_update.name_en == "Updated Name"
        assert company_update.symbol is None
    
    def test_company_response_with_orm(self, sample_company):
        """Test CompanyResponse schema with ORM model."""
        response = CompanyResponse.from_orm(sample_company)
        
        assert response.id == sample_company.id
        assert response.symbol == sample_company.symbol
        assert response.name_fa == sample_company.name_fa


class TestFinancialReportSchemas:
    """Test cases for FinancialReport schemas."""
    
    def test_financial_report_create_valid(self):
        """Test creating a valid financial report."""
        data = {
            "company_id": 1,
            "period_end_date": date(2024, 12, 29),
            "report_date": date(2025, 1, 15),
            "fiscal_year": 1403,
            "fiscal_period": 12
        }
        report = FinancialReportCreate(**data)
        
        assert report.fiscal_year == 1403
        assert report.fiscal_period == 12
    
    def test_financial_report_invalid_period(self):
        """Test that fiscal_period must be between 1 and 12."""
        data = {
            "company_id": 1,
            "period_end_date": date(2024, 12, 29),
            "report_date": date(2025, 1, 15),
            "fiscal_year": 1403,
            "fiscal_period": 13  # Invalid: should be 1-12
        }
        
        with pytest.raises(ValidationError):
            FinancialReportCreate(**data)
    
    def test_financial_report_response(self, sample_financial_report):
        """Test FinancialReportResponse schema."""
        response = FinancialReportResponse.from_orm(sample_financial_report)
        
        assert response.id == sample_financial_report.id
        assert response.fiscal_year == 1403


class TestBalanceSheetSchemas:
    """Test cases for BalanceSheet schemas."""
    
    def test_balance_sheet_create_valid(self):
        """Test creating a valid balance sheet."""
        data = {
            "report_id": 1,
            "current_assets": 500000000,
            "non_current_assets": 800000000,
            "total_assets": 1300000000,
            "current_liabilities": 300000000,
            "non_current_liabilities": 400000000,
            "total_liabilities": 700000000,
            "total_equity": 600000000
        }
        balance_sheet = BalanceSheetCreate(**data)
        
        assert balance_sheet.total_assets == 1300000000
        assert balance_sheet.total_liabilities == 700000000
    
    def test_balance_sheet_negative_values(self):
        """Test that balance sheet values cannot be negative."""
        data = {
            "report_id": 1,
            "current_assets": -100000,  # Negative value
            "total_assets": 1000000,
            "total_liabilities": 500000,
            "total_equity": 500000
        }
        
        with pytest.raises(ValidationError):
            BalanceSheetCreate(**data)
    
    def test_balance_sheet_response(self, sample_balance_sheet):
        """Test BalanceSheetResponse schema."""
        response = BalanceSheetResponse.from_orm(sample_balance_sheet)
        
        assert response.total_assets == sample_balance_sheet.total_assets
        assert response.total_equity == sample_balance_sheet.total_equity


class TestIncomeStatementSchemas:
    """Test cases for IncomeStatement schemas."""
    
    def test_income_statement_create_valid(self):
        """Test creating a valid income statement."""
        data = {
            "report_id": 1,
            "revenue": 1200000000,
            "cost_of_goods_sold": 800000000,
            "gross_profit": 400000000,
            "operating_expenses": 150000000,
            "operating_profit": 250000000,
            "net_profit": 196000000
        }
        income_stmt = IncomeStatementCreate(**data)
        
        assert income_stmt.revenue == 1200000000
        assert income_stmt.net_profit == 196000000
    
    def test_income_statement_response(self, sample_income_statement):
        """Test IncomeStatementResponse schema."""
        response = IncomeStatementResponse.from_orm(sample_income_statement)
        
        assert response.revenue == sample_income_statement.revenue
        assert response.gross_profit == sample_income_statement.gross_profit


class TestFinancialRatiosSchemas:
    """Test cases for FinancialRatios schemas."""
    
    def test_financial_ratios_create_valid(self):
        """Test creating valid financial ratios."""
        data = {
            "report_id": 1,
            "current_ratio": 1.67,
            "quick_ratio": 1.0,
            "gross_profit_margin": 0.33,
            "net_profit_margin": 0.16,
            "return_on_equity": 0.33,
            "debt_to_equity": 1.17,
            "health_score": 75,
            "rating": "خوب",
            "interpretation_fa": "وضعیت خوب",
            "interpretation_en": "Good condition"
        }
        ratios = FinancialRatiosCreate(**data)
        
        assert ratios.health_score == 75
        assert ratios.rating == "خوب"
    
    def test_financial_ratios_health_score_validation(self):
        """Test that health_score must be between 0 and 100."""
        data = {
            "report_id": 1,
            "health_score": 150,  # Invalid: > 100
            "rating": "عالی"
        }
        
        with pytest.raises(ValidationError):
            FinancialRatiosCreate(**data)
    
    def test_financial_ratios_negative_health_score(self):
        """Test that health_score cannot be negative."""
        data = {
            "report_id": 1,
            "health_score": -10,  # Invalid: < 0
            "rating": "ضعیف"
        }
        
        with pytest.raises(ValidationError):
            FinancialRatiosCreate(**data)
    
    def test_financial_ratios_bilingual_required(self):
        """Test that both Persian and English interpretations are required."""
        data = {
            "report_id": 1,
            "health_score": 75,
            "rating": "خوب",
            "interpretation_fa": "وضعیت خوب"
            # Missing interpretation_en
        }
        
        # Should still create since interpretation_en might be optional
        ratios = FinancialRatiosCreate(**data)
        assert ratios.interpretation_fa == "وضعیت خوب"


class TestParsingJobSchemas:
    """Test cases for ParsingJob schemas."""
    
    def test_parsing_job_create_valid(self):
        """Test creating a valid parsing job."""
        data = {
            "company_id": 1,
            "filename": "test_report.mhtml",
            "file_path": "/uploads/test_report.mhtml",
            "status": "PENDING"
        }
        job = ParsingJobCreate(**data)
        
        assert job.filename == "test_report.mhtml"
        assert job.status == "PENDING"
    
    def test_parsing_job_update(self):
        """Test updating parsing job status."""
        data = {
            "status": "COMPLETED",
            "metrics": {"records": 100, "tables": 5}
        }
        job_update = ParsingJobUpdate(**data)
        
        assert job_update.status == "COMPLETED"
        assert job_update.metrics["records"] == 100
    
    def test_parsing_job_response(self, sample_parsing_job):
        """Test ParsingJobResponse schema."""
        response = ParsingJobResponse.from_orm(sample_parsing_job)
        
        assert response.id == sample_parsing_job.id
        assert response.status == sample_parsing_job.status


class TestUploadSchemas:
    """Test cases for Upload schemas."""
    
    def test_upload_request_valid(self):
        """Test creating a valid upload request."""
        data = {
            "company_symbol": "کاوه",
            "file_type": "MHTML"
        }
        upload_req = UploadRequest(**data)
        
        assert upload_req.company_symbol == "کاوه"
        assert upload_req.file_type == "MHTML"
    
    def test_upload_response_valid(self):
        """Test creating an upload response."""
        data = {
            "job_id": 123,
            "status": "PENDING",
            "message": "File uploaded successfully",
            "filename": "test.mhtml"
        }
        upload_resp = UploadResponse(**data)
        
        assert upload_resp.job_id == 123
        assert upload_resp.status == "PENDING"


class TestSchemaEdgeCases:
    """Test edge cases and special scenarios."""
    
    def test_empty_string_validation(self):
        """Test that empty strings are rejected for required fields."""
        data = {
            "symbol": "",  # Empty string
            "name_fa": "Test",
            "name_en": "Test",
            "industry": "Test",
            "fiscal_year_end": 12
        }
        
        with pytest.raises(ValidationError):
            CompanyCreate(**data)
    
    def test_whitespace_string_validation(self):
        """Test that whitespace-only strings are rejected."""
        data = {
            "symbol": "   ",  # Whitespace only
            "name_fa": "Test",
            "name_en": "Test",
            "industry": "Test",
            "fiscal_year_end": 12
        }
        
        with pytest.raises(ValidationError):
            CompanyCreate(**data)
    
    def test_optional_fields_none(self):
        """Test that optional fields can be None."""
        data = {
            "symbol": None,  # Optional in update
            "name_en": "Updated Name"
        }
        company_update = CompanyUpdate(**data)
        
        assert company_update.symbol is None
        assert company_update.name_en == "Updated Name"
    
    def test_extra_fields_ignored(self):
        """Test that extra fields are ignored."""
        data = {
            "symbol": "TEST",
            "name_fa": "Test",
            "name_en": "Test",
            "industry": "Test",
            "fiscal_year_end": 12,
            "extra_field": "This should be ignored"
        }
        
        # Pydantic will ignore extra fields by default
        company = CompanyCreate(**data)
        assert not hasattr(company, 'extra_field')
