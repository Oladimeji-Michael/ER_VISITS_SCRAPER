# Technology Stack

**Analysis Date:** 2026-04-27

## Languages

**Primary:**
- Python 3.8+ - Core data processing and web scraping

**Secondary:**
- N/A - No other programming languages detected

## Runtime

**Environment:**
- Python 3.8+ (confirmed in INSTALL.md)

**Package Manager:**
- pip - Package management
- Lockfile: Not present (uses requirements.txt)

## Frameworks

**Core:**
- N/A - Uses standard Python libraries for data processing

**Data Processing:**
- pandas 2.0.0+ - DataFrame manipulation and analysis
- openpyxl 3.1.0+ - Excel file reading/writing

**Web Scraping:**
- requests 2.31.0+ - HTTP requests to AHRQ HCUP
- beautifulsoup4 4.12.0+ - HTML parsing
- lxml 4.9.0+ - XML/HTML parsing backend

**Excel Support:**
- xlrd 2.0.1+ - Legacy Excel file reading

## Key Dependencies

**Critical:**
- pandas 2.0.0+ - Primary data manipulation framework
- requests 2.31.0+ - Web scraping for AHRQ HCUP data
- openpyxl 3.1.0+ - Excel export functionality
- beautifulsoup4 4.12.0+ - HTML parsing

**Infrastructure:**
- lxml 4.9.0+ - Fast XML/HTML parsing backend
- xlrd 2.0.1+ - Excel file format support

## Configuration

**Environment:**
- No environment variables required
- Configuration stored in JSON files:
  - `.github/skills/er-visits-validator/scripts/config.json`

**Build:**
- No build configuration detected
- Direct execution via Python interpreter

## Platform Requirements

**Development:**
- Python 3.8+
- pip package manager
- Internet connection (for data scraping)

**Production:**
- Python 3.8+ runtime
- No additional runtime requirements
- Works on Windows, macOS, or Linux

---

*Stack analysis: 2026-04-27*