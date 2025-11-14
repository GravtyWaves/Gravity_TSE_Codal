# 🚀 Quick Reference - Gravity TSE Codal Microservice

## ⚡ 3-Step Setup

```bash
# 1. Clone and install
git clone <repo> && cd Gravity_TSE_Codal
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure database
cp .env.example .env
nano .env  # Set DATABASE_URL to your PostgreSQL

# 3. Initialize database
python scripts/init_database.py
```

---

## 📝 Environment Variables (Minimum Required)

```dotenv
# .env file
DATABASE_URL=postgresql+asyncpg://user:pass@host:port/your_database_name
SECRET_KEY=your-secret-key-minimum-32-characters
```

---

## 🗄️ Database Structure

**Schema:** `tse` (created in your existing database)

**Tables:** 7 total
- `companies` - TSE symbols and company info
- `report_types` - 10 financial report types (seeded)
- `financial_reports` - Main reports table (JSONB)
- `balance_sheets` - Denormalized balance sheet data
- `income_statements` - Income statement data
- `financial_ratios` - Pre-calculated financial ratios
- `parsing_jobs` - MHTML parsing job tracking

---

## 🔧 Common Commands

```bash
# Initialize database
python scripts/init_database.py

# Check database
psql -U postgres -d your_db -c "\dt tse.*"

# View report types
psql -U postgres -d your_db -c "SELECT * FROM tse.report_types;"

# Start API (when ready)
uvicorn app.main:app --reload --port 8100
```

---

## 🌍 Multi-Project Usage

```bash
# Project A
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/project_a
python scripts/init_database.py

# Project B
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/project_b
python scripts/init_database.py

# No conflicts - each project has isolated 'tse' schema
```

---

## 📚 Documentation

- **README.md** - Quick start guide
- **DEPLOYMENT.md** - Full deployment guide with 4 scenarios
- **TEAM_PROMPT.md** - Complete specifications
- **DATABASE_AGNOSTIC_DESIGN.md** - Architecture explanation

---

## ✅ Verification

```bash
# Test database connection
python -c "from app.config import Settings; s=Settings(); print(s.database_url)"

# Check tables exist
psql -U postgres -d your_db -c "SELECT COUNT(*) FROM tse.report_types;"
# Should return: 10

# List all tables
psql -U postgres -d your_db -c "\dt tse.*"
```

---

## 🆘 Troubleshooting

**"DATABASE_URL is required"**
→ Create `.env` file with `DATABASE_URL=...`

**"Connection refused"**
→ Ensure PostgreSQL is running on specified host/port

**"Permission denied"**
→ Grant user CREATE SCHEMA privileges

**"Schema already exists"**
→ Not an error! Database already initialized

---

## 🎯 Key Features

✅ Database-agnostic (works with ANY PostgreSQL)  
✅ Single command setup  
✅ Multi-project ready  
✅ No conflicts  
✅ Plug & play  

---

**Version:** 1.0.0  
**Last Updated:** November 13, 2025
