"""
Pytest configuration and shared fixtures for testing.

This module provides common fixtures for unit and integration tests including:
- Test database setup/teardown
- FastAPI test client
- Sample data factories
- Mock objects
"""

import os
import pytest
from typing import AsyncGenerator, Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from datetime import date, datetime

from app.main import app
from app.core.database import Base, get_db
from app.models.company import Company
from app.models.financial_report import FinancialReport
from app.models.balance_sheet import BalanceSheet
from app.models.income_statement import IncomeStatement
from app.models.financial_ratios import FinancialRatios
from app.models.parsing_job import ParsingJob, JobStatus


# Test Database URL (SQLite in-memory for fast tests)
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def test_db() -> Generator[Session, None, None]:
    """
    Create a fresh test database for each test function.
    Uses SQLite in-memory database for speed and isolation.
    """
    # Create test engine with SQLite
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(test_db: Session) -> Generator[TestClient, None, None]:
    """
    Create a FastAPI test client with test database dependency override.
    """
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_company(test_db: Session) -> Company:
    """Create a sample company for testing."""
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
    return company


@pytest.fixture
def sample_financial_report(test_db: Session, sample_company: Company) -> FinancialReport:
    """Create a sample financial report for testing."""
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
    return report


@pytest.fixture
def sample_balance_sheet(test_db: Session, sample_financial_report: FinancialReport) -> BalanceSheet:
    """Create a sample balance sheet for testing."""
    balance_sheet = BalanceSheet(
        report_id=sample_financial_report.id,
        current_assets=500000000,
        non_current_assets=800000000,
        total_assets=1300000000,
        current_liabilities=300000000,
        non_current_liabilities=400000000,
        total_liabilities=700000000,
        total_equity=600000000,
        cash_and_equivalents=100000000,
        accounts_receivable=150000000,
        inventory=200000000,
        property_plant_equipment=600000000,
        accounts_payable=120000000,
        short_term_debt=80000000,
        long_term_debt=350000000,
        retained_earnings=250000000,
        share_capital=300000000
    )
    test_db.add(balance_sheet)
    test_db.commit()
    test_db.refresh(balance_sheet)
    return balance_sheet


@pytest.fixture
def sample_income_statement(test_db: Session, sample_financial_report: FinancialReport) -> IncomeStatement:
    """Create a sample income statement for testing."""
    income_statement = IncomeStatement(
        report_id=sample_financial_report.id,
        revenue=1200000000,
        cost_of_goods_sold=800000000,
        gross_profit=400000000,
        operating_expenses=150000000,
        operating_profit=250000000,
        financial_income=20000000,
        financial_expenses=30000000,
        other_income=10000000,
        other_expenses=5000000,
        profit_before_tax=245000000,
        tax_expense=49000000,
        net_profit=196000000,
        earnings_per_share=1960
    )
    test_db.add(income_statement)
    test_db.commit()
    test_db.refresh(income_statement)
    return income_statement


@pytest.fixture
def sample_financial_ratios(test_db: Session, sample_financial_report: FinancialReport) -> FinancialRatios:
    """Create sample financial ratios for testing."""
    ratios = FinancialRatios(
        report_id=sample_financial_report.id,
        current_ratio=1.67,
        quick_ratio=1.0,
        cash_ratio=0.33,
        working_capital_ratio=0.15,
        gross_profit_margin=0.33,
        operating_profit_margin=0.21,
        net_profit_margin=0.16,
        return_on_assets=0.15,
        return_on_equity=0.33,
        debt_to_equity=1.17,
        debt_ratio=0.54,
        equity_ratio=0.46,
        interest_coverage=8.33,
        asset_turnover=0.92,
        inventory_turnover=4.0,
        receivables_turnover=8.0,
        days_sales_outstanding=45.6,
        price_to_earnings=12.5,
        price_to_book=2.5,
        dividend_yield=0.05,
        earnings_per_share=1960,
        book_value_per_share=6000,
        health_score=75,
        rating="خوب",
        interpretation_fa="وضعیت مالی شرکت خوب است. نسبت‌های نقدینگی قوی و سودآوری مناسب.",
        interpretation_en="Company's financial status is good. Strong liquidity ratios and adequate profitability."
    )
    test_db.add(ratios)
    test_db.commit()
    test_db.refresh(ratios)
    return ratios


@pytest.fixture
def sample_parsing_job(test_db: Session, sample_company: Company) -> ParsingJob:
    """Create a sample parsing job for testing."""
    job = ParsingJob(
        company_id=sample_company.id,
        filename="test_report.mhtml",
        file_path="/uploads/test_report.mhtml",
        status=JobStatus.COMPLETED,
        started_at=datetime.now(),
        completed_at=datetime.now(),
        metrics={"tables_extracted": 5, "records_created": 150}
    )
    test_db.add(job)
    test_db.commit()
    test_db.refresh(job)
    return job


# Sample data factories
class CompanyFactory:
    """Factory for creating test companies."""
    
    @staticmethod
    def create(db: Session, **kwargs) -> Company:
        """Create a company with custom attributes."""
        defaults = {
            "symbol": "TEST",
            "name_fa": "شرکت تست",
            "name_en": "Test Company",
            "industry": "Test Industry",
            "fiscal_year_end": 12
        }
        defaults.update(kwargs)
        
        company = Company(**defaults)
        db.add(company)
        db.commit()
        db.refresh(company)
        return company


class FinancialReportFactory:
    """Factory for creating test financial reports."""
    
    @staticmethod
    def create(db: Session, company_id: int, **kwargs) -> FinancialReport:
        """Create a financial report with custom attributes."""
        defaults = {
            "company_id": company_id,
            "period_end_date": date(2024, 12, 29),
            "report_date": date(2025, 1, 15),
            "fiscal_year": 1403,
            "fiscal_period": 12
        }
        defaults.update(kwargs)
        
        report = FinancialReport(**defaults)
        db.add(report)
        db.commit()
        db.refresh(report)
        return report


@pytest.fixture
def company_factory():
    """Return CompanyFactory class for creating test companies."""
    return CompanyFactory


@pytest.fixture
def report_factory():
    """Return FinancialReportFactory class for creating test reports."""
    return FinancialReportFactory
