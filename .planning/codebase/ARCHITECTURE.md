# Architecture

**Analysis Date:** 2026-04-27

## Pattern Overview

**Overall:** Pipeline Architecture with Clear Separation of Concerns

**Key Characteristics:**
- **Two distinct phases**: Scrape → Validate → Clean
- **Strict zero-hallucination principle**: Never estimates or fabricates data
- **Interactive validation**: User-guided resolution of data issues
- **Complete audit trail**: All changes tracked and documented
- **Modular design**: Each skill is independent but complementary

## Layers

**1. Scraper Layer:**
- Purpose: Download and extract raw data from AHRQ HCUP Fast Stats
- Location: `.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Contains: Download logic, Excel parsing, state filtering, metadata generation
- Depends on: requests, pandas, pathlib
- Used by: Validation layer (provides input data)

**2. Validation Layer:**
- Purpose: Comprehensive data quality checks with 15+ validation rules
- Location: `.github/skills/er-visits-validator/scripts/validate_er_data.py`
- Contains: Issue detection, interactive resolution, quality scoring, audit logging
- Depends on: pandas, numpy, pathlib, json, datetime
- Used by: User (for interactive resolution)

**3. Data Layer:**
- Purpose: Store raw, cleaned, and metadata outputs
- Location: `data/` directory with subdirectories for each type
- Contains: Raw Excel files, cleaned datasets, reports, logs, metadata
- Depends on: File system operations
- Used by: All layers and external consumers

**4. Configuration Layer:**
- Purpose: Define validation parameters and thresholds
- Location: `.github/skills/er-visits-validator/scripts/config.json`
- Contains: Outlier thresholds, quality scores, validation flags, expected ranges
- Depends on: JSON parsing
- Used by: Validation layer

## Data Flow

**Scrape → Validate → Clean Pipeline:**

1. **Scrape Phase:**
   - Download Excel file from AHRQ HCUP with retry logic
   - Parse using multiple engines (openpyxl, xlrd)
   - Filter for target states (GA, NC, AR, MS) and date range (2017-2025)
   - Save to `data/raw/er_visits_raw.xlsx`
   - Generate metadata file with provenance

2. **Validate Phase:**
   - Load raw data into pandas DataFrame
   - Execute 15 validation checks in sequence:
     - Missing values (null, NaN, empty, placeholders)
     - Suspicious zero values
     - Statistical outlier detection
     - Duplicate row identification
     - Data type validation
     - State coverage verification
     - Quarter completeness
     - Year range validation
     - Negative value detection
     - String consistency checks
     - Temporal consistency
     - Cross-state comparisons
     - Seasonal pattern analysis
     - Payer type completeness
     - Metadata alignment
   - Create interactive issue resolution UI
   - Generate quality score (0-100)

3. **Clean Phase:**
   - Apply user-approved resolutions
   - Preserve original data in separate sheets
   - Create audit trail of all changes
   - Save cleaned dataset to `data/cleaned/er_visits_cleaned.xlsx`
   - Generate validation report with comprehensive documentation

**State Management:**
- Raw data is immutable - never overwritten
- Cleaned data is timestamped
- All state changes logged in JSON format
- Metadata tracks source and transformation history

## Key Abstractions

**1. DataIssue:**
- Purpose: Represent data quality problems
- Location: `.github/skills/er-visits-validator/scripts/validate_er_data.py` (DataIssue class)
- Pattern: Object-oriented with severity levels (CRITICAL, WARNING, INFO)
- Contains: Issue ID, location, description, current value, resolution status

**2. ValidatorEngine:**
- Purpose: Orchestrate validation checks
- Pattern: Modular function-based design
- Each check is a separate function returning DataIssue objects
- Checks are executed in dependency order

**3. ResolutionStrategy:**
- Purpose: Handle different types of data cleaning
- Pattern: Strategy pattern with user selection
- Options include: re-scrape, mark as missing, skip, manual entry
- All changes require user approval

## Entry Points

**1. Scraper Entry Point:**
- Location: `.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Triggers: Direct script execution or Claude skill invocation
- Responsibilities: Download, parse, filter, and save raw data

**2. Validator Entry Point:**
- Location: `.github/skills/er-visits-validator/scripts/validate_er_data.py`
- Triggers: Direct script execution or Claude skill invocation
- Responsibilities: Execute validation checks, interact with user, apply corrections

**3. Claude Skills:**
- Location: `.github/skills/*/SKILL.md`
- Triggers: Claude conversation commands (`/er-visits-scraper`, `/er-visits-validator`)
- Responsibilities: User interface and orchestration

## Error Handling

**Strategy:** Graceful degradation with retry logic

**Patterns:**
- Network failures: Exponential backoff with 3 retries
- Excel parsing: Try multiple engines sequentially
- Data missing: Flag as critical issue, don't guess
- User interaction: Clear prompts with numbered options

## Cross-Cutting Concerns

**Logging:** JSON format with timestamps in `data/logs/` directory
**Validation:** Parameterized in `config.json` with adjustable thresholds
**Authentication:** None required (public data source)
**Configuration:** Centralized in JSON files with validation

---

*Architecture analysis: 2026-04-27*
```