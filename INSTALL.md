# Installation Instructions

## System Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows, macOS, or Linux
- **Disk Space**: ~100 MB for data and dependencies
- **Internet**: Required for data scraping

## Quick Installation

### 1. Install Python Dependencies

Open a terminal/command prompt and run:

```bash
pip install pandas openpyxl requests xlrd beautifulsoup4 lxml
```

### 2. Verify Installation

```bash
python -c "import pandas, openpyxl, requests, xlrd, bs4, lxml; print('All dependencies installed successfully!')"
```

## Detailed Installation Steps

### Windows

1. **Open PowerShell**:
   - Press `Win + X`
   - Select "Windows PowerShell" or "Terminal"

2. **Install dependencies**:
   ```powershell
   pip install pandas openpyxl requests xlrd beautifulsoup4 lxml
   ```

3. **Verify installation**:
   ```powershell
   python -c "import pandas; print(f'Pandas version: {pandas.__version__}')"
   ```

### macOS/Linux

1. **Open Terminal**

2. **Ensure pip is up to date**:
   ```bash
   pip install --upgrade pip
   ```

3. **Install dependencies**:
   ```bash
   pip install pandas openpyxl requests xlrd beautifulsoup4 lxml
   ```

## Package Details

| Package | Version | Purpose |
|---------|---------|---------|
| pandas | ≥2.0.0 | Data manipulation and analysis |
| openpyxl | ≥3.1.0 | Excel file reading/writing (.xlsx) |
| xlrd | ≥2.0.1 | Excel file reading (.xls) |
| requests | ≥2.31.0 | HTTP requests for downloading data |
| beautifulsoup4 | ≥4.12.0 | HTML parsing (if needed) |
| lxml | ≥4.9.0 | XML/HTML parsing engine |

## Troubleshooting Installation

### Error: "pip not found"

**Solution**: Install pip first
```bash
python -m ensurepip --upgrade
```

### Error: "Permission denied"

**Solution**: Use user installation
```bash
pip install --user pandas openpyxl requests xlrd beautifulsoup4 lxml
```

### Error: "Microsoft Visual C++ required"

**Windows only**: Install Visual C++ Build Tools
- Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
- Or use pre-built wheels: `pip install --only-binary :all: pandas`

### Error: Import failures after installation

**Solution**: Check Python version
```bash
python --version  # Should be 3.8 or higher
```

## Virtual Environment (Recommended)

For isolated installation:

### Create Virtual Environment

**Windows**:
```powershell
python -m venv er_visits_env
.\er_visits_env\Scripts\activate
```

**macOS/Linux**:
```bash
python3 -m venv er_visits_env
source er_visits_env/bin/activate
```

### Install Packages in Virtual Environment

```bash
pip install pandas openpyxl requests xlrd beautifulsoup4 lxml
```

### Deactivate When Done

```bash
deactivate
```

## Verification Tests

After installation, run these tests:

### Test 1: Import All Packages
```python
import pandas as pd
import openpyxl
import requests
import xlrd
import bs4
import lxml
print("✓ All packages imported successfully")
```

### Test 2: Create Sample DataFrame
```python
import pandas as pd
df = pd.DataFrame({'State': ['GA', 'NC'], 'Visits': [100000, 120000]})
print(df)
print("✓ Pandas working correctly")
```

### Test 3: Test Excel Writing
```python
import pandas as pd
df = pd.DataFrame({'test': [1, 2, 3]})
df.to_excel('test.xlsx', index=False)
print("✓ Excel writing working")
```

### Test 4: Test HTTP Requests
```python
import requests
response = requests.get('https://www.example.com')
print(f"✓ HTTP requests working (status: {response.status_code})")
```

## Ready to Use

Once all dependencies are installed, you can use the Claude skills:

```
/er-visits-scraper     # To scrape data
/er-visits-validator   # To validate data
```

Or run scripts directly:

```bash
python .github/skills/er-visits-scraper/scripts/scrape_er_visits.py
python .github/skills/er-visits-validator/scripts/validate_er_data.py
```
