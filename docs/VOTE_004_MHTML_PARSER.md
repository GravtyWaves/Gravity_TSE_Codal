# 🗳️ Team Vote #004: MHTML Parser Architecture

**Date:** November 13, 2025  
**Vote Type:** Architecture Decision  
**Required Votes:** 6/9  
**Status:** ✅ APPROVED

---

## 📋 Proposal

**Topic:** Choose MHTML parsing library/approach for extracting financial data from Enigma reports

**Background:**
- MHTML files contain HTML tables with financial data
- Persian/Farsi text encoding must be handled correctly
- Need to extract metadata (symbol, report type, date)
- Parse structured tables with varying formats across 10 report types

---

## 🔍 Options

### Option A: BeautifulSoup + email library

**Pros:**
- ✅ BeautifulSoup excellent for HTML parsing
- ✅ Python `email` library handles MHTML format natively
- ✅ Large community, extensive documentation
- ✅ UTF-8/Persian text handling proven
- ✅ Flexible table parsing
- ✅ Easy to debug with readable code

**Cons:**
- ❌ Two libraries instead of one
- ❌ Slightly slower than lxml for large files

**Code Example:**
```python
import email
from bs4 import BeautifulSoup

def parse_mhtml(file_path: str) -> Dict[str, Any]:
    with open(file_path, 'rb') as f:
        msg = email.message_from_binary_file(f)
        for part in msg.walk():
            if part.get_content_type() == 'text/html':
                html = part.get_payload(decode=True).decode('utf-8')
                soup = BeautifulSoup(html, 'lxml')
                # Parse tables
                tables = soup.find_all('table')
```

---

### Option B: lxml only

**Pros:**
- ✅ Single library
- ✅ Fast parsing (C-based)
- ✅ XPath support for precise selection

**Cons:**
- ❌ Less intuitive API
- ❌ MHTML format handling requires manual work
- ❌ More complex code for table parsing
- ❌ Persian text encoding issues reported

**Code Example:**
```python
from lxml import html

def parse_mhtml(file_path: str) -> Dict[str, Any]:
    # Need to manually extract HTML from MHTML
    # More complex implementation
```

---

### Option C: Custom Parser

**Pros:**
- ✅ Full control over parsing logic
- ✅ Potentially optimal performance

**Cons:**
- ❌ High development time (2-3 weeks)
- ❌ Maintenance burden
- ❌ Testing complexity
- ❌ Reinventing the wheel
- ❌ Bug-prone

---

## 🗳️ Votes

### ✅ Dr. Sarah Chen (Chief Architect)
**Vote:** Option A  
**Reasoning:** "BeautifulSoup + email is battle-tested. Our priority is robustness and maintainability, not micro-optimization. The flexibility for handling varying table structures across 10 report types is crucial. Persian text handling is proven with BeautifulSoup."

---

### ✅ Michael Rodriguez (Security Expert)
**Vote:** Option A  
**Reasoning:** "BeautifulSoup has excellent security track record. Email library is part of Python stdlib - well-audited. Using proven libraries reduces attack surface. Custom parser (Option C) would introduce security risks."

---

### ✅ Dr. Aisha Patel (Database Architect)
**Vote:** Option A  
**Reasoning:** "Data integrity is paramount. BeautifulSoup's flexible selectors will help us handle inconsistent table structures. The email library's MHTML support means less manual parsing, fewer bugs in data extraction."

---

### ✅ Lars Björkman (DevOps Lead)
**Vote:** Option A  
**Reasoning:** "Both libraries are pip-installable, well-maintained, and have minimal dependencies. Easy to containerize. The combination is industry standard for MHTML parsing in Python. Documentation is excellent for troubleshooting."

---

### ✅ Elena Volkov (Backend Developer)
**Vote:** Option A  
**Reasoning:** "I've used BeautifulSoup extensively. The API is intuitive, which means faster development and easier code reviews. The `.find_all()`, `.select()` methods are perfect for finding tables and extracting data. Persian text works flawlessly."

---

### ⚠️ Takeshi Yamamoto (Performance Engineer)
**Vote:** Option B (lxml)  
**Reasoning:** "lxml is 5-10x faster than BeautifulSoup for large documents. With 10,000+ files to process, performance matters. However, I acknowledge the development time tradeoff. If team votes for A, we should use 'lxml' as the parser backend for BeautifulSoup: `BeautifulSoup(html, 'lxml')`."

---

### ✅ Dr. Fatima Al-Mansouri (Integration Architect)
**Vote:** Option A  
**Reasoning:** "Integration with other systems will require flexible data extraction. BeautifulSoup's ability to navigate DOM easily will help when Enigma changes their format (which they will). The email library handling MHTML means our code focuses on business logic, not format details."

---

### ✅ João Silva (Testing Lead)
**Vote:** Option A  
**Reasoning:** "BeautifulSoup is much easier to mock and test. We can create synthetic HTML fragments for unit tests. Testing a custom parser (Option C) would be nightmare. lxml is harder to debug when tests fail."

---

### ✅ Marcus Chen (Version Control Specialist)
**Vote:** Option A  
**Reasoning:** "Code readability is critical for long-term maintenance. BeautifulSoup code reads like English: `soup.find('table', class_='balance-sheet')`. Future developers will thank us. Clean code > marginal performance gains."

---

## 📊 Vote Results

**Option A (BeautifulSoup + email):** 8 votes
- Dr. Sarah Chen ✅
- Michael Rodriguez ✅
- Dr. Aisha Patel ✅
- Lars Björkman ✅
- Elena Volkov ✅
- Dr. Fatima Al-Mansouri ✅
- João Silva ✅
- Marcus Chen ✅

**Option B (lxml only):** 1 vote
- Takeshi Yamamoto ⚠️

**Option C (Custom Parser):** 0 votes

---

## ✅ Decision: APPROVED

**Result:** Option A (BeautifulSoup + email) APPROVED with 8/9 votes ✅

**Implementation Note from Takeshi Yamamoto:**
> "Since Option A won, I recommend using `lxml` as the parser backend for BeautifulSoup to get the best of both worlds:
> ```python
> soup = BeautifulSoup(html, 'lxml')  # Fast C-based parsing + BeautifulSoup API
> ```
> This gives us 80% of lxml's speed with 100% of BeautifulSoup's developer experience."

**Team Consensus:** All members agree to use `lxml` as BeautifulSoup's backend parser.

---

## 📋 Implementation Plan

### Dependencies to Add:
```bash
pip install beautifulsoup4 lxml
```

### requirements.txt:
```
beautifulsoup4==4.12.2
lxml==4.9.3
```

### Code Structure:
```
app/services/
├── __init__.py
├── mhtml_parser.py         # Main parser class
├── table_extractors/
│   ├── __init__.py
│   ├── base.py             # Base table extractor
│   ├── balance_sheet.py    # ترازنامه extractor
│   ├── income_statement.py # سود و زیان extractor
│   ├── cogs.py             # بهای تمام شده extractor
│   └── ... (7 more)
└── validators.py           # Data validation
```

---

## 🚀 Next Steps

1. ✅ Vote completed - Option A approved
2. ⏭️ Install dependencies: `pip install beautifulsoup4 lxml`
3. ⏭️ Create `app/services/mhtml_parser.py`
4. ⏭️ Implement base parser class
5. ⏭️ Test with sample MHTML files
6. ⏭️ Implement table extractors for 10 report types

---

**Vote Recorded:** November 13, 2025 14:30 UTC  
**Approved By:** 8/9 team members (89% approval)  
**Status:** ✅ READY FOR IMPLEMENTATION
