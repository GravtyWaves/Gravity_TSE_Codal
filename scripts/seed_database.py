"""
Database seeding script with sample financial data.

Seeds the database with sample companies and financial reports for testing and demonstration.
Uses real company data structure from TSE (Tehran Stock Exchange).
"""

import asyncio
from datetime import date, datetime
from sqlalchemy.orm import Session

from app.core.database import get_session_local
from app.models.company import Company
from app.models.financial_report import FinancialReport
from app.models.balance_sheet import BalanceSheet
from app.models.income_statement import IncomeStatement
from app.models.financial_ratios import FinancialRatios
from app.models.parsing_job import ParsingJob, JobStatus


async def seed_companies(db: Session) -> list[Company]:
    """Seed sample companies."""
    companies_data = [
        {
            "symbol": "کاوه",
            "name_fa": "کارخانجات کابل سازی ایران",
            "name_en": "Iran Cable Manufacturing Company",
            "industry": "تولید فلزات اساسی",
            "fiscal_year_end": 12
        },
        {
            "symbol": "فولاد",
            "name_fa": "شرکت فولاد مبارکه اصفهان",
            "name_en": "Mobarakeh Steel Company",
            "industry": "تولید فلزات اساسی",
            "fiscal_year_end": 12
        },
        {
            "symbol": "خودرو",
            "name_fa": "ایران خودرو",
            "name_en": "Iran Khodro Company",
            "industry": "خودروسازی",
            "fiscal_year_end": 12
        },
        {
            "symbol": "پارس",
            "name_fa": "شرکت پالایش نفت اصفهان",
            "name_en": "Isfahan Oil Refining Company",
            "industry": "پالایش نفت",
            "fiscal_year_end": 12
        },
        {
            "symbol": "پتروشیمی",
            "name_fa": "شرکت پتروشیمی تندگویان",
            "name_en": "Tondgooyan Petrochemical Company",
            "industry": "پتروشیمی",
            "fiscal_year_end": 12
        }
    ]
    
    companies = []
    for company_data in companies_data:
        # Check if company already exists
        existing = db.query(Company).filter(Company.symbol == company_data["symbol"]).first()
        if existing:
            print(f"Company {company_data['symbol']} already exists, skipping...")
            companies.append(existing)
            continue
        
        company = Company(**company_data)
        db.add(company)
        companies.append(company)
        print(f"Created company: {company_data['symbol']} - {company_data['name_fa']}")
    
    db.commit()
    return companies


async def seed_financial_reports(db: Session, companies: list[Company]) -> list[FinancialReport]:
    """Seed sample financial reports."""
    reports = []
    
    for company in companies:
        # Create 2 reports per company (different periods)
        for period in [9, 12]:  # 9-month and 12-month reports
            report_data = {
                "company_id": company.id,
                "period_end_date": date(2024, 9, 29) if period == 9 else date(2024, 12, 29),
                "report_date": date(2024, 10, 15) if period == 9 else date(2025, 1, 15),
                "fiscal_year": 1403,
                "fiscal_period": period
            }
            
            report = FinancialReport(**report_data)
            db.add(report)
            reports.append(report)
            print(f"Created financial report for {company.symbol} - Period {period}")
    
    db.commit()
    return reports


async def seed_balance_sheets(db: Session, reports: list[FinancialReport]):
    """Seed sample balance sheets."""
    for i, report in enumerate(reports):
        # Generate realistic financial data (scaled by index for variety)
        scale = (i + 1) * 100000000  # 100 million base scale
        
        balance_sheet_data = {
            "report_id": report.id,
            "current_assets": 500 * scale,
            "non_current_assets": 800 * scale,
            "total_assets": 1300 * scale,
            "current_liabilities": 300 * scale,
            "non_current_liabilities": 400 * scale,
            "total_liabilities": 700 * scale,
            "total_equity": 600 * scale,
            "cash_and_equivalents": 100 * scale,
            "accounts_receivable": 150 * scale,
            "inventory": 200 * scale,
            "property_plant_equipment": 600 * scale,
            "accounts_payable": 120 * scale,
            "short_term_debt": 80 * scale,
            "long_term_debt": 350 * scale,
            "retained_earnings": 250 * scale,
            "share_capital": 300 * scale
        }
        
        balance_sheet = BalanceSheet(**balance_sheet_data)
        db.add(balance_sheet)
    
    db.commit()
    print(f"Created {len(reports)} balance sheets")


async def seed_income_statements(db: Session, reports: list[FinancialReport]):
    """Seed sample income statements."""
    for i, report in enumerate(reports):
        scale = (i + 1) * 100000000
        
        income_statement_data = {
            "report_id": report.id,
            "revenue": 1200 * scale,
            "cost_of_goods_sold": 800 * scale,
            "gross_profit": 400 * scale,
            "operating_expenses": 150 * scale,
            "operating_profit": 250 * scale,
            "financial_income": 20 * scale,
            "financial_expenses": 30 * scale,
            "other_income": 10 * scale,
            "other_expenses": 5 * scale,
            "profit_before_tax": 245 * scale,
            "tax_expense": 49 * scale,
            "net_profit": 196 * scale,
            "earnings_per_share": int(1960 * (i + 1))
        }
        
        income_statement = IncomeStatement(**income_statement_data)
        db.add(income_statement)
    
    db.commit()
    print(f"Created {len(reports)} income statements")


