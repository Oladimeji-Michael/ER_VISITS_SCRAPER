# Emergency Room Visits Data Extraction & Analysis Pipeline

📊 **Comprehensive data extraction, validation, and analysis pipeline for emergency department visits across four states**

## Overview

This repository contains a complete data pipeline for obtaining, validating, and analyzing emergency department (ED) visit data from multiple sources. The primary focus is on four states: **Arkansas (AR)**, **Georgia (GA)**, **Mississippi (MS)**, and **North Carolina (NC)**, covering the period from 2017 through 2024.

### Project Purpose

This project was developed to support healthcare utilization research by:
- Extracting ED visit data from AHRQ HCUP Fast Stats (state-level, quarterly data)
- Supplementing with state-specific county-level data where available
- Ensuring data quality through comprehensive validation
- Providing clean, analysis-ready datasets
- Maintaining complete data provenance and methodology documentation

### Key Features

✅ **Multi-Source Data Extraction**: AHRQ HCUP + State-specific portals  
✅ **Comprehensive Validation**: 15+ automated data quality checks  
✅ **Zero Hallucination Policy**: Never estimates or fabricates values  
✅ **County-Level Granularity**: Available for NC (100 counties) and GA (159 counties)  
✅ **Complete Audit Trail**: Full documentation of all data transformations  
✅ **Analysis-Ready Output**: Clean Excel workbooks with metadata and data dictionaries

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Oladimeji-Michael/ER_VISITS_SCRAPER.git
cd ER_VISITS_SCRAPER

# Install dependencies
pip install -r requirements.txt
```

**Required packages**: pandas, openpyxl, requests, beautifulsoup4, lxml, selenium, webdriver-manager

### Option 1: HCUP State-Level Data (Recommended for Multi-State Analysis)

Extract quarterly ED visit data for all four states from AHRQ HCUP Fast Stats:

```bash
cd .github/skills/er-visits-scraper/scripts
python scrape_er_visits.py
```

**Output**: `data/raw/er_visits_raw.xlsx`  
**Contains**: State-level quarterly ED visits (2017-2024) by diagnosis, payer, age group

### Option 2: State-Specific County-Level Data

#### North Carolina (100 Counties)

**Fully Automated Extraction**:
```bash
cd .github/skills/er-visits-state-specific/nc/scripts
python scrape_nc_AUTOMATED.py
```

**Output**: `data/state_specific/north_carolina/nc_er_visits_counties.xlsx`  
**Contains**: All 100 NC counties, multiple years, validated data

#### Georgia (159 Counties)

**Automated Multi-Payor Extraction**:
```bash
cd .github/skills/er-visits-state-specific/ga/scripts
python scrape_ga_tableau_export.py
```

**Output**: `data/state_specific/georgia/ga_er_visits_by_payor.xlsx`  
**Contains**: All 159 GA counties, organized by 5 payor types in separate sheets

### Option 3: Data Validation & Cleaning

After extracting data, validate and clean it:

```bash
cd .github/skills/er-visits-validator/scripts
python validate_er_data.py
```

**Output**: `data/cleaned/er_visits_cleaned.xlsx`  
**Includes**: Validation report, quality scores, audit trail
- Create validation report with quality score

#### 3. State-Specific Fallback (Optional)
```
/er-visits-state-specific
```

Use when:
- HCUP data incomplete for a state
- Need county-level detail (HCUP is state-level only)
- Require payor-specific breakdowns

Available state-specific scrapers:
- **North Carolina**: All 100 counties, annual trends
- **Georgia**: All 159 counties, organized by payor type
- **Arkansas**: *Pending specification*
- **Mississippi**: *Pending specification*

This will:
- Scrape data from state-specific portals
- Extract county-level ER visit data
- Save state-specific workbooks with metadata

## Skills Architecture

### Skill 1: `er-visits-scraper`

**Purpose**: Automate extraction of ER visits data from AHRQ HCUP

**Key Components**:
- `scrape_er_visits.py`: Main scraper (300 lines)
- Robust download with retry logic
- Multi-engine Excel parsing (openpyxl, xlrd)
- Intelligent column detection
- Automatic data structuring

**Output**:
- `data/raw/er_visits_raw.xlsx`: Raw scraped data
- `data/raw/scrape_metadata.json`: Metadata and provenance

### Skill 2: `er-visits-validator`

**Purpose**: Comprehensive validation and cleaning with zero tolerance for data fabrication

**Key Components**:
- `validate_er_data.py`: Main validator (500+ lines)
- `config.json`: Validation parameters
- Interactive issue resolution
- Automated re-scraping for missing values
- Complete audit trail

**Validation Checks** (15 total):
1. Missing values (null, NaN, empty, placeholders)
2. Suspicious zero values
3. State coverage verification
4. Quarter completeness
5. Year range validation
6. Statistical outlier detection
7. Negative value detection
8. Duplicate row identification
9. Data type validation
10. String consistency checks
11. Temporal consistency
12. Cross-state comparisons
13. Seasonal pattern analysis
14. Payer type completeness
15. Metadata alignment

**Output**:
- `data/cleaned/er_visits_cleaned.xlsx`: Validated dataset
- `data/reports/validation_report_[timestamp].md`: Human-readable report
- `data/logs/validation_log_[timestamp].json`: Detailed action log

### 3. North Carolina County-Level Automation

**Script**: [`.github/skills/er-visits-state-specific/nc/scripts/scrape_nc_AUTOMATED.py`](.github/skills/er-visits-state-specific/nc/scripts/scrape_nc_AUTOMATED.py)

**Purpose**: Fully automated Tableau dashboard extraction for all 100 NC counties

**Automation Features**:
- **Cookie Dismissal**: 15+ selector strategies to handle cookie banners
- **County Selection**: 4 fallback methods to select all 100 counties
  - Individual checkbox clicking with scroll
  - JavaScript bulk selection (`querySelectorAll`)
  - Dropdown element handling
  - County name-based element clicking
- **Data Extraction**: 6 methods with automatic fallback
  - Tableau JavaScript API (`getUnderlyingDataAsync()`)
  - HTML table extraction (`pd.read_html`)
  - Context menu download (right-click → Data)
  - DOM scraping (visible elements)
  - Tableau toolbar download button
  - Network log inspection

**Data Source**: NC DETECT Annual ED Visit Trends (https://ncdetect.org/annual-ed-visit-trends/)

**Output**: `data/state_specific/north_carolina/nc_er_visits_counties.xlsx`

### 4. Georgia Multi-Payor Automation

**Script**: [`.github/skills/er-visits-state-specific/ga/scripts/scrape_ga_tableau_export.py`](.github/skills/er-visits-state-specific/ga/scripts/scrape_ga_tableau_export.py)

**Purpose**: Extract all 159 GA counties across 5 payor types from Tableau dashboard

**Automation Features**:
- Iterates through 5 payor types sequentially
- Extracts all 159 GA counties per payor
- Cookie banner handling
- Tableau iframe switching
- Separate Excel sheet per payor type

**Data Source**: GA OASIS Emergency Room Data Tool (https://oasis.state.ga.us/dtt/er)

**Output**: `data/state_specific/georgia/ga_er_visits_by_payor.xlsx` (multi-sheet workbook)

**When to Use State-Specific Scripts**:
- HCUP data unavailable or incomplete for a state
- Need county-level granularity (HCUP is state-level)
- Require payor-specific breakdowns (like GA)
- State-specific variables not in HCUP

## Data Sources

**Primary Source**: AHRQ HCUP Fast Stats
- **URL**: https://datatools.ahrq.gov/hcup-fast-stats/
- **Dataset**: State-Payer Emergency Department Visits
- **Coverage**: 2017-2024* (quarterly)
- **States**: GA, NC, AR, MS
- **Data Availability Note**: *As of April 2024, only Georgia has 2024 data. North Carolina, Mississippi, and Arkansas show data through 2023 only.

**State-Specific County-Level Sources**:
- **North Carolina**: NC DETECT Annual ED Visit Trends
  - **URL**: https://ncdetect.org/annual-ed-visit-trends/
  - **Coverage**: All 100 NC counties, county-level trends
  - **Format**: Tableau Public dashboard (fully automated extraction)
  - **Script**: `scrape_nc_AUTOMATED.py` (850+ lines, 6 extraction methods)
- **Georgia**: GA OASIS Emergency Room Data Tool
  - **URL**: https://oasis.state.ga.us/dtt/er
  - **Coverage**: All 159 GA counties, 5 payor types (2017-2024)
  - **Format**: Tableau Public dashboard (multi-payor automation)
  - **Script**: `scrape_ga_tableau_export.py` (950+ lines, payor iteration)
- **Arkansas**: *Awaiting portal specifications*
- **Mississippi**: *Awaiting portal specifications*

## Directory Structure

```
ER_VISITS_SCRAPER/
├── .github/
│   └── skills/
│       ├── er-visits-scraper/
│       │   ├── SKILL.md               # Scraper skill documentation
│       │   └── scripts/
│       │       └── scrape_er_visits.py
│       ├── er-visits-validator/
│       │   ├── SKILL.md               # Validator skill documentation
│       │   └── scripts/
│       │       ├── validate_er_data.py
│       │       └── config.json
│       └── er-visits-state-specific/
│           ├── SKILL.md               # State-specific documentation
│           ├── nc/                    # North Carolina sub-skill
│           │   ├── SKILL.md
│           │   ├── SKILL_AUTOMATED.md
│           │   ├── README.md
│           │   └── scripts/
│           │       └── scrape_nc_AUTOMATED.py  # 850+ lines, full automation
│           └── ga/                    # Georgia sub-skill
│               ├── SKILL.md
│               ├── README.md
│               └── scripts/
│                   └── scrape_ga_tableau_export.py  # 950+ lines, multi-payor
├── data/
│   ├── raw/                           # HCUP scraped data (immutable)
│   ├── cleaned/                       # Validated and corrected data
│   ├── state_specific/                # State-specific county-level data
│   │   ├── north_carolina/            # NC county-level data
│   │   └── georgia/                   # GA payor-based data
│   ├── reports/                       # Validation reports
│   ├── logs/                          # Audit trails
│   └── documentation/                 # Data dictionaries, known issues
├── README.md                           # This file
├── INSTALL.md                          # Detailed installation guide
├── DATA_DICTIONARY.md                  # Variable definitions
├── METHODOLOGY.md                      # Research methodology narrative
└── requirements.txt                    # Python dependencies
```

## Core Principles

### 🚫 ZERO TOLERANCE FOR HALLUCINATION

1. **Never Infer Values**: If data is missing, flag it — don't estimate
2. **Only Real Data**: Values come from source or explicit user input
3. **User Confirmation**: All corrections require approval
4. **Complete Audit Trail**: Every change documented
5. **Preserve Originals**: Raw data never modified

## Validation Workflow

### Step 1: Automatic Detection

The validator scans for:
- Missing values (null, empty, placeholders)
- Suspicious zeros (context-based analysis)
- Statistical outliers (state-specific distributions)
- Duplicate records
- Invalid values (negatives, type errors)

### Step 2: Interactive Resolution

For each critical issue, the validator presents:

```
╔══════════════════════════════════════════════════════════╗
║  ISSUE #1: Missing Value                                 ║
╚══════════════════════════════════════════════════════════╝

Location: Georgia, Q2 2019, ER_Visits
Current Value: NULL

Proposed Solutions:
  [1] Re-scrape this specific data point from source
  [2] Mark as "Data Not Available" and document
  [3] Skip this issue for now
  [4] Manual entry (I will provide the correct value)

Your choice (1-4): _
```

### Step 3: Auto-Correction

Based on user selection:
- **Option 1**: Targeted re-scraping from AHRQ source
- **Option 2**: Flag as officially missing (no fabrication)
- **Option 3**: Defer for later manual review
- **Option 4**: User provides verified value with source citation

### Step 4: Quality Scoring

Data quality score (0-100) calculated:
```
Score = 100 - (
  Missing_Values × 5 +
  Suspicious_Zeros × 3 +
  Outliers × 1 +
  Duplicates × 10 +
  Type_Errors × 7
)
```

**Thresholds**:
- **90-100**: Excellent — Ready for analysis
- **75-89**: Good — Minor issues resolved
- **50-74**: Fair — Significant cleaning performed
- **<50**: Poor — Major data quality concerns

## Example Usage

### Complete Pipeline

```bash
# Step 1: Extract state-level data from HCUP
python .github/skills/er-visits-scraper/scripts/scrape_er_visits.py
# Output: data/raw/er_visits_raw.xlsx (12,175 records)

# Step 2: Extract county-level data for North Carolina
python .github/skills/er-visits-state-specific/nc/scripts/scrape_nc_AUTOMATED.py
# Output: data/state_specific/north_carolina/nc_er_visits_counties.xlsx

# Step 3: Extract county-level data for Georgia
python .github/skills/er-visits-state-specific/ga/scripts/scrape_ga_tableau_export.py
# Output: data/state_specific/georgia/ga_er_visits_by_payor.xlsx (multi-sheet)

# Step 4: Validate all extracted data
python .github/skills/er-visits-validator/scripts/validate_er_data.py
# Output: data/cleaned/er_visits_cleaned.xlsx + validation reports
```

### Individual Extractions

```bash
# HCUP state-level only
python .github/skills/er-visits-scraper/scripts/scrape_er_visits.py

# NC county-level only (100 counties, fully automated)
python .github/skills/er-visits-state-specific/nc/scripts/scrape_nc_AUTOMATED.py

# GA county-level only (159 counties, 5 payors)
python .github/skills/er-visits-state-specific/ga/scripts/scrape_ga_tableau_export.py

# Validate only
python .github/skills/er-visits-validator/scripts/validate_er_data.py
```

## Customization

### Modify Target States

Edit `STATES` in `scrape_er_visits.py`:
```python
STATES = ['GA', 'NC', 'AR', 'MS', 'FL', 'SC']  # Add more states
```

### Adjust Validation Thresholds

Edit `.github/skills/er-visits-validator/scripts/config.json`:
```json
{
  "outlier_threshold": 3.5,
  "zero_suspicion_level": "medium",
  "min_quality_score": 70
}
```

### Change Date Range

Update constants in `scrape_er_visits.py`:
```python
START_YEAR = 2015
END_YEAR = 2026
```

## Output Files

### Raw Data
**File**: `data/raw/er_visits_raw.xlsx`

**Sheets**:
- `ER_Visits_Raw`: Scraped data
- `Scrape_Metadata`: Provenance information

### Cleaned Data
**File**: `data/cleaned/er_visits_cleaned.xlsx`

**Sheets**:
- `Cleaned_Data`: Validated data with quality flags
- `Audit_Trail`: All modifications made
- `Metadata`: Validation summary

### Reports
**File**: `data/reports/validation_report_[timestamp].md`

Contains:
- Executive summary
- Issues found by category
- Resolutions applied
- Data quality score
- Recommendations

## Troubleshooting

### Download Fails

**Issue**: Connection timeout, 404 error

**Solutions**:
1. Verify URL accessibility in browser
2. Check network connectivity
3. Try VPN if institutional access required

### Missing Data for States

**Issue**: Target states not found in output

**Solutions**:
1. Manually inspect source Excel file
2. Check state name variations (full vs abbreviation)
3. Update state matching logic in scraper

### Too Many Validation Errors

**Issue**: Validator finds excessive false positives

**Solutions**:
1. Adjust sensitivity in `config.json`
2. Review expected ranges for each state
3. Use batch actions to resolve similar issues

## Best Practices

1. ✅ **Always validate immediately after scraping**
2. ✅ **Review validation report before using data**
3. ✅ **Document all manual corrections with sources**
4. ✅ **Keep raw data immutable — never overwrite**
5. ✅ **Version cleaned data with timestamps**
6. ✅ **Share validation reports with team**
7. ✅ **Re-scrape rather than estimate missing values**

## Data Quality Metrics

After validation, you'll receive metrics including:

- **Completeness**: % of expected data points present
- **Accuracy**: Validation against expected ranges
- **Consistency**: Temporal and cross-state patterns
- **Timeliness**: Data freshness from source
- **Overall Quality Score**: 0-100 composite metric

## License & Attribution

**Data Source**: Agency for Healthcare Research and Quality (AHRQ)
**Dataset**: HCUP Fast Stats - State Payer Emergency Department Visits
**Website**: https://www.hcup-us.ahrq.gov/faststats/

**Citation**:
> HCUP Fast Stats. Healthcare Cost and Utilization Project (HCUP). 
> Agency for Healthcare Research and Quality, Rockville, MD. 
> www.hcup-us.ahrq.gov/faststats/landing.jsp

## Support

For issues or questions:
1. Review skill documentation in `.github/skills/*/SKILL.md`
2. Check validation reports for specific data quality issues
3. Consult logs in `data/logs/` for detailed execution traces

## Research Use

This pipeline was developed to support healthcare utilization research requiring:
- Multi-state emergency department visit data
- Quarterly temporal trends (2017-2024)
- County-level geographic detail (NC, GA)
- Payor-type breakdowns (GA)
- High data quality standards (zero hallucination, complete provenance)

**Methodology**: All data extraction uses validated web scraping with complete audit trails. No values are inferred, estimated, or fabricated. Missing data is explicitly flagged rather than imputed.

For detailed methodology narrative suitable for research papers, see [`METHODOLOGY.md`](METHODOLOGY.md).

## Version History

- **v1.0.0** (April 2024): Initial release
  - HCUP state-level scraping (12,175 records)
  - 15 validation checks with interactive resolution
  - Complete audit trail and provenance tracking
- **v1.1.0** (April 2024): State-specific additions
  - North Carolina county-level automation (100 counties, 6 extraction methods)
  - Georgia multi-payor automation (159 counties, 5 payors)
  - Enhanced Tableau dashboard extraction capabilities

---

**Data Source**: AHRQ Healthcare Cost and Utilization Project (HCUP) Fast Stats  
**Zero Hallucination Guarantee**: All values directly extracted from source—no inference, estimation, or fabrication ✓
