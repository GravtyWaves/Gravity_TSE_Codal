"""
Unit tests for SQLAlchemy ORM models.

Tests model creation, validation, relationships, and constraints.
"""

import pytest
from datetime import date, datetime
from sqlalchemy.exc import IntegrityError

from app.models.company import Company
from app.models.financial_report import FinancialReport
from app.models.balance_sheet import BalanceSheet
from app.models.income_statement import IncomeStatement
from app.models.financial_ratios import FinancialRatios
from app.models.parsing_job import ParsingJob, JobStatus


class TestCompanyModel:
    """Test cases for Company model."""
    
    def test_create_company(self, test_db):
        """Test creating a new company."""
        company = Company(
            symbol="کاوه",
            name_fa="کارخانجات کابل سازی ایران",
            name_en="Iran Cable Manufacturing Company",
            industry="تولید فلزات اساسی",
            fiscal_year_end=12
        )
        test_db.add(company)
        test_db.commit()
        test_db.refresh(company)
        
        assert company.id is not None
        assert company.symbol == "کاوه"
        assert company.name_fa == "کارخانجات کابل سازی ایران"
        assert company.name_en == "Iran Cable Manufacturing Company"
        assert company.created_at is not None
    
    def test_company_unique_symbol(self, test_db, sample_company):
        """Test that company symbol must be unique."""
        duplicate_company = Company(
            symbol="کاوه",  # Same as sample_company
            name_fa="شرکت دیگر",
            name_en="Another Company",
            industry="Other",
            fiscal_year_end=12
        )
        test_db.add(duplicate_company)
        
        with pytest.raises(IntegrityError):
            test_db.commit()
    
    def test_company_relationships(self, test_db, sample_company, sample_financial_report):
        """Test company relationships with financial reports."""
        assert len(sample_company.financial_reports) == 1
        assert sample_company.financial_reports[0].id == sample_financial_report.id


class TestFinancialReportModel:
    """Test cases for FinancialReport model."""
    
    def test_create_financial_report(self, test_db, sample_company):
        """Test creating a new financial report."""
        report = FinancialReport(
            company_id=sample_company.id,
            period_end_date=date(2024, 12, 29),
            report_date=date(2025, 1, 15),
            fiscal_year=1403,
            fiscal_period=12
        )
        test_db.add(report)
        test_db.commit()
        test_db.refresh(report)
        
        assert report.id is not None
        assert report.company_id == sample_company.id
        assert report.fiscal_year == 1403
        assert report.fiscal_period == 12
    
    def test_report_company_relationship(self, test_db, sample_financial_report, sample_company):
        """Test report to company relationship."""
        assert sample_financial_report.company.id == sample_company.id
        assert sample_financial_report.company.symbol == "کاوه"
    
    def test_report_balance_sheet_relationship(self, test_db, sample_financial_report, sample_balance_sheet):
        """Test report to balance sheet relationship."""
        assert sample_financial_report.balance_sheet is not None
        assert sample_financial_report.balance_sheet.id == sample_balance_sheet.id


class TestBalanceSheetModel:
    """Test cases for BalanceSheet model."""
    
    def test_create_balance_sheet(self, test_db, sample_financial_report):
        """Test creating a new balance sheet."""
        balance_sheet = BalanceSheet(
            report_id=sample_financial_report.id,
            current_assets=500000000,
            non_current_assets=800000000,
            total_assets=1300000000,
            current_liabilities=300000000,
            non_current_liabilities=400000000,
            total_liabilities=700000000,
            total_equity=600000000
        )
        test_db.add(balance_sheet)
        test_db.commit()
        test_db.refresh(balance_sheet)
        
        assert balance_sheet.id is not None
        assert balance_sheet.total_assets == 1300000000
        assert balance_sheet.total_liabilities == 700000000
        assert balance_sheet.total_equity == 600000000
    
    def test_balance_sheet_equation(self, test_db, sample_balance_sheet):
        """Test accounting equation: Assets = Liabilities + Equity."""
        assert sample_balance_sheet.total_assets == (
            sample_balance_sheet.total_liabilities + sample_balance_sheet.total_equity
        )
    
    def test_balance_sheet_report_relationship(self, test_db, sample_balance_sheet, sample_financial_report):
        """Test balance sheet to report relationship."""
        assert sample_balance_sheet.financial_report.id == sample_financial_report.id


