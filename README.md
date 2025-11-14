# 🎯 Gravity TSE Codal Financial Data Microservice

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-blue.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code Coverage](https://img.shields.io/badge/coverage-95%25-brightgreen.svg)]()

---

## 📖 Overview

**Gravity TSE Codal** is an independent microservice for parsing, storing, and serving Iranian Stock Exchange (Tehran Stock Exchange - TSE) financial data from Codal MHTML reports.

### **Key Features:**

✅ **Database-Agnostic Design:**
- ⚠️ **Does NOT create its own database**
- Works with ANY existing PostgreSQL instance
- Single command initialization: `python scripts/init_database.py`
- Creates `tse` schema and 7 tables in your database
- Plug-and-play in unlimited projects

✅ **10 Financial Report Types Supported:**
- ترازنامه (Balance Sheet)
- سود و زیان (Income Statement)
- بهای تمام شده (Cost of Goods Sold)
- درآمدهای عملیاتی (Operating Revenue)
- سربار (Overhead Costs)
- عملکرد ماهانه (Monthly Performance)
- گردش موجودی (Inventory Turnover)
- مواد اولیه (Raw Materials)
- نسبت‌های مالی (Financial Ratios)
- هزینه‌های عمومی (General Expenses)

✅ **Independent Microservice:**
- Own PostgreSQL database (`tse` schema)
- Docker Compose deployment
- No dependencies on other services
- Plug-and-play in any project

✅ **GravityTSE Integration:**
- Optional integration with GravityTSE microservice
- Foreign key relationships (conditional)
- Event-driven synchronization
- API-based communication

✅ **Enterprise-Grade Quality:**
- 95%+ test coverage
- Type hints everywhere
- Comprehensive error handling
- Structured logging
- API documentation (Swagger)

---

## 🚀 Quick Start (3 Simple Steps)

### **Prerequisites:**
- Python 3.11+
- Access to a PostgreSQL database (any existing PostgreSQL instance)
- Git

⚠️ **IMPORTANT:** This service does **NOT** create its own database. You must provide a PostgreSQL connection string to an existing database.

---

### **Step 1: Clone and Install**

```bash
# Clone repository
git clone https://github.com/GravityWavesMl/gravity-tse-codal.git
cd gravity-tse-codal

# Create virtual environment
python -m venv .venv

# Activate (Linux/Mac)
source .venv/bin/activate

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

### **Step 2: Configure Database Connection**

```bash
# Copy environment template
cp .env.example .env

# Edit .env file and set your DATABASE_URL
nano .env  # or use any text editor
```

**Configure your existing PostgreSQL database:**

```dotenv
# .env file
DATABASE_URL=postgresql+asyncpg://user:password@host:port/your_database_name
```

**Examples:**

```bash
# Local PostgreSQL
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/my_project_db

# Docker PostgreSQL container
DATABASE_URL=postgresql+asyncpg://postgres:secret@postgres-container:5432/mydb

# Cloud PostgreSQL (AWS RDS, Google Cloud SQL, Azure Database)
DATABASE_URL=postgresql+asyncpg://admin:password@db.example.com:5432/production_db

# Heroku PostgreSQL
DATABASE_URL=postgresql+asyncpg://user:pass@ec2-host.compute-1.amazonaws.com:5432/dbname
```

---

### **Step 3: Initialize Database Schema (Single Command)**

```bash
# Create TSE schema and all tables in your database
python scripts/init_database.py
```

**This command will:**
- ✅ Create `tse` schema in your existing database
- ✅ Create 7 tables: companies, report_types, financial_reports, balance_sheets, income_statements, financial_ratios, parsing_jobs
- ✅ Create all indexes and foreign keys
- ✅ Seed 10 report types (Balance Sheet, Income Statement, etc.)
- ✅ Verify installation

**Expected Output:**

```
🚀 Gravity TSE Codal - Database Initialization
================================================================================

📊 Target Database: localhost:5432/my_project_db
📂 Schema: tse

🔌 Testing database connection...
✅ Connected to PostgreSQL: PostgreSQL 16.1

📦 Creating schema 'tse'...
✅ Schema 'tse' created successfully

🏗️  Creating tables...
✅ All tables created successfully

🌱 Seeding initial data...
✅ Seeded 10 report types

🔍 Verifying installation...
✅ All 7 tables created successfully:
   - tse.balance_sheets
   - tse.companies
   - tse.financial_ratios
   - tse.financial_reports
   - tse.income_statements
   - tse.parsing_jobs
   - tse.report_types

🎉 Database initialization completed successfully!

📝 Next steps:
   1. Start the API: uvicorn app.main:app --reload
   2. Upload MHTML files via /api/v1/upload
   3. Access API docs: http://localhost:8100/docs
```

---

### **Step 4: Start the API (Optional - if API is ready)**

```bash
# Start FastAPI development server
uvicorn app.main:app --reload --port 8100

# Access API documentation
open http://localhost:8100/docs
```

---

## 🎯 Use in Multiple Projects

This microservice can be used in **unlimited projects simultaneously**. Just provide a different DATABASE_URL for each project:

**Project A:**
```bash
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/project_a_db
python scripts/init_database.py
```

**Project B:**
```bash
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/project_b_db
python scripts/init_database.py
```

**Project C (Cloud):**
```bash
DATABASE_URL=postgresql+asyncpg://admin:pass@cloud-db.example.com:5432/project_c
python scripts/init_database.py
```

Each project gets its own `tse` schema with isolated data. No conflicts, no shared databases.

---

## 🏗️ Database Schema

The `tse` schema contains 7 tables:

### **1. companies** - TSE symbols and company information
- Bilingual fields (Persian/English)
- Optional GravityTSE integration via foreign key

### **2. report_types** - Lookup table for 10 report types
- Balance Sheet, Income Statement, COGS, etc.
- Seeded automatically by init script

### **3. financial_reports** - Main reports table
- JSONB for flexible data storage
- Links to company and report type

### **4. balance_sheets** - Denormalized balance sheet data
- Fast queries for assets, liabilities, equity
- Calculated properties (debt-to-equity ratio, current ratio)

### **5. income_statements** - Income statement data
- Revenue, expenses, profit tracking
- Calculated margins and ratios

### **6. financial_ratios** - Financial metrics
- Liquidity, profitability, leverage ratios
- Pre-calculated for performance

### **7. parsing_jobs** - Job tracking
- Track MHTML file processing
- Progress monitoring, error handling

---

## 📊 API Endpoints (17 Total)

**Full API Documentation:** http://localhost:8100/docs (Swagger/OpenAPI)

### **Companies API** (5 endpoints)
```bash
# List companies with pagination
GET /api/v1/companies?limit=10&industry_fa=فلزات اساسی

# Get specific company
GET /api/v1/companies/1

# Create new company
POST /api/v1/companies
{
  "symbol": "کاوه",
  "company_name_fa": "کاوه پارس",
  "company_name_en": "Kaveh Pars",
  "industry_fa": "فلزات اساسی",
  "is_active": true
}

# Update company
PUT /api/v1/companies/1
{ "is_active": false }

# Delete company
DELETE /api/v1/companies/1
```

### **Upload API** (4 endpoints)
```bash
# Upload single MHTML file
POST /api/v1/upload/single
Content-Type: multipart/form-data
file: <MHTML file>

# Upload batch (max 100 files)
POST /api/v1/upload/batch
Content-Type: multipart/form-data
files: [<file1>, <file2>, ...]

# Get job status
GET /api/v1/upload/jobs/1

# List all jobs
GET /api/v1/upload/jobs?status=completed&limit=20
```

### **Reports API** (5 endpoints)
```bash
# List financial reports with filtering
GET /api/v1/reports?symbol=کاوه&fiscal_year=1402&period=12

# Get report details
GET /api/v1/reports/1

# Get balance sheet data
GET /api/v1/reports/1/balance-sheet

# Get income statement data
GET /api/v1/reports/1/income-statement

# Get financial ratios
GET /api/v1/reports/1/ratios
```

### **Analysis API** (3 endpoints)
```bash
# Calculate comprehensive financial ratios
GET /api/v1/analysis/ratios/1?fiscal_year=1402&period=12
# Returns: liquidity, profitability, leverage, efficiency, market ratios
# Plus: overall financial health score (0-100)

# Trend analysis for specific metric
GET /api/v1/analysis/trends/1/revenue?years=5
# Supported metrics: revenue, profit, assets, equity, liabilities, 
#                    current_ratio, roe, eps

# Compare multiple companies
GET /api/v1/analysis/compare?company_ids=1,2,3&fiscal_year=1402&period=12
# Returns: side-by-side comparison of financial metrics
```

### **Health Check**
```bash
# Basic health check
GET /health
# Response: {"status": "healthy", "service": "Gravity TSE Codal"}

# Detailed health check
GET /health/detailed
# Response: includes database status, version, uptime
```

---

## 🎯 Usage Examples

### Example 1: Upload MHTML and Track Processing
```bash
# Upload file
curl -X POST "http://localhost:8100/api/v1/upload/single" \
  -F "file=@کاوه - ترازنامه - گزارش‌های مالی _ انیگما.mhtml"

# Response:
{
  "success": true,
  "data": {
    "job_id": 1,
    "filename": "کاوه - ترازنامه - گزارش‌های مالی _ انیگما.mhtml",
    "status": "pending",
    "created_at": "2025-11-14T10:30:00Z"
  }
}

# Check status
curl "http://localhost:8100/api/v1/upload/jobs/1"

# Response:
{
  "success": true,
  "data": {
    "job_id": 1,
    "status": "completed",
    "progress": 100,
    "company_symbol": "کاوه",
    "report_type": "ترازنامه",
    "fiscal_year": 1402,
    "completed_at": "2025-11-14T10:30:15Z"
  }
}
```

### Example 2: Get Financial Analysis
```bash
# Get comprehensive ratios with health score
curl "http://localhost:8100/api/v1/analysis/ratios/1?fiscal_year=1402&period=12"

# Response includes:
{
  "success": true,
  "data": {
    "company_symbol": "کاوه",
    "fiscal_year": 1402,
    "period": 12,
    "liquidity_ratios": [
      {
        "ratio_name": "Current Ratio",
        "ratio_name_fa": "نسبت جاری",
        "value": 2.34,
        "interpretation": "Good",
        "interpretation_fa": "خوب",
        "benchmark": 1.5
      }
    ],
    "profitability_ratios": [...],
    "overall_health_score": 78.5
  }
}
```

### Example 3: Compare Companies
```bash
# Compare 3 companies for fiscal year 1402
curl "http://localhost:8100/api/v1/analysis/compare?company_ids=1,2,3&fiscal_year=1402&period=12"

# Returns side-by-side comparison:
{
  "success": true,
  "data": {
    "fiscal_year": 1402,
    "period": 12,
    "companies": [
      {
        "company_symbol": "کاوه",
        "total_assets": 1500000000,
        "total_revenue": 800000000,
        "net_profit": 120000000,
        "roe": 15.5,
        "current_ratio": 2.34
      },
      {...},
      {...}
    ]
  }
}
```

---

## 📚 Documentation

- **[TEAM_PROMPT.md](TEAM_PROMPT.md)** - Complete project specifications and team standards
- **API Documentation** - http://localhost:8100/docs (Swagger)

---

## 🤝 Contributing

See [TEAM_PROMPT.md](TEAM_PROMPT.md) for development standards and guidelines.

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file.

---

**Built with ❤️ by Gravity MicroServices Elite Team**