# Georgia ER Visits Scraper

## Overview

This scraper extracts emergency department visit data for all Georgia counties from the GA OASIS (Online Analytical Statistical Information System) portal, organized by payor type (Medicare, Medicaid, Private Insurance, Self-Pay, Other).

**Source**: https://oasis.state.ga.us/dtt/er

**Data Coverage**: All 159 GA counties, 2017-2024, by payor type

## Current Status

⚠️ **PARTIALLY IMPLEMENTED** - See [Implementation Summary](../../../../GA_OASIS_SCRAPER_IMPLEMENTATION_SUMMARY.md)

The portal has Content Security Policy (CSP) that blocks direct API access. Selenium browser automation is implemented but needs refinement for element selection.

## Quick Start

### Option 1: Manual Export (Recommended for Immediate Needs)

1. Visit https://oasis.state.ga.us/dtt/er
2. Select your desired options:
   - **Measure**: Number of ER Visits
   - **Geography**: Select counties (use Ctrl+click for multiple)
   - **Time**: Select years (2017-2024)
   - **Payor**: Select payor type
   - Keep other filters at "All" defaults
3. Click "Get Data"
4. Click "Save Data" to export as Excel
5. Repeat for each payor type

### Option 2: Automated Scraping (Requires Setup)

**Prerequisites**:
```bash
pip install selenium webdriver-manager pandas openpyxl beautifulsoup4 requests
```

**Run the scraper**:
```bash
python .github/skills/er-visits-state-specific/ga/scripts/scrape_ga.py
```

**Note**: Selenium implementation needs refinement for element selection. See implementation summary for details.

## Output Structure

### Excel Workbook
`data/state_specific/georgia/ga_er_visits_by_payor.xlsx`

**Worksheets**:
1. Medicare - ER visits by Medicare payors
2. Medicaid - ER visits by Medicaid payors
3. Private Insurance - ER visits by private insurance
4. Self-Pay - ER visits by self-pay patients
5. Other - ER visits by other payors
6. Summary - Aggregated data across payors
7. Metadata - Extraction metadata and quality scores
8. Data_Dictionary - Variable descriptions

### Data Columns

Each payor worksheet includes:
- County - Georgia county name
- Year - Calendar year (2017-2024)
- ED_Visits - Total emergency department visits for this payor
- Age_0_17 - Visits for ages 0-17
- Age_18_64 - Visits for ages 18-64
- Age_65plus - Visits for ages 65+
- Male - Visits for males
- Female - Visits for females

## Payor Types

The GA OASIS portal categorizes payors as:
- **Medicare** - "Medicare payors"
- **Medicaid** - "Medicaid payors"
- **Private Insurance** - "Private Insurance"
- **Self-Pay** - "Self-Pay payors"
- **Other** - "All other payors" (includes Peachcare, Unknown, etc.)

## Portal Features

### Filters Available
- **Measure**: Number of ER Visits, Age-Adjusted Rates, etc.
- **Geography**: State, County, Public Health District
- **Time**: 2002-2024 (annual)
- **Age**: All Ages, age groups
- **Race**: All Races, racial categories
- **Ethnicity**: All Ethnicities, Hispanic/Non-Hispanic
- **Sex**: All Sexes, Male, Female
- **Payor**: All Payors, individual payor types
- **Cause**: All Causes, specific ICD-10 categories
- **SES Vulnerability**: All, specific SES levels

### Export Options
- **Save Data**: Export current query results as Excel
- **Save Query**: Save query parameters for later reuse
- **Print**: Print-friendly view

## Known Issues

### 1. CSP Blocking (403 Forbidden)
**Problem**: Direct API requests are blocked by Content Security Policy
**Workaround**: Use Selenium or manual export
**Status**: Documented, solution in progress

### 2. Element Selection
**Problem**: Selenium cannot locate "County" in dropdown
**Workaround**: Manual export or improved Selenium wait logic
**Status**: Needs WebDriverWait implementation

### 3. Rate Limiting
**Problem**: Portal may block aggressive scraping
**Workaround**: Add delays, limit concurrent requests
**Status**: Not implemented

## Development Notes

### API Structure (For Reference)
- **Endpoint**: `https://oasis.state.ga.us/dtt/ER/GetData`
- **Method**: POST
- **Request**: JSON payload with filters
- **Response**: JSON data table
- **Security**: Anti-CSRF token required

### Data Catalogs
- Payors: `https://oasis.state.ga.us/dtt/data/payor.json`
- Years: `https://oasis.state.ga.us/dtt/data/timeER.json`
- Counties: `https://oasis.state.ga.us/dtt/data/geographies.json`
- Measures: `https://oasis.state.ga.us/dtt/data/measureER.json`

## Support

### Portal Documentation
- **Quick Start Guide**: Available on portal
- **Definitions**: "Definitions" link on portal
- **Known Data Issues**: "IMPORTANT NOTICE" link on portal

### Contact
- **GA DPH OHIP**: ohip@dph.ga.gov
- **Portal Issues**: Use portal feedback form

## Alternative Data Sources

If GA OASIS is unavailable, consider:
1. **GA Hospital Association**: May have aggregate data
2. **HCUP**: AHRQ's Healthcare Cost and Utilization Project
3. **CMS**: Medicare/Medicaid claims data
4. **GA DPH**: Direct data request

## Changelog

### v1.0.0 (2026-04-27)
- Initial implementation
- Portal analysis completed
- County detection working
- Payor mapping implemented
- Selenium framework in place
- Output structure created
- CSP blocking identified
- Documentation completed

## License

This scraper is for research and educational purposes. Please respect the GA OASIS portal's terms of service and rate limits.