async def seed_financial_ratios(db: Session, reports: list[FinancialReport]):
    """Seed sample financial ratios."""
    ratings = ["عالی", "خوب", "متوسط", "ضعیف"]
    
    for i, report in enumerate(reports):
        # Vary ratios slightly for each report
        variation = 1 + (i * 0.05)
        health_score = min(95, 70 + (i * 2))
        rating = ratings[min(i % 4, 3)]
        
        ratios_data = {
            "report_id": report.id,
            "current_ratio": round(1.67 * variation, 2),
            "quick_ratio": round(1.0 * variation, 2),
            "cash_ratio": round(0.33 * variation, 2),
            "working_capital_ratio": round(0.15 * variation, 2),
            "gross_profit_margin": round(0.33 * variation, 2),
            "operating_profit_margin": round(0.21 * variation, 2),
            "net_profit_margin": round(0.16 * variation, 2),
            "return_on_assets": round(0.15 * variation, 2),
            "return_on_equity": round(0.33 * variation, 2),
            "debt_to_equity": round(1.17 / variation, 2),
            "debt_ratio": round(0.54 / variation, 2),
            "equity_ratio": round(0.46 * variation, 2),
            "interest_coverage": round(8.33 * variation, 2),
            "asset_turnover": round(0.92 * variation, 2),
            "inventory_turnover": round(4.0 * variation, 2),
            "receivables_turnover": round(8.0 * variation, 2),
            "days_sales_outstanding": round(45.6 / variation, 1),
            "price_to_earnings": round(12.5 * variation, 2),
            "price_to_book": round(2.5 * variation, 2),
            "dividend_yield": round(0.05 * variation, 3),
            "earnings_per_share": int(1960 * (i + 1)),
            "book_value_per_share": int(6000 * (i + 1)),
            "health_score": health_score,
            "rating": rating,
            "interpretation_fa": f"وضعیت مالی شرکت {rating} است. نسبت‌های نقدینگی مناسب و سودآوری قابل قبول.",
            "interpretation_en": f"Company's financial status is {rating}. Adequate liquidity ratios and acceptable profitability."
        }
        
        ratios = FinancialRatios(**ratios_data)
        db.add(ratios)
    
    db.commit()
    print(f"Created {len(reports)} financial ratios records")


async def seed_parsing_jobs(db: Session, companies: list[Company]):
    """Seed sample parsing jobs."""
    statuses = [JobStatus.COMPLETED, JobStatus.COMPLETED, JobStatus.PROCESSING, JobStatus.FAILED]
    
    for i, company in enumerate(companies):
        status = statuses[i % len(statuses)]
        
        job_data = {
            "company_id": company.id,
            "filename": f"{company.symbol}_report.mhtml",
            "file_path": f"/uploads/{company.symbol}_report.mhtml",
            "status": status,
            "started_at": datetime.now() if status != JobStatus.PENDING else None,
            "completed_at": datetime.now() if status == JobStatus.COMPLETED else None,
            "error_message": "Invalid file format" if status == JobStatus.FAILED else None,
            "metrics": {"tables_extracted": 5, "records_created": 150} if status == JobStatus.COMPLETED else None
        }
        
        job = ParsingJob(**job_data)
        db.add(job)
    
    db.commit()
    print(f"Created {len(companies)} parsing jobs")


async def main():
    """Main seeding function."""
    print("=" * 80)
    print("DATABASE SEEDING STARTED")
    print("=" * 80)
    
    # Get database session
    db = next(get_session_local())
    
    try:
        # Seed in order (respecting foreign key constraints)
        print("\n1. Seeding companies...")
        companies = await seed_companies(db)
        
        print("\n2. Seeding financial reports...")
        reports = await seed_financial_reports(db, companies)
        
        print("\n3. Seeding balance sheets...")
        await seed_balance_sheets(db, reports)
        
        print("\n4. Seeding income statements...")
        await seed_income_statements(db, reports)
        
        print("\n5. Seeding financial ratios...")
        await seed_financial_ratios(db, reports)
        
        print("\n6. Seeding parsing jobs...")
        await seed_parsing_jobs(db, companies)
        
        print("\n" + "=" * 80)
        print("DATABASE SEEDING COMPLETED SUCCESSFULLY")
        print("=" * 80)
        print(f"\nSummary:")
        print(f"  - Companies: {len(companies)}")
        print(f"  - Financial Reports: {len(reports)}")
        print(f"  - Balance Sheets: {len(reports)}")
        print(f"  - Income Statements: {len(reports)}")
        print(f"  - Financial Ratios: {len(reports)}")
        print(f"  - Parsing Jobs: {len(companies)}")
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(main())
