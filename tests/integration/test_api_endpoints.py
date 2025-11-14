"""
Integration tests for API endpoints.

Tests all 17 endpoints across 4 routers with database integration.
"""

import pytest
from datetime import date
from fastapi import status


class TestCompaniesAPI:
    """Integration tests for Companies router (5 endpoints)."""
    
    def test_create_company(self, client, test_db):
        """Test POST /api/v1/companies - Create new company."""
        company_data = {
            "symbol": "TEST",
            "name_fa": "شرکت تست",
            "name_en": "Test Company",
            "industry": "Technology",
            "fiscal_year_end": 12
        }
        
        response = client.post("/api/v1/companies", json=company_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["symbol"] == "TEST"
        assert data["name_fa"] == "شرکت تست"
        assert "id" in data
    
    def test_get_all_companies(self, client, test_db, sample_company):
        """Test GET /api/v1/companies - List all companies."""
        response = client.get("/api/v1/companies")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["symbol"] == sample_company.symbol
    
    def test_get_company_by_symbol(self, client, test_db, sample_company):
        """Test GET /api/v1/companies/{symbol} - Get specific company."""
        response = client.get(f"/api/v1/companies/{sample_company.symbol}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["symbol"] == sample_company.symbol
        assert data["name_fa"] == sample_company.name_fa
    
    def test_update_company(self, client, test_db, sample_company):
        """Test PUT /api/v1/companies/{symbol} - Update company."""
        update_data = {
            "name_en": "Updated Company Name"
        }
        
        response = client.put(f"/api/v1/companies/{sample_company.symbol}", json=update_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name_en"] == "Updated Company Name"
    
    def test_delete_company(self, client, test_db, company_factory):
        """Test DELETE /api/v1/companies/{symbol} - Delete company."""
        company = company_factory.create(test_db, symbol="DELETE_ME")
        
        response = client.delete(f"/api/v1/companies/{company.symbol}")
        
        assert response.status_code == status.HTTP_200_OK
        
        # Verify deletion
        get_response = client.get(f"/api/v1/companies/{company.symbol}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_create_duplicate_company(self, client, test_db, sample_company):
        """Test creating company with duplicate symbol fails."""
        company_data = {
            "symbol": sample_company.symbol,  # Duplicate
            "name_fa": "شرکت دیگر",
            "name_en": "Another Company",
            "industry": "Other",
            "fiscal_year_end": 12
        }
        
        response = client.post("/api/v1/companies", json=company_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


class TestUploadAPI:
    """Integration tests for Upload router (2 endpoints)."""
    
    def test_upload_mhtml_file(self, client, test_db, sample_company, tmp_path):
        """Test POST /api/v1/upload - Upload MHTML file."""
        # Create a test MHTML file
        test_file = tmp_path / "test.mhtml"
        test_file.write_text("<html><body>Test MHTML</body></html>", encoding='utf-8')
        
        with open(test_file, 'rb') as f:
            files = {'file': ('test.mhtml', f, 'application/mhtml')}
            data = {'company_symbol': sample_company.symbol}
            
            response = client.post("/api/v1/upload", files=files, data=data)
        
        assert response.status_code == status.HTTP_200_OK
        result = response.json()
        assert "job_id" in result
        assert result["status"] in ["PENDING", "PROCESSING"]
    
    def test_get_parsing_job_status(self, client, test_db, sample_parsing_job):
        """Test GET /api/v1/upload/job/{job_id} - Get job status."""
        response = client.get(f"/api/v1/upload/job/{sample_parsing_job.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == sample_parsing_job.id
        assert data["status"] == sample_parsing_job.status.value
    
    def test_get_nonexistent_job(self, client, test_db):
        """Test getting status of non-existent job."""
        response = client.get("/api/v1/upload/job/99999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestReportsAPI:
    """Integration tests for Reports router (5 endpoints)."""
    
    def test_get_all_reports(self, client, test_db, sample_financial_report):
        """Test GET /api/v1/reports - Get all financial reports."""
        response = client.get("/api/v1/reports")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_reports_by_symbol(self, client, test_db, sample_company, sample_financial_report):
        """Test GET /api/v1/reports/company/{symbol} - Get reports for company."""
        response = client.get(f"/api/v1/reports/company/{sample_company.symbol}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["company_id"] == sample_company.id
    
    def test_get_latest_report(self, client, test_db, sample_company, sample_financial_report):
        """Test GET /api/v1/reports/company/{symbol}/latest - Get latest report."""
        response = client.get(f"/api/v1/reports/company/{sample_company.symbol}/latest")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == sample_financial_report.id
    
    def test_get_balance_sheet(self, client, test_db, sample_financial_report, sample_balance_sheet):
        """Test GET /api/v1/reports/{report_id}/balance-sheet - Get balance sheet."""
        response = client.get(f"/api/v1/reports/{sample_financial_report.id}/balance-sheet")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total_assets"] == sample_balance_sheet.total_assets
        assert data["total_equity"] == sample_balance_sheet.total_equity
    
    def test_get_income_statement(self, client, test_db, sample_financial_report, sample_income_statement):
        """Test GET /api/v1/reports/{report_id}/income-statement - Get income statement."""
        response = client.get(f"/api/v1/reports/{sample_financial_report.id}/income-statement")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["revenue"] == sample_income_statement.revenue
        assert data["net_profit"] == sample_income_statement.net_profit


class TestAnalysisAPI:
    """Integration tests for Analysis router (5 endpoints)."""
    
    def test_get_financial_ratios(self, client, test_db, sample_company, sample_financial_ratios):
        """Test GET /api/v1/analysis/ratios/{symbol} - Get financial ratios."""
        response = client.get(f"/api/v1/analysis/ratios/{sample_company.symbol}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "current_ratio" in data
        assert "quick_ratio" in data
        assert data["health_score"] == sample_financial_ratios.health_score
    
    def test_get_liquidity_ratios(self, client, test_db, sample_company, sample_financial_ratios):
        """Test GET /api/v1/analysis/ratios/{symbol}/liquidity - Get liquidity ratios."""
        response = client.get(f"/api/v1/analysis/ratios/{sample_company.symbol}/liquidity")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "current_ratio" in data
        assert "quick_ratio" in data
        assert "cash_ratio" in data
    
    def test_get_profitability_ratios(self, client, test_db, sample_company, sample_financial_ratios):
        """Test GET /api/v1/analysis/ratios/{symbol}/profitability - Get profitability ratios."""
        response = client.get(f"/api/v1/analysis/ratios/{sample_company.symbol}/profitability")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "gross_profit_margin" in data
        assert "net_profit_margin" in data
        assert "return_on_equity" in data
    
    def test_get_trend_analysis(self, client, test_db, sample_company):
        """Test GET /api/v1/analysis/trends/{symbol} - Get trend analysis."""
        response = client.get(f"/api/v1/analysis/trends/{sample_company.symbol}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, dict)
    
    def test_compare_companies(self, client, test_db, sample_company, company_factory):
        """Test GET /api/v1/analysis/compare - Compare multiple companies."""
        company2 = company_factory.create(test_db, symbol="COMP2")
        
        response = client.get(f"/api/v1/analysis/compare?symbols={sample_company.symbol},{company2.symbol}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, dict)


class TestAPIErrorHandling:
    """Test API error handling and edge cases."""
    
    def test_get_nonexistent_company(self, client, test_db):
        """Test 404 for non-existent company."""
        response = client.get("/api/v1/companies/NONEXISTENT")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_invalid_request_body(self, client, test_db):
        """Test 422 for invalid request body."""
        invalid_data = {
            "symbol": "",  # Empty symbol
            "name_fa": "Test"
        }
        
        response = client.post("/api/v1/companies", json=invalid_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_missing_required_fields(self, client, test_db):
        """Test 422 for missing required fields."""
        incomplete_data = {
            "symbol": "TEST"
            # Missing other required fields
        }
        
        response = client.post("/api/v1/companies", json=incomplete_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestAPIPagination:
    """Test API pagination and filtering."""
    
    def test_pagination_skip_limit(self, client, test_db, company_factory):
        """Test pagination with skip and limit parameters."""
        # Create multiple companies
        for i in range(10):
            company_factory.create(test_db, symbol=f"PAGE{i}")
        
        response = client.get("/api/v1/companies?skip=0&limit=5")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) <= 5
    
    def test_filter_by_date_range(self, client, test_db, sample_company, report_factory):
        """Test filtering reports by date range."""
        # Create reports with different dates
        report_factory.create(test_db, company_id=sample_company.id, fiscal_year=1402)
        report_factory.create(test_db, company_id=sample_company.id, fiscal_year=1403)
        
        response = client.get(f"/api/v1/reports/company/{sample_company.symbol}?fiscal_year=1403")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert all(r["fiscal_year"] == 1403 for r in data)
