# 🚀 Deployment Guide - Gravity TSE Codal Microservice

**Version:** 1.0.0  
**Last Updated:** November 13, 2025

---

## 📖 Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Deployment Scenarios](#deployment-scenarios)
4. [Step-by-Step Deployment](#step-by-step-deployment)
5. [Multi-Project Usage](#multi-project-usage)
6. [Troubleshooting](#troubleshooting)
7. [Production Checklist](#production-checklist)

---

## 🎯 Overview

This microservice is **database-agnostic** - it does NOT create its own PostgreSQL database. Instead, it creates a `tse` schema with 7 tables in **any existing PostgreSQL database** you provide.

### Key Characteristics:

✅ **No Database Creation** - Works with your existing PostgreSQL  
✅ **Single Command Setup** - `python scripts/init_database.py`  
✅ **Multi-Project Ready** - Use in unlimited projects simultaneously  
✅ **Zero Conflicts** - Each deployment uses isolated `tse` schema  
✅ **Plug & Play** - Copy to any project, configure, run  

---

## 📋 Prerequisites

### Required:
- **Python:** 3.11 or higher
- **PostgreSQL:** 16+ (any existing instance)
- **User Permissions:** CREATE SCHEMA, CREATE TABLE privileges
- **Network:** Access to PostgreSQL server (local or remote)

### Optional:
- **Docker:** For containerized deployment
- **Git:** For version control
- **Virtual Environment:** Recommended for isolation

---

## 🏗️ Deployment Scenarios

### Scenario 1: Local Development (Existing PostgreSQL)

**Use Case:** You have PostgreSQL running locally (installed or Docker)

```bash
# 1. Clone repository
git clone https://github.com/GravityWavesMl/gravity-tse-codal.git
cd gravity-tse-codal

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure database connection
cp .env.example .env
nano .env  # Set DATABASE_URL to your local PostgreSQL

# Example .env:
# DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/my_local_db

# 5. Initialize database
python scripts/init_database.py

# 6. Done! Start using the service
```

---

### Scenario 2: Docker PostgreSQL Container

**Use Case:** You want to use a separate PostgreSQL container

```bash
# 1. Start PostgreSQL container
docker run -d \
  --name my-postgres \
  -e POSTGRES_PASSWORD=mypassword \
  -e POSTGRES_DB=myprojectdb \
  -p 5432:5432 \
  postgres:16

# 2. Clone and setup TSE Codal service
git clone https://github.com/GravityWavesMl/gravity-tse-codal.git
cd gravity-tse-codal

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Configure .env
cp .env.example .env

# Edit .env:
# DATABASE_URL=postgresql+asyncpg://postgres:mypassword@localhost:5432/myprojectdb

# 4. Initialize
python scripts/init_database.py
```

---

### Scenario 3: Cloud PostgreSQL (AWS RDS, Google Cloud SQL, Azure)

**Use Case:** Production deployment with managed PostgreSQL

```bash
# 1. Create PostgreSQL database in your cloud provider
# AWS RDS: Create RDS PostgreSQL instance
# Google Cloud SQL: Create Cloud SQL PostgreSQL instance  
# Azure: Create Azure Database for PostgreSQL

# 2. Get connection string from cloud provider
# Example:
# AWS RDS: mydb.abc123.us-east-1.rds.amazonaws.com
# Google Cloud SQL: 35.123.45.67 (or Cloud SQL Proxy)
# Azure: myserver.postgres.database.azure.com

# 3. Clone and setup
git clone https://github.com/GravityWavesMl/gravity-tse-codal.git
cd gravity-tse-codal

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 4. Configure .env with cloud database
cp .env.example .env

# Edit .env (example for AWS RDS):
# DATABASE_URL=postgresql+asyncpg://admin:SecurePass123@mydb.abc123.us-east-1.rds.amazonaws.com:5432/production

# 5. Initialize
python scripts/init_database.py

# 6. Deploy API (example with systemd)
sudo cp deploy/tse-codal.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable tse-codal
sudo systemctl start tse-codal
```

---

### Scenario 4: Existing Project Integration

**Use Case:** Add TSE Codal to an existing Django/FastAPI/Flask project

```bash
# Assume you have an existing project with PostgreSQL database:
# - Project: MyAwesomeProject
# - Database: myproject_db
# - Current schemas: public, auth, users

# 1. Copy TSE Codal to your project
cd /path/to/MyAwesomeProject
git clone https://github.com/GravityWavesMl/gravity-tse-codal.git services/tse-codal

# 2. Install dependencies (in your existing virtual environment)
pip install -r services/tse-codal/requirements.txt

# 3. Configure to use YOUR existing database
cd services/tse-codal
cp .env.example .env

# Edit .env:
# DATABASE_URL=postgresql+asyncpg://myuser:mypass@localhost:5432/myproject_db
# (Note: Same database as your main project!)

# 4. Initialize TSE schema in your database
python scripts/init_database.py

# Result: Your database now has:
# - Schemas: public, auth, users, tse (NEW!)
# - TSE tables: tse.companies, tse.financial_reports, etc.
# - No conflicts with your existing tables
```

**Database Structure After Integration:**

```
myproject_db
├── public (your existing tables)
│   ├── users
│   ├── products
│   └── orders
├── auth (your existing schema)
│   ├── sessions
│   └── tokens
└── tse (TSE Codal schema - NEW!)
    ├── companies
    ├── report_types
    ├── financial_reports
    ├── balance_sheets
    ├── income_statements
    ├── financial_ratios
    └── parsing_jobs
```

---

## 🔁 Multi-Project Usage

You can use this service in **unlimited projects** simultaneously. Each project gets its own isolated data.

### Option A: Same PostgreSQL Server, Different Databases

```bash
# Project Alpha
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/project_alpha
python scripts/init_database.py
# Creates: project_alpha.tse schema

# Project Beta
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/project_beta
python scripts/init_database.py
# Creates: project_beta.tse schema

# Project Gamma
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/project_gamma
python scripts/init_database.py
# Creates: project_gamma.tse schema
```

**Result:** 3 separate databases, each with its own `tse` schema. No data sharing.

---

### Option B: Different PostgreSQL Servers

```bash
# Production Project (Cloud)
DATABASE_URL=postgresql+asyncpg://admin:pass@prod-db.example.com:5432/production
python scripts/init_database.py

# Staging Project (Cloud)
DATABASE_URL=postgresql+asyncpg://admin:pass@staging-db.example.com:5432/staging
python scripts/init_database.py

# Development Project (Local)
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/dev
python scripts/init_database.py
```

**Result:** 3 completely separate databases on different servers.

---

### Option C: Same Database, Different Schemas (Advanced)

If you need multiple TSE deployments in the SAME database:

```python
# Modify app/config.py:
db_schema: str = Field(default="tse", env="DB_SCHEMA")
```

```bash
# Deployment 1 (default)
DB_SCHEMA=tse
python scripts/init_database.py
# Creates: mydb.tse schema

# Deployment 2 (testing)
DB_SCHEMA=tse_test
python scripts/init_database.py
# Creates: mydb.tse_test schema

# Deployment 3 (staging)
DB_SCHEMA=tse_staging
python scripts/init_database.py
# Creates: mydb.tse_staging schema
```

---

## 🛠️ Step-by-Step Deployment

### Step 1: Prepare PostgreSQL Database

**Option 1: Use Existing Database**
```bash
# No action needed - use your existing PostgreSQL database
# Just need connection credentials
```

**Option 2: Create New Database**
```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create new database
CREATE DATABASE my_project_db;

-- Create user (optional)
CREATE USER tse_user WITH PASSWORD 'secure_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE my_project_db TO tse_user;

-- Exit
\q
```

---

### Step 2: Clone and Install

```bash
# Clone repository
git clone https://github.com/GravityWavesMl/gravity-tse-codal.git
cd gravity-tse-codal

# Create virtual environment
python -m venv .venv

# Activate
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

---

### Step 3: Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit .env file
nano .env  # or vim, code, notepad, etc.
```

**Minimum Required Configuration:**

```dotenv
# DATABASE CONNECTION (REQUIRED)
DATABASE_URL=postgresql+asyncpg://user:password@host:port/database_name

# SECURITY (REQUIRED for production)
SECRET_KEY=your-secret-key-minimum-32-characters-change-this

# APPLICATION (Optional - has defaults)
APP_ENV=development
DEBUG=true
API_PORT=8100
```

**Example Configurations:**

```dotenv
# Local Development
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/my_dev_db
SECRET_KEY=dev-secret-key-not-for-production-12345678
APP_ENV=development
DEBUG=true

# Production
DATABASE_URL=postgresql+asyncpg://admin:SecurePass123!@prod-db.example.com:5432/production_db
SECRET_KEY=6f8a3e9d2b7c4f1a0e5d8c3b9f2a6e1d4c8b5f0a3e9d2b7c4f1a0e5d8c3b
APP_ENV=production
DEBUG=false
LOG_LEVEL=WARNING
```

---

### Step 4: Initialize Database

```bash
# Run initialization script
python scripts/init_database.py
```

**Expected Output:**

```
🚀 Gravity TSE Codal - Database Initialization
================================================================================

📊 Target Database: localhost:5432/my_project_db
📂 Schema: tse

🔌 Testing database connection...
✅ Connected to PostgreSQL: PostgreSQL 16.1 on x86_64-pc-linux-gnu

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

### Step 5: Verify Installation

```bash
# Method 1: Check database directly
psql -U postgres -d my_project_db -c "\dn"  # List schemas (should see 'tse')
psql -U postgres -d my_project_db -c "\dt tse.*"  # List tse tables

# Method 2: Query report types
psql -U postgres -d my_project_db -c "SELECT * FROM tse.report_types;"

# Expected output: 10 rows (Balance Sheet, Income Statement, etc.)
```

---

## 🔥 Troubleshooting

### Issue 1: "DATABASE_URL is required"

**Error:**
```
ValidationError: database_url Field required
```

**Solution:**
```bash
# Ensure .env file exists and has DATABASE_URL
cat .env | grep DATABASE_URL

# If empty, add:
echo "DATABASE_URL=postgresql+asyncpg://user:pass@host:port/dbname" >> .env
```

---

### Issue 2: "Connection refused"

**Error:**
```
ConnectionRefusedError: [WinError 1225] The remote computer refused the network connection
```

**Solution:**
```bash
# 1. Check PostgreSQL is running
sudo systemctl status postgresql  # Linux
brew services list  # Mac
# Windows: Services app -> PostgreSQL

# 2. Check PostgreSQL is listening
netstat -an | grep 5432

# 3. Test connection manually
psql -U postgres -h localhost -p 5432
```

---

### Issue 3: "Permission denied to create schema"

**Error:**
```
permission denied for database my_db
```

**Solution:**
```sql
-- Connect as superuser
psql -U postgres

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE my_db TO your_user;

-- Or make user superuser (not recommended for production)
ALTER USER your_user WITH SUPERUSER;
```

---

### Issue 4: "Schema 'tse' already exists"

**Not an error!** This means database was already initialized.

```bash
# To verify, check tables exist:
psql -U postgres -d my_db -c "\dt tse.*"

# To reinitialize (drops and recreates):
# WARNING: This deletes all data!
psql -U postgres -d my_db -c "DROP SCHEMA IF EXISTS tse CASCADE;"
python scripts/init_database.py
```

---

## ✅ Production Checklist

Before deploying to production, verify:

### Security:
- [ ] `SECRET_KEY` is strong (32+ characters, random)
- [ ] `DATABASE_URL` uses strong password
- [ ] `DEBUG=false` in production
- [ ] SSL/TLS enabled for database connection
- [ ] Firewall rules configured
- [ ] Environment variables not hardcoded

### Database:
- [ ] PostgreSQL 16+ version
- [ ] Backups configured
- [ ] Connection pooling configured (pool_size=20)
- [ ] Database user has minimal required privileges
- [ ] Indexes created (automatic with init script)

### Application:
- [ ] Virtual environment activated
- [ ] Dependencies installed from requirements.txt
- [ ] Log level set to WARNING or ERROR
- [ ] CORS origins configured
- [ ] Health check endpoint working

### Monitoring:
- [ ] Application logs configured
- [ ] Database slow query logging enabled
- [ ] Metrics collection setup
- [ ] Alerting configured

### Documentation:
- [ ] Connection string documented (without password!)
- [ ] Deployment procedure documented
- [ ] Rollback procedure documented
- [ ] Team access credentials stored securely

---

## 📚 Additional Resources

- **README.md** - Quick start guide
- **TEAM_PROMPT.md** - Complete project specifications
- **app/core/database.py** - Database connection code
- **app/models/** - SQLAlchemy models
- **scripts/init_database.py** - Initialization script source code

---

## 🆘 Support

For issues or questions:

1. Check troubleshooting section above
2. Review TEAM_PROMPT.md for architecture details
3. Inspect logs: `tail -f logs/app.log`
4. Open GitHub issue with error details

---

**Last Updated:** November 13, 2025  
**Version:** 1.0.0  
**Team:** Gravity Elite Development Team (IQ 180+)
