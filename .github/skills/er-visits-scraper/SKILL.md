---
name: er-visits-scraper
description: 'Scrape emergency room visits data from AHRQ HCUP Fast Stats for GA, NC, AR, MS (2017-2025 quarterly). Use when: downloading ER data, scraping HCUP statistics, extracting state-level emergency department visits, collecting healthcare utilization data, building ER visits datasets.'
argument-hint: 'Optional: specify states (default: GA, NC, AR, MS)'
---

# Emergency Room Visits Data Scraper

## Purpose

Automates the extraction of quarterly emergency room visits data from AHRQ HCUP Fast Stats for Georgia, Arkansas, Mississippi, and North Carolina (2017-2025). Handles Excel file downloads, data parsing, and structured output generation.

## When to Use

- Scraping ER visits data from HCUP Fast Stats
- Downloading state-level emergency department utilization statistics
- Building datasets for healthcare analytics
- Extracting quarterly trends in ER visits
- Initial data collection before validation/cleaning

## Data Source

**Primary URL**: https://view.officeapps.live.com/op/view.aspx?src=https%3A%2F%2Fdatatools.ahrq.gov%2Fhcup-fast-stats%2Fwp-content%2Fuploads%2Fsites%2F3%2F2025%2F12%2FDownloadTable_StatePayerED_2025-12-04.xls

The data contains:
- **States**: Georgia (GA), North Carolina (NC), Arkansas (AR), Mississippi (MS)
- **Time Period**: Q1 2017 through Q4 2025
- **Metrics**: Emergency department visits by state, quarter, and payer
- **Format**: Excel (.xls) file accessible via Office Apps Live viewer

## Prerequisites

Before scraping, ensure these dependencies are installed:

```python
# Required packages
pandas>=2.0.0
openpyxl>=3.1.0
requests>=2.31.0
xlrd>=2.0.1
beautifulsoup4>=4.12.0
lxml>=4.9.0
```

Install via: `pip install pandas openpyxl requests xlrd beautifulsoup4 lxml`

## Scraping Procedure

### Step 1: Initialize Scraper

Use the [scraper script](./scripts/scrape_er_visits.py) to download and parse the data:

```python
python .github/skills/er-visits-scraper/scripts/scrape_er_visits.py
```

The script performs:
1. **Download**: Fetches the Excel file from AHRQ HCUP Fast Stats
2. **Parse**: Extracts data for target states (GA, NC, AR, MS)
3. **Filter**: Isolates quarterly data from Q1 2017 to Q4 2025
4. **Structure**: Organizes data with consistent column naming
5. **Output**: Saves to `data/raw/er_visits_raw.xlsx`

### Step 2: Verify Download

After running the scraper, check:
- File exists at `data/raw/er_visits_raw.xlsx`
- File size is > 0 bytes
- Excel file opens without errors

### Step 3: Inspect Initial Output

Review the scraped data structure:

```python
import pandas as pd
df = pd.read_excel('data/raw/er_visits_raw.xlsx')
print(df.info())
print(df.head())
```

Expected columns:
- `State`: GA, NC, AR, MS
- `Quarter`: Q1-Q4 format
- `Year`: 2017-2025
- `ER_Visits`: Number of emergency department visits
- `Payer_Type`: Primary payer category (if available)
- Additional metrics as present in source data

## Output Structure

### Raw Data File
**Location**: `data/raw/er_visits_raw.xlsx`

**Structure**:
- Each row represents one state-quarter-payer combination
- All available variables from source preserved
- No filtering or cleaning applied
- Metadata sheet with scrape timestamp and source URL

### Metadata Tracking

The scraper automatically creates a metadata file at `data/raw/scrape_metadata.json`:

```json
{
  "scrape_date": "2026-04-27T12:00:00",
  "source_url": "https://datatools.ahrq.gov/...",
  "states_requested": ["GA", "NC", "AR", "MS"],
  "date_range": {"start": "2017-Q1", "end": "2025-Q4"},
  "total_rows": 1440,
  "script_version": "1.0.0"
}
```

## Error Handling

The scraper handles common issues:

1. **Network failures**: Retries download up to 3 times with exponential backoff
2. **Invalid Excel format**: Attempts multiple parsing engines (openpyxl, xlrd, calamine)
3. **Missing states**: Logs warning but continues with available states
4. **Date parsing errors**: Uses fuzzy matching for quarter/year identification

## Integration with Validation

After scraping completes, automatically invoke the **er-visits-validator** skill:

```
Use /er-visits-validator to check the data quality
```

This triggers comprehensive validation including:
- Missing value detection
- Zero value analysis
- Data range verification
- State coverage confirmation
- Quarter completeness checking

## Customization Options

### Modify Target States

Edit the `STATES` variable in [scrape_er_visits.py](./scripts/scrape_er_visits.py):

```python
STATES = ['GA', 'NC', 'AR', 'MS']  # Modify as needed
```

### Adjust Date Range

Update the `START_YEAR` and `END_YEAR` constants:

```python
START_YEAR = 2017
END_YEAR = 2025
```

### Change Output Location

Modify the `OUTPUT_PATH` variable:

```python
OUTPUT_PATH = 'data/raw/er_visits_raw.xlsx'
```

## Troubleshooting

### Issue: Download Fails

**Symptoms**: Connection timeout, 404 error, SSL certificate error

**Solutions**:
1. Verify URL is accessible in browser
2. Check network connectivity
3. Try direct download URL extraction from Office Apps viewer
4. Use VPN if institutional access is required

### Issue: No Data for Target States

**Symptoms**: Empty DataFrame or missing states in output

**Solutions**:
1. Check state name variations (full name vs abbreviation)
2. Verify data source contains target states
3. Inspect raw Excel file manually for state column naming
4. Update state matching logic in scraper

### Issue: Excel Parsing Error

**Symptoms**: `BadZipFile`, `UnsupportedFormat`, parsing exceptions

**Solutions**:
1. Download file manually and inspect format (.xls vs .xlsx)
2. Try alternative parsing engine in pandas (`engine='xlrd'` or `engine='openpyxl'`)
3. Convert file to .xlsx using Excel or LibreOffice
4. Check for password protection on workbook

## Next Steps

After successful scraping:

1. **Validate**: Run `/er-visits-validator` to check data quality
2. **Clean**: Address any issues identified by validator
3. **Analyze**: Proceed with statistical analysis or visualization
4. **Document**: Record any data quality concerns in `data/documentation/`

## Script Reference

All scripts are located in [./scripts/](./scripts/) directory:

- **scrape_er_visits.py**: Main scraper (200-300 lines)
- **url_extractor.py**: Extract direct download URL from Office viewer
- **retry_handler.py**: Robust download with retries
- **excel_parser.py**: Multi-engine Excel parsing utilities

## Best Practices

1. **Run during off-peak hours**: Avoid overloading AHRQ servers
2. **Cache downloads**: Store raw Excel file to avoid repeated downloads
3. **Version control raw data**: Track changes in source data over time
4. **Document anomalies**: Note any unusual patterns immediately
5. **Validate before analysis**: Always run validator before using data

## Data Source Attribution

Data provided by:
**Agency for Healthcare Research and Quality (AHRQ)**
**HCUP Fast Stats**
**Healthcare Cost and Utilization Project (HCUP)**

Citation: HCUP Fast Stats. Healthcare Cost and Utilization Project (HCUP). Agency for Healthcare Research and Quality, Rockville, MD. www.hcup-us.ahrq.gov/faststats/landing.jsp
