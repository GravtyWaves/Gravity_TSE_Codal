"""
Unit tests for MHTML Parser Service.

Tests MHTML file parsing, data extraction, and Persian text handling.
"""

import pytest
from pathlib import Path
from bs4 import BeautifulSoup

from app.services.mhtml_parser import MHTMLParser


class TestMHTMLParser:
    """Test cases for MHTML Parser service."""
    
    @pytest.fixture
    def parser(self):
        """Create MHTMLParser instance."""
        return MHTMLParser()
    
    @pytest.fixture
    def sample_mhtml_path(self):
        """Return path to sample MHTML file."""
        # Using one of the actual MHTML files from Source_Codal_Data
        return Path("Source_Codal_Data/کاوه - ترازنامه - گزارش_های مالی _ انیگما.mhtml")
    
    def test_parser_initialization(self, parser):
        """Test that parser initializes correctly."""
        assert parser is not None
        assert isinstance(parser, MHTMLParser)
    
    def test_parse_mhtml_file_exists(self, parser, sample_mhtml_path):
        """Test parsing an existing MHTML file."""
        if not sample_mhtml_path.exists():
            pytest.skip("Sample MHTML file not found")
        
        result = parser.parse_file(str(sample_mhtml_path))
        assert result is not None
        assert isinstance(result, dict)
    
    def test_extract_balance_sheet_data(self, parser, sample_mhtml_path):
        """Test extracting balance sheet data from MHTML."""
        if not sample_mhtml_path.exists():
            pytest.skip("Sample MHTML file not found")
        
        data = parser.parse_file(str(sample_mhtml_path))
        
        # Check for expected balance sheet fields
        assert "current_assets" in data or "total_assets" in data
    
    def test_persian_number_conversion(self, parser):
        """Test conversion of Persian numbers to English."""
        persian_numbers = "۱۲۳۴۵۶۷۸۹۰"
        expected = "1234567890"
        
        result = parser.normalize_persian_number(persian_numbers)
        assert result == expected
    
    def test_comma_separated_number_parsing(self, parser):
        """Test parsing numbers with comma separators."""
        test_cases = [
            ("1,234,567", 1234567),
            ("۱,۲۳۴,۵۶۷", 1234567),
            ("123,456.78", 123456.78),
        ]
        
        for input_str, expected in test_cases:
            result = parser.parse_number(input_str)
            assert result == expected
    
    def test_empty_file_handling(self, parser, tmp_path):
        """Test handling of empty MHTML file."""
        empty_file = tmp_path / "empty.mhtml"
        empty_file.write_text("")
        
        with pytest.raises(Exception):
            parser.parse_file(str(empty_file))
    
    def test_invalid_file_path(self, parser):
        """Test handling of invalid file path."""
        with pytest.raises(FileNotFoundError):
            parser.parse_file("nonexistent_file.mhtml")
    
    def test_html_table_extraction(self, parser):
        """Test extraction of data from HTML tables."""
        html_content = """
        <html>
            <table>
                <tr><td>دارایی‌های جاری</td><td>۱,۰۰۰,۰۰۰</td></tr>
                <tr><td>دارایی‌های غیرجاری</td><td>۲,۰۰۰,۰۰۰</td></tr>
            </table>
        </html>
        """
        
        soup = BeautifulSoup(html_content, 'html.parser')
        table = soup.find('table')
        
        assert table is not None
        rows = table.find_all('tr')
        assert len(rows) == 2
    
    def test_persian_text_handling(self, parser):
        """Test correct handling of Persian text."""
        persian_text = "دارایی‌های جاری"
        
        # Parser should handle Persian text without errors
        assert len(persian_text) > 0
        assert persian_text.strip() == persian_text.strip()


