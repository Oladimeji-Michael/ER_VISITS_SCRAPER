# Codebase Structure

**Analysis Date:** 2026-04-27

## Directory Layout

```
ER_VISITS_SCRAPER/
├── .github/
│   └── skills/
│       ├── er-visits-scraper/
│       │   ├── SKILL.md               # Scraper skill documentation
│       │   └── scripts/
│       │       └── scrape_er_visits.py  # Main scraper (498 lines)
│       └── er-visits-validator/
│           ├── SKILL.md               # Validator skill documentation
│           └── scripts/
│               ├── validate_er_data.py  # Main validator (572 lines)
│               └── config.json         # Validation parameters
├── .planning/
│   └── codebase/                      # Analysis documents (this file)
├── data/
│   ├── raw/                          # Original scraped data (immutable)
│   │   ├── er_visits_raw.xlsx         # Raw scraped Excel file
│   │   └── scrape_metadata.json      # Download metadata and provenance
│   ├── cleaned/                      # Validated and corrected data
│   │   └── er_visits_cleaned.xlsx     # Cleaned dataset with audit trail
│   ├── reports/                       # Validation reports and documentation
│   │   └── validation_report_[timestamp].md
│   ├── logs/                         # Execution logs and audit trails
│   │   └── validation_log_[timestamp].json
│   └── documentation/                 # Data dictionaries, known issues
│       └── DATA_DICTIONARY.md         # Variable definitions and documentation
├── README.md                         # Main project documentation
├── DATA_DICTIONARY.md                # Variable definitions
├── INSTALL.md                        # Installation guide
├── PROJECT_SUMMARY.md                # Project overview
├── QUICKSTART.md                     # Quick start guide
├── WORKFLOW.md                       # Workflow documentation
└── requirements.txt                  # Python dependencies
```

## Directory Purposes

**.github/skills/:**
- Purpose: Claude AI skill definitions and implementations
- Contains: Two skills (scraper and validator) with their own subdirectories
- Key files: SKILL.md (documentation), scripts/ (implementation)

**.planning/codebase/:**
- Purpose: Analysis and planning documents
- Contains: Architecture and structure documentation
- Key files: ARCHITECTURE.md, STRUCTURE.md

**data/:**
- Purpose: All data outputs and related files
- Contains: Raw data, cleaned data, reports, logs, documentation
- Key directories: raw/, cleaned/, reports/, logs/, documentation/

**Project root:**
- Purpose: Main project documentation and configuration
- Contains: README, data dictionary, installation guide, dependencies

## Key File Locations

**Entry Points:**
- `.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`: Main scraper
- `.github/skills/er-visits-validator/scripts/validate_er_data.py`: Main validator
- `README.md`: Comprehensive project documentation
- `requirements.txt`: Python dependencies

**Configuration:**
- `.github/skills/er-visits-validator/scripts/config.json`: Validation thresholds and parameters
- `.github/skills/*/SKILL.md`: Skill documentation and usage instructions

**Core Logic:**
- `.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`: Download, parse, filter data
- `.github/skills/er-visits-validator/scripts/validate_er_data.py`: 15 validation checks, interactive resolution

**Data Outputs:**
- `data/raw/er_visits_raw.xlsx`: Raw scraped data
- `data/cleaned/er_visits_cleaned.xlsx`: Validated dataset
- `data/reports/`: Human-readable validation reports
- `data/logs/`: Detailed JSON audit trails

**Documentation:**
- `DATA_DICTIONARY.md`: Variable definitions and expected ranges
- `INSTALL.md`: Installation and setup instructions
- `QUICKSTART.md`: Quick start guide for new users
- `WORKFLOW.md`: Detailed workflow documentation

## Naming Conventions

**Files:**
- Scripts: snake_case (e.g., `scrape_er_visits.py`, `validate_er_data.py`)
- Config files: lowercase with underscores (e.g., `config.json`)
- Data files: descriptive names with clear purpose (e.g., `er_visits_raw.xlsx`)
- Reports: prefixed with type and timestamp (e.g., `validation_report_2026-04-27_12-00-00.md`)

**Variables:**
- Constants: UPPER_SNAKE_CASE (e.g., `STATES`, `MAX_RETRIES`)
- Functions: snake_case (e.g., `download_excel_file`, `check_missing_values`)
- Classes: PascalCase (e.g., `DataIssue`)
- Instances: camelCase (e.g., `issuesFound`, `actionsTaken`)

**Directories:**
- Lowercase with underscores (e.g., `data/raw`, `data/cleaned`)
- Purpose clear from name (e.g., `data/reports` for output reports)
- Nested structure reflects workflow (e.g., `data/raw` → `data/cleaned`)

**Columns:**
- Excel data: UPPER_SNAKE_CASE (e.g., `ER_Visits`, `State`)
- Generated columns: descriptive names (e.g., `Quality_Score`, `Audit_Flag`)

## Where to Add New Code

**New Validation Check:**
- Primary code: Add function to `validate_er_data.py` following existing pattern
- Register check: Update `validation_checks` in `config.json`
- Tests: Run validator on sample data with known issues

**New Data Source:**
- Primary code: Add new scraper script in appropriate skill directory
- Update constants: Define target states, date range, URLs
- Integration: Update main README with new usage instructions

**New Output Format:**
- Primary code: Modify output generation in appropriate script
- Directory: Add to appropriate subdirectory in `data/`
- Documentation: Update DATA_DICTIONARY.md if new variables

**New Configuration Option:**
- Primary code: Add to `config.json`
- Implementation: Use validation layer to apply new settings
- Documentation: Update README with new configuration options

## Special Directories

**data/raw/:**
- Purpose: Store original scraped data (never modified)
- Generated: Yes, by scraper script
- Committed: Yes, to preserve provenance

**data/cleaned/:**
- Purpose: Store validated and cleaned datasets
- Generated: Yes, by validator script
- Committed: Yes, with timestamps

**data/reports/:**
- Purpose: Human-readable validation reports
- Generated: Yes, by validator script
- Committed: Optional, depending on need for history

**data/logs/:**
- Purpose: Detailed JSON audit trails
- Generated: Yes, by validator script
- Committed: Optional, useful for debugging

**data/documentation/:**
- Purpose: Data dictionaries and reference materials
- Generated: Partially (DATA_DICTIONARY.md)
- Committed: Yes, for reference

---

*Structure analysis: 2026-04-27*
```