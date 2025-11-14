"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/services/mhtml_parser.py
Description  : MHTML file parser for Enigma financial reports
Language     : Python 3.11+
Dependencies : beautifulsoup4, lxml

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Takeshi Yamamoto (Performance Engineer)
Contributors      : Elena Volkov (Backend Developer)
Team Vote         : Vote #004 - APPROVED 8/9 (BeautifulSoup + email)
Cost              : $300 (2 hours × $150/hour)

================================================================================
"""

import email
import logging
from email.message import Message
from typing import Optional, Dict, Any, List
from pathlib import Path
from bs4 import BeautifulSoup, Tag
from datetime import datetime

logger = logging.getLogger(__name__)


class MHTMLParseError(Exception):
    """Raised when MHTML parsing fails."""
    pass


class MHTMLParser:
    """
    Parse MHTML files from Enigma panel containing TSE financial reports.
    
    Supports 10 report types:
    1. ترازنامه (Balance Sheet)
    2. سود و زیان (Income Statement)
    3. بهای تمام شده (Cost of Goods Sold)
    4. درآمدهای عملیاتی (Operating Revenue)
    5. سربار (Overhead Costs)
    6. عملکرد ماهانه (Monthly Performance)
    7. گردش موجودی (Inventory Turnover)
    8. مواد اولیه (Raw Materials)
    9. نسبت‌های مالی (Financial Ratios)
    10. هزینه‌های عمومی (General Expenses)
    
    Example:
        >>> parser = MHTMLParser()
        >>> data = parser.parse_file("کاوه - ترازنامه - گزارش‌های مالی _ انیگما.mhtml")
        >>> print(data['symbol'])  # 'کاوه'
        >>> print(data['report_type'])  # 'ترازنامه'
    """
    
    def __init__(self, encoding: str = 'utf-8'):
        """
        Initialize MHTML parser.
        
        Args:
            encoding: Character encoding for text (default: utf-8 for Persian)
        """
        self.encoding = encoding
        self._report_type_mapping = self._build_report_type_mapping()
    
    def _build_report_type_mapping(self) -> Dict[str, str]:
        """
        Build mapping of Persian report names to English codes.
        
        Returns:
            Dictionary mapping Persian names to English codes
        """
        return {
            'ترازنامه': 'BALANCE_SHEET',
            'سود و زیان': 'INCOME_STATEMENT',
            'بهای تمام شده': 'COGS',
            'درآمدهای عملیاتی': 'OPERATING_REVENUE',
            'سربار': 'OVERHEAD',
            'عملکرد ماهانه': 'MONTHLY_PERFORMANCE',
            'گردش موجودی': 'INVENTORY_TURNOVER',
            'مواد اولیه': 'RAW_MATERIALS',
            'نسبت‌های مالی': 'FINANCIAL_RATIOS',
            'نسبت های مالی': 'FINANCIAL_RATIOS',  # Alternative spelling
            'هزینه‌های عمومی': 'GENERAL_EXPENSES',
            'هزینه های عمومی': 'GENERAL_EXPENSES',  # Alternative spelling
        }
    
    def parse_file(self, file_path: str | Path) -> Dict[str, Any]:
        """
        Parse MHTML file and extract financial data.
        
        Args:
            file_path: Path to MHTML file
            
        Returns:
            Dictionary containing:
                - symbol: Company symbol (e.g., 'کاوه')
                - report_type: Report type code (e.g., 'BALANCE_SHEET')
                - report_type_fa: Report type in Persian
                - html_content: Parsed HTML content
                - tables: List of extracted tables
                - metadata: Additional metadata
                
        Raises:
            MHTMLParseError: If parsing fails
            FileNotFoundError: If file doesn't exist
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"MHTML file not found: {file_path}")
        
        logger.info(f"Parsing MHTML file: {file_path.name}")
        
        try:
            # Extract metadata from filename
            metadata = self._parse_filename(file_path.name)
            
            # Read and parse MHTML
            with open(file_path, 'rb') as f:
                msg = email.message_from_binary_file(f)
            
            # Extract HTML content
            html_content = self._extract_html(msg)
            
            # Parse HTML with BeautifulSoup (using lxml backend for performance)
            soup = BeautifulSoup(html_content, 'lxml')
            
            # Extract tables
            tables = self._extract_tables(soup)
            
            # Build result
            result = {
                'symbol': metadata['symbol'],
                'report_type': metadata['report_type'],
                'report_type_fa': metadata['report_type_fa'],
                'file_name': file_path.name,
                'file_size': file_path.stat().st_size,
                'parsed_at': datetime.utcnow().isoformat(),
                'html_content': str(soup),
                'tables': tables,
                'table_count': len(tables),
                'metadata': self._extract_metadata(soup),
            }
            
            logger.info(
                f"Successfully parsed {file_path.name}: "
                f"{len(tables)} tables found"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error parsing MHTML file {file_path.name}: {e}")
            raise MHTMLParseError(f"Failed to parse MHTML file: {e}") from e
    
    def _parse_filename(self, filename: str) -> Dict[str, str]:
        """
        Extract symbol and report type from filename.
        
        Filename format: {SYMBOL} - {REPORT_TYPE} - گزارش‌های مالی _ انیگما.mhtml
        Example: کاوه - ترازنامه - گزارش‌های مالی _ انیگما.mhtml
        
        Args:
            filename: MHTML filename
            
        Returns:
            Dictionary with symbol, report_type, and report_type_fa
            
        Raises:
            MHTMLParseError: If filename format is invalid
        """
        try:
            # Remove .mhtml extension
            name = filename.replace('.mhtml', '').replace('.MHTML', '')
            
            # Split by ' - '
            parts = name.split(' - ')
            
            if len(parts) < 2:
                raise ValueError(f"Invalid filename format: {filename}")
            
            symbol = parts[0].strip()
            report_type_fa = parts[1].strip()
            
            # Map Persian name to English code
            report_type = self._report_type_mapping.get(report_type_fa)
            
            if not report_type:
                logger.warning(
                    f"Unknown report type: {report_type_fa}. "
                    f"Using raw value."
                )
                report_type = report_type_fa
            
            return {
                'symbol': symbol,
                'report_type': report_type,
                'report_type_fa': report_type_fa,
            }
            
        except Exception as e:
            raise MHTMLParseError(
                f"Failed to parse filename '{filename}': {e}"
            ) from e
    
    def _extract_html(self, msg: Message) -> str:
        """
        Extract HTML content from MHTML message.
        
        Args:
            msg: Email message object
            
        Returns:
            HTML content as string
            
        Raises:
            MHTMLParseError: If HTML content not found
        """
        html_parts = []
        
        # Walk through all parts of the message
        for part in msg.walk():
            content_type = part.get_content_type()
            
            if content_type == 'text/html':
                payload = part.get_payload(decode=True)
                
                if payload:
                    # Decode with specified encoding
                    try:
                        html = payload.decode(self.encoding)
                        html_parts.append(html)
                    except UnicodeDecodeError:
                        # Try alternative encodings
                        for alt_encoding in ['utf-8', 'windows-1256', 'iso-8859-1']:
                            try:
                                html = payload.decode(alt_encoding)
                                html_parts.append(html)
                                logger.warning(
                                    f"Used alternative encoding: {alt_encoding}"
                                )
                                break
                            except UnicodeDecodeError:
                                continue
        
        if not html_parts:
            raise MHTMLParseError("No HTML content found in MHTML file")
        
        # Return the first (usually only) HTML part
        return html_parts[0]
    
    def _extract_tables(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        Extract all tables from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of table dictionaries with headers and rows
        """
        tables = []
        
        for idx, table_tag in enumerate(soup.find_all('table')):
            table_data = self._parse_table(table_tag, idx)
            if table_data:
                tables.append(table_data)
        
        return tables
    
    def _parse_table(self, table: Tag, index: int) -> Optional[Dict[str, Any]]:
        """
        Parse a single HTML table.
        
        Args:
            table: BeautifulSoup table tag
            index: Table index in document
            
        Returns:
            Dictionary containing table data or None if empty
        """
        try:
            rows = []
            headers = []
            
            # Extract headers from <thead> or first <tr>
            thead = table.find('thead')
            if thead:
                header_row = thead.find('tr')
                if header_row:
                    headers = [
                        th.get_text(strip=True) 
                        for th in header_row.find_all(['th', 'td'])
                    ]
            
            # If no thead, check first tr
            if not headers:
                first_tr = table.find('tr')
                if first_tr:
                    headers = [
                        th.get_text(strip=True) 
                        for th in first_tr.find_all(['th', 'td'])
                    ]
            
            # Extract data rows
            tbody = table.find('tbody') or table
            for tr in tbody.find_all('tr'):
                cells = [td.get_text(strip=True) for td in tr.find_all(['td', 'th'])]
                if cells:  # Skip empty rows
                    rows.append(cells)
            
            # Skip first row if it was used as headers
            if headers and rows and headers == rows[0]:
                rows = rows[1:]
            
            if not rows:
                return None
            
            return {
                'index': index,
                'headers': headers,
                'rows': rows,
                'row_count': len(rows),
                'column_count': len(headers) if headers else len(rows[0]) if rows else 0,
                'html': str(table),
            }
            
        except Exception as e:
            logger.warning(f"Error parsing table {index}: {e}")
            return None
    
    def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """
        Extract metadata from HTML (title, date, company info, etc.).
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dictionary of metadata
        """
        metadata = {}
        
        # Extract title
        title_tag = soup.find('title')
        if title_tag:
            metadata['title'] = title_tag.get_text(strip=True)
        
        # Extract meta tags
        for meta in soup.find_all('meta'):
            name = meta.get('name') or meta.get('property')
            content = meta.get('content')
            if name and content:
                metadata[name] = content
        
        # Look for date information
        date_patterns = ['تاریخ', 'date', 'Date']
        for pattern in date_patterns:
            elements = soup.find_all(text=lambda t: pattern in str(t))
            if elements:
                metadata['date_text'] = str(elements[0]).strip()
                break
        
        return metadata
    
    def parse_batch(
        self, 
        file_paths: List[str | Path],
        continue_on_error: bool = True
    ) -> Dict[str, Any]:
        """
        Parse multiple MHTML files in batch.
        
        Args:
            file_paths: List of file paths to parse
            continue_on_error: Continue processing if a file fails
            
        Returns:
            Dictionary containing:
                - results: List of successful parse results
                - errors: List of errors
                - summary: Statistics
        """
        results = []
        errors = []
        
        for file_path in file_paths:
            try:
                result = self.parse_file(file_path)
                results.append(result)
            except Exception as e:
                error_info = {
                    'file_path': str(file_path),
                    'error': str(e),
                    'timestamp': datetime.utcnow().isoformat(),
                }
                errors.append(error_info)
                logger.error(f"Failed to parse {file_path}: {e}")
                
                if not continue_on_error:
                    raise
        
        return {
            'results': results,
            'errors': errors,
            'summary': {
                'total_files': len(file_paths),
                'successful': len(results),
                'failed': len(errors),
                'success_rate': len(results) / len(file_paths) if file_paths else 0,
            }
        }


# Example usage
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Parse single file
    parser = MHTMLParser()
    
    # Example filename
    sample_file = "کاوه - ترازنامه - گزارش‌های مالی _ انیگما.mhtml"
    
    print(f"Parser ready for: {sample_file}")
    print("Supported report types:")
    for fa, en in parser._report_type_mapping.items():
        print(f"  - {fa} → {en}")
