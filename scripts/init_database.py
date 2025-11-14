"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : scripts/init_database.py
Description  : Single-command database initialization script
               Creates TSE schema and all tables in any PostgreSQL database
Language     : Python 3.11+
Framework    : SQLAlchemy, Alembic

================================================================================
AUTHORSHIP & CONTRIBUTION
================================================================================
Primary Author    : Dr. Sarah Chen (Chief Architect)
Contributors      : Dr. Aisha Patel (Database Architect)
Team Vote         : Vote #003 - APPROVED 9/9 (Database-agnostic design)

================================================================================
TIMELINE & EFFORT
================================================================================
Created Date      : 2025-11-13
Development Time  : 1.5 hours
Total Cost        : 1.5 × $150 = $225.00 USD

================================================================================
USAGE
================================================================================

Prerequisites:
1. PostgreSQL database already exists (created by your project)
2. DATABASE_URL configured in .env file

Run:
    python scripts/init_database.py

This will:
- Create 'tse' schema
- Create all 7 tables (companies, report_types, financial_reports, etc.)
- Create all indexes and foreign keys
- Seed initial data (report types)

================================================================================
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from app.config import Settings
from app.core.database import Base
from app.models import (
    Company,
    ReportType,
    FinancialReport,
    BalanceSheet,
    IncomeStatement,
    FinancialRatios,
    ParsingJob,
)


async def create_schema(engine: AsyncEngine, schema_name: str) -> None:
    """Create database schema if it doesn't exist."""
    async with engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema_name}"))
        print(f"✅ Schema '{schema_name}' created successfully")