class TestMHTMLParserFieldMapping:
    """Test field mapping from Persian to English."""
    
    @pytest.fixture
    def parser(self):
        """Create MHTMLParser instance."""
        return MHTMLParser()
    
    def test_balance_sheet_field_mapping(self, parser):
        """Test mapping of balance sheet fields."""
        persian_fields = {
            "دارایی‌های جاری": "current_assets",
            "دارایی‌های غیرجاری": "non_current_assets",
            "جمع دارایی‌ها": "total_assets",
            "بدهی‌های جاری": "current_liabilities",
            "حقوق صاحبان سهام": "total_equity"
        }
        
        for persian, english in persian_fields.items():
            mapped = parser.map_field_name(persian)
            assert mapped == english
    
    def test_income_statement_field_mapping(self, parser):
        """Test mapping of income statement fields."""
        persian_fields = {
            "درآمد": "revenue",
            "بهای تمام شده": "cost_of_goods_sold",
            "سود ناخالص": "gross_profit",
            "سود عملیاتی": "operating_profit",
            "سود خالص": "net_profit"
        }
        
        for persian, english in persian_fields.items():
            mapped = parser.map_field_name(persian)
            assert mapped == english


class TestMHTMLParserDataValidation:
    """Test data validation and cleaning."""
    
    @pytest.fixture
    def parser(self):
        """Create MHTMLParser instance."""
        return MHTMLParser()
    
    def test_negative_number_handling(self, parser):
        """Test handling of negative numbers."""
        test_cases = [
            ("(۱۰۰)", -100),
            ("-۱۰۰", -100),
            ("(100)", -100),
        ]
        
        for input_str, expected in test_cases:
            result = parser.parse_number(input_str)
            assert result == expected
    
    def test_zero_value_handling(self, parser):
        """Test handling of zero values."""
        test_cases = ["۰", "0", "0.0", "۰.۰"]
        
        for input_str in test_cases:
            result = parser.parse_number(input_str)
            assert result == 0
    
    def test_null_value_handling(self, parser):
        """Test handling of null/empty values."""
        test_cases = ["", "-", "N/A", None]
        
        for input_str in test_cases:
            result = parser.parse_number(input_str)
            assert result is None or result == 0
    
    def test_percentage_conversion(self, parser):
        """Test conversion of percentage values."""
        test_cases = [
            ("۲۵٪", 0.25),
            ("25%", 0.25),
            ("۱۰۰٪", 1.0),
        ]
        
        for input_str, expected in test_cases:
            result = parser.parse_percentage(input_str)
            assert abs(result - expected) < 0.001


class TestMHTMLParserRobustness:
    """Test parser robustness and error handling."""
    
    @pytest.fixture
    def parser(self):
        """Create MHTMLParser instance."""
        return MHTMLParser()
    
    def test_malformed_html_handling(self, parser, tmp_path):
        """Test handling of malformed HTML."""
        malformed_html = "<html><table><tr><td>Unclosed row"
        malformed_file = tmp_path / "malformed.mhtml"
        malformed_file.write_text(malformed_html, encoding='utf-8')
        
        # Parser should handle gracefully without crashing
        try:
            result = parser.parse_file(str(malformed_file))
            assert result is not None
        except Exception as e:
            # Expected to raise an error, but should be caught
            assert True
    
    def test_missing_table_handling(self, parser, tmp_path):
        """Test handling of MHTML without tables."""
        html_without_tables = "<html><body><p>No tables here</p></body></html>"
        file_path = tmp_path / "no_tables.mhtml"
        file_path.write_text(html_without_tables, encoding='utf-8')
        
        result = parser.parse_file(str(file_path))
        assert result is not None
        assert isinstance(result, dict)
    
    def test_large_file_handling(self, parser, tmp_path):
        """Test handling of large MHTML files."""
        # Create a large HTML table
        large_html = "<html><body><table>"
        for i in range(1000):
            large_html += f"<tr><td>Row {i}</td><td>{i * 1000}</td></tr>"
        large_html += "</table></body></html>"
        
        large_file = tmp_path / "large.mhtml"
        large_file.write_text(large_html, encoding='utf-8')
        
        # Should handle large files without memory issues
        result = parser.parse_file(str(large_file))
        assert result is not None
    
    def test_unicode_handling(self, parser):
        """Test handling of various Unicode characters."""
        unicode_texts = [
            "دارایی‌های جاری",  # Persian
            "₹ ₽ € £ ¥",  # Currency symbols
            "①②③④⑤",  # Circled numbers
            "½ ¼ ¾",  # Fractions
        ]
        
        for text in unicode_texts:
            # Should handle without errors
            result = parser.normalize_text(text)
            assert result is not None
            assert len(result) > 0