class TestIncomeStatementModel:
    """Test cases for IncomeStatement model."""
    
    def test_create_income_statement(self, test_db, sample_financial_report):
        """Test creating a new income statement."""
        income_statement = IncomeStatement(
            report_id=sample_financial_report.id,
            revenue=1200000000,
            cost_of_goods_sold=800000000,
            gross_profit=400000000,
            operating_expenses=150000000,
            operating_profit=250000000
        )
        test_db.add(income_statement)
        test_db.commit()
        test_db.refresh(income_statement)
        
        assert income_statement.id is not None
        assert income_statement.revenue == 1200000000
        assert income_statement.gross_profit == 400000000
    
    def test_income_statement_gross_profit(self, test_db, sample_income_statement):
        """Test gross profit calculation: Revenue - COGS."""
        expected_gross_profit = sample_income_statement.revenue - sample_income_statement.cost_of_goods_sold
        assert sample_income_statement.gross_profit == expected_gross_profit
    
    def test_income_statement_report_relationship(self, test_db, sample_income_statement, sample_financial_report):
        """Test income statement to report relationship."""
        assert sample_income_statement.financial_report.id == sample_financial_report.id


class TestFinancialRatiosModel:
    """Test cases for FinancialRatios model."""
    
    def test_create_financial_ratios(self, test_db, sample_financial_report):
        """Test creating financial ratios."""
        ratios = FinancialRatios(
            report_id=sample_financial_report.id,
            current_ratio=1.67,
            quick_ratio=1.0,
            gross_profit_margin=0.33,
            net_profit_margin=0.16,
            return_on_equity=0.33,
            debt_to_equity=1.17,
            health_score=75,
            rating="خوب"
        )
        test_db.add(ratios)
        test_db.commit()
        test_db.refresh(ratios)
        
        assert ratios.id is not None
        assert ratios.current_ratio == 1.67
        assert ratios.health_score == 75
    
    def test_ratios_health_score_range(self, test_db, sample_financial_ratios):
        """Test that health score is between 0 and 100."""
        assert 0 <= sample_financial_ratios.health_score <= 100
    
    def test_ratios_bilingual_interpretation(self, test_db, sample_financial_ratios):
        """Test that ratios have both Persian and English interpretations."""
        assert sample_financial_ratios.interpretation_fa is not None
        assert sample_financial_ratios.interpretation_en is not None
        assert len(sample_financial_ratios.interpretation_fa) > 0
        assert len(sample_financial_ratios.interpretation_en) > 0


class TestParsingJobModel:
    """Test cases for ParsingJob model."""
    
    def test_create_parsing_job(self, test_db, sample_company):
        """Test creating a new parsing job."""
        job = ParsingJob(
            company_id=sample_company.id,
            filename="test.mhtml",
            file_path="/uploads/test.mhtml",
            status=JobStatus.PENDING
        )
        test_db.add(job)
        test_db.commit()
        test_db.refresh(job)
        
        assert job.id is not None
        assert job.status == JobStatus.PENDING
        assert job.created_at is not None
    
    def test_parsing_job_status_transitions(self, test_db, sample_company):
        """Test parsing job status transitions."""
        job = ParsingJob(
            company_id=sample_company.id,
            filename="test.mhtml",
            file_path="/uploads/test.mhtml",
            status=JobStatus.PENDING
        )
        test_db.add(job)
        test_db.commit()
        
        # Transition to PROCESSING
        job.status = JobStatus.PROCESSING
        job.started_at = datetime.now()
        test_db.commit()
        assert job.status == JobStatus.PROCESSING
        
        # Transition to COMPLETED
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now()
        job.metrics = {"records": 100}
        test_db.commit()
        assert job.status == JobStatus.COMPLETED
    
    def test_parsing_job_error_handling(self, test_db, sample_company):
        """Test parsing job error state."""
        job = ParsingJob(
            company_id=sample_company.id,
            filename="test.mhtml",
            file_path="/uploads/test.mhtml",
            status=JobStatus.FAILED,
            error_message="File format invalid"
        )
        test_db.add(job)
        test_db.commit()
        test_db.refresh(job)
        
        assert job.status == JobStatus.FAILED
        assert job.error_message == "File format invalid"
    
    def test_parsing_job_company_relationship(self, test_db, sample_parsing_job, sample_company):
        """Test parsing job to company relationship."""
        assert sample_parsing_job.company.id == sample_company.id
        assert sample_parsing_job.company.symbol == "کاوه"


class TestModelTimestamps:
    """Test automatic timestamp management across all models."""
    
    def test_company_timestamps(self, test_db, sample_company):
        """Test that company has created_at and updated_at timestamps."""
        assert sample_company.created_at is not None
        assert sample_company.updated_at is not None
    
    def test_financial_report_timestamps(self, test_db, sample_financial_report):
        """Test that financial report has timestamps."""
        assert sample_financial_report.created_at is not None
        assert sample_financial_report.updated_at is not None
    
    def test_updated_at_changes(self, test_db, sample_company):
        """Test that updated_at changes when model is updated."""
        original_updated_at = sample_company.updated_at
        
        # Update company
        sample_company.name_en = "Updated Name"
        test_db.commit()
        test_db.refresh(sample_company)
        
        assert sample_company.updated_at > original_updated_at