async def create_tables(engine: AsyncEngine) -> None:
    """Create all tables defined in SQLAlchemy models."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        print("✅ All tables created successfully")


async def seed_report_types(engine: AsyncEngine, schema_name: str) -> None:
    """Seed initial report types data."""
    from sqlalchemy.ext.asyncio import AsyncSession
    from sqlalchemy import select
    from sqlalchemy.orm import sessionmaker
    
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    # Report types data from TEAM_PROMPT.md
    report_types_data = [
        {
            "code": "BALANCE_SHEET",
            "name_fa": "ترازنامه",
            "name_en": "Balance Sheet",
            "description_fa": "دارایی‌ها، بدهی‌ها و حقوق صاحبان سهام",
            "description_en": "Assets, liabilities, and equity",
        },
        {
            "code": "INCOME_STATEMENT",
            "name_fa": "سود و زیان",
            "name_en": "Income Statement",
            "description_fa": "درآمدها، هزینه‌ها و سود/زیان",
            "description_en": "Revenue, expenses, and profit/loss",
        },
        {
            "code": "COGS",
            "name_fa": "بهای تمام شده",
            "name_en": "Cost of Goods Sold",
            "description_fa": "تفکیک هزینه‌های تولید",
            "description_en": "Production costs breakdown",
        },
        {
            "code": "OPERATING_REVENUE",
            "name_fa": "درآمدهای عملیاتی",
            "name_en": "Operating Revenue",
            "description_fa": "منابع درآمد عملیاتی",
            "description_en": "Operational revenue sources",
        },
        {
            "code": "OVERHEAD",
            "name_fa": "سربار",
            "name_en": "Overhead Costs",
            "description_fa": "هزینه‌های غیرمستقیم",
            "description_en": "Indirect costs",
        },
        {
            "code": "MONTHLY_PERFORMANCE",
            "name_fa": "عملکرد ماهانه",
            "name_en": "Monthly Performance",
            "description_fa": "داده‌های سری زمانی ماهانه",
            "description_en": "Monthly time-series data",
        },
        {
            "code": "INVENTORY_TURNOVER",
            "name_fa": "گردش موجودی",
            "name_en": "Inventory Turnover",
            "description_fa": "حرکت موجودی کالا",
            "description_en": "Stock movement",
        },
        {
            "code": "RAW_MATERIALS",
            "name_fa": "مواد اولیه",
            "name_en": "Raw Materials",
            "description_fa": "هزینه‌های مواد اولیه",
            "description_en": "Material costs",
        },
        {
            "code": "FINANCIAL_RATIOS",
            "name_fa": "نسبت‌های مالی",
            "name_en": "Financial Ratios",
            "description_fa": "نقدینگی، سودآوری و غیره",
            "description_en": "Liquidity, profitability, etc.",
        },
        {
            "code": "GENERAL_EXPENSES",
            "name_fa": "هزینه‌های عمومی",
            "name_en": "General Expenses",
            "description_fa": "هزینه‌های اداری و عمومی",
            "description_en": "Administrative costs",
        },
    ]
    
    async with async_session() as session:
        # Check if data already exists
        result = await session.execute(select(ReportType))
        existing_types = result.scalars().all()
        
        if existing_types:
            print(f"⚠️  Report types already exist ({len(existing_types)} records). Skipping seed.")
            return
        
        # Insert report types
        for data in report_types_data:
            report_type = ReportType(**data)
            session.add(report_type)
        
        await session.commit()
        print(f"✅ Seeded {len(report_types_data)} report types")


async def verify_installation(engine: AsyncEngine, schema_name: str) -> None:
    """Verify that all tables were created successfully."""
    async with engine.begin() as conn:
        # Check schema exists
        result = await conn.execute(
            text(
                "SELECT schema_name FROM information_schema.schemata "
                f"WHERE schema_name = '{schema_name}'"
            )
        )
        schema_exists = result.scalar() is not None
        
        if not schema_exists:
            print(f"❌ Schema '{schema_name}' was not created!")
            return False
        
        # Check tables exist
        result = await conn.execute(
            text(
                f"SELECT table_name FROM information_schema.tables "
                f"WHERE table_schema = '{schema_name}'"
            )
        )
        tables = [row[0] for row in result.fetchall()]
        
        expected_tables = [
            "companies",
            "report_types",
            "financial_reports",
            "balance_sheets",
            "income_statements",
            "financial_ratios",
            "parsing_jobs",
        ]
        
        missing_tables = set(expected_tables) - set(tables)
        if missing_tables:
            print(f"❌ Missing tables: {missing_tables}")
            return False
        
        print(f"✅ All {len(tables)} tables created successfully:")
        for table in sorted(tables):
            print(f"   - {schema_name}.{table}")
        
        return True


async def main() -> None:
    """Main initialization function."""
    print("=" * 80)
    print("🚀 Gravity TSE Codal - Database Initialization")
    print("=" * 80)
    print()
    
    # Load settings
    try:
        settings = Settings()
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        print()
        print("💡 Make sure you have:")
        print("   1. Created a .env file (copy from .env.example)")
        print("   2. Set DATABASE_URL to your PostgreSQL connection string")
        print()
        sys.exit(1)
    
    print(f"📊 Target Database: {settings.database_url.split('@')[1] if '@' in settings.database_url else 'hidden'}")
    print(f"📂 Schema: {settings.db_schema}")
    print()
    
    # Create engine
    engine = create_async_engine(
        settings.database_url,
        echo=settings.database_echo,
        future=True,
    )
    
    try:
        # Test connection
        print("🔌 Testing database connection...")
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            print(f"✅ Connected to PostgreSQL: {version.split(',')[0]}")
        print()
        
        # Create schema
        print(f"📦 Creating schema '{settings.db_schema}'...")
        await create_schema(engine, settings.db_schema)
        print()
        
        # Create tables
        print("🏗️  Creating tables...")
        await create_tables(engine)
        print()
        
        # Seed data
        print("🌱 Seeding initial data...")
        await seed_report_types(engine, settings.db_schema)
        print()
        
        # Verify
        print("🔍 Verifying installation...")
        success = await verify_installation(engine, settings.db_schema)
        print()
        
        if success:
            print("=" * 80)
            print("🎉 Database initialization completed successfully!")
            print("=" * 80)
            print()
            print("📝 Next steps:")
            print("   1. Start the API: uvicorn app.main:app --reload")
            print("   2. Upload MHTML files via /api/v1/upload")
            print("   3. Access API docs: http://localhost:8100/docs")
            print()
        else:
            print("=" * 80)
            print("⚠️  Database initialization completed with warnings")
            print("=" * 80)
            sys.exit(1)
    
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        print()
        print("💡 Troubleshooting:")
        print("   - Verify DATABASE_URL is correct")
        print("   - Ensure PostgreSQL is running")
        print("   - Check user has CREATE privileges")
        print()
        sys.exit(1)
    
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
