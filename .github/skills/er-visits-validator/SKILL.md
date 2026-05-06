---
name: er-visits-validator
description: 'Validate and clean ER visits data by detecting missing values, zeros, outliers, and data quality issues. Auto-corrects scraping errors with user feedback. Use when: validating scraped data, cleaning ER visits datasets, checking data completeness, fixing missing values, detecting scraping errors, ensuring data quality.'
argument-hint: 'Optional: path to data file (default: data/raw/er_visits_raw.xlsx)'
---

# Emergency Room Visits Data Validator & Cleaner

## Purpose

Comprehensive validation and cleaning pipeline for ER visits data that:
- Detects ALL missing values, zeros, and data quality issues
- Provides interactive feedback to user with specific findings
- Auto-corrects scraping errors based on user confirmation
- Ensures 100% data integrity with NO hallucinated or made-up values
- Documents all changes with full audit trail

## When to Use

- After scraping ER visits data with `/er-visits-scraper`
- When data quality issues are suspected
- Before performing any analysis or reporting
- To verify data completeness for all states and quarters
- When zeros or missing values appear in the dataset
- To ensure data integrity and accuracy

## Core Principles

### 🚫 ZERO TOLERANCE FOR HALLUCINATION

1. **Never infer or estimate values**: If data is missing, flag it — don't guess
2. **Only fill from source**: Re-scrape or manually verify, never interpolate
3. **User confirmation required**: All corrections must be approved before application
4. **Audit everything**: Every change logged with timestamp, reason, and source
5. **Preserve raw data**: Original scraped data always kept in `data/raw/`

## Validation Procedure

### Step 1: Run Initial Validation

Execute the [validation script](./scripts/validate_er_data.py):

```python
python .github/skills/er-visits-validator/scripts/validate_er_data.py
```

This performs **15 comprehensive checks**:

#### A. Completeness Checks
1. **Missing Values Scan**: Detect any null, NaN, or empty cells
2. **Zero Values Analysis**: Identify legitimate vs suspicious zeros
3. **State Coverage**: Verify all 4 states (GA, NC, AR, MS) present
4. **Quarter Completeness**: Check all quarters (Q1-Q4) for each year (2017-2025)
5. **Year Range Verification**: Ensure continuous coverage 2017-2025

#### B. Data Quality Checks
6. **Outlier Detection**: Flag values >3 standard deviations from state mean
7. **Negative Values**: Identify any invalid negative counts
8. **Duplicate Rows**: Detect redundant state-quarter-year combinations
9. **Data Type Validation**: Ensure numeric fields are numeric
10. **String Consistency**: Check state names match expected values

#### C. Logic Checks
11. **Temporal Consistency**: Verify chronological ordering
12. **Cross-State Comparison**: Flag states with anomalously low/high values
13. **Seasonal Patterns**: Detect unexpected quarter-to-quarter changes
14. **Payer Type Completeness**: Ensure payer categories are consistent
15. **Metadata Alignment**: Verify data matches scrape metadata

### Step 2: Review Validation Report

The validator generates `data/reports/validation_report_[timestamp].md`:

```markdown
# ER Visits Data Validation Report
**Generated**: 2026-04-27 14:30:00
**Data File**: data/raw/er_visits_raw.xlsx

## Summary
- Total Rows: 1,440
- States Analyzed: GA, NC, AR, MS
- Date Range: Q1 2017 - Q4 2025

## ❌ CRITICAL ISSUES (12 found)

### Missing Values (5 cells)
| State | Quarter | Year | Variable | Issue |
|-------|---------|------|----------|-------|
| GA    | Q2      | 2019 | ER_Visits | NULL  |
| NC    | Q4      | 2020 | ER_Visits | NaN   |
| AR    | Q1      | 2021 | Payer_Type | Empty |
...

### Suspicious Zeros (7 instances)
| State | Quarter | Year | Value | Expected Range |
|-------|---------|------|-------|----------------|
| MS    | Q3      | 2022 | 0     | 45,000-65,000  |
...

## ⚠️ WARNINGS (8 found)

### Outliers
- GA Q4 2024: 250,000 visits (mean: 180,000, +3.2 SD)

### Data Type Issues
- Row 423: ER_Visits contains text "N/A"

## ✅ PASSED CHECKS (13)
- No duplicate rows
- No negative values
- All states present
...
```

### Step 3: Interactive User Feedback

The validator enters **interactive mode** to confirm actions:

```
╔══════════════════════════════════════════════════════════╗
║  ER VISITS DATA VALIDATOR - ISSUE RESOLUTION             ║
╚══════════════════════════════════════════════════════════╝

Found 12 critical issues requiring attention.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ISSUE #1: Missing Value
  Location: Georgia, Q2 2019, ER_Visits
  Current Value: NULL
  
Proposed Solutions:
  [1] Re-scrape this specific data point from source
  [2] Mark as "Data Not Available" and document
  [3] Skip this issue for now
  [4] Manual entry (I will provide the correct value)

Your choice (1-4): _
```

### Step 4: Auto-Correction with User Approval

Based on user selection, the validator:

#### Option 1: Re-scrape Specific Data Point

```python
# Executes targeted re-scraping
- Accesses source URL
- Extracts ONLY the missing data point
- Validates against source
- Shows user the found value
- Asks for confirmation before updating
```

**User sees**:
```
Re-scraped GA Q2 2019 from source:
  Found Value: 187,432 ER visits
  Source: AHRQ HCUP Table, Row 87, Column D
  
Is this correct? (y/n): _
```

#### Option 2: Document as Missing

```python
# Marks as officially missing
- Adds "DATA_NOT_AVAILABLE" flag
- Documents in data dictionary
- Preserves for statistical handling
- No value fabrication
```

#### Option 3: Skip

```python
# Defers to later manual review
- Logs issue in pending_issues.json
- Continues validation
- Can return later
```

#### Option 4: Manual Entry

```python
# User provides verified value
- Prompts: "Enter correct value: "
- Asks: "Source of this value: "
- Requires: Confirmation (re-enter value)
- Validates: Data type and range
- Logs: Full provenance
```

### Step 5: Generate Cleaned Dataset

After all issues resolved, validator creates:

**File**: `data/cleaned/er_visits_cleaned.xlsx`

**Changes**:
- All approved corrections applied
- Flagged issues marked in separate column
- Original values preserved in `_original` columns
- Audit trail embedded in metadata sheet

**Structure**:
```
Sheet 1: Cleaned_Data
  - State
  - Quarter  
  - Year
  - ER_Visits
  - ER_Visits_original (if changed)
  - Data_Quality_Flag (CLEAN, CORRECTED, MISSING, etc.)
  - Payer_Type
  
Sheet 2: Audit_Trail
  - Row_ID
  - Variable_Changed
  - Original_Value
  - New_Value
  - Change_Reason
  - Change_Timestamp
  - User_Approved
  - Data_Source

Sheet 3: Metadata
  - Validation_Date
  - Issues_Found
  - Issues_Resolved
  - Data_Quality_Score (0-100)
```

## Sub-Skills and Components

### Sub-Skill 1: Missing Value Detector

**Script**: [detect_missing.py](./scripts/detect_missing.py)

Identifies:
- Explicit nulls (None, NaN)
- Empty strings ("")
- Placeholder values ("N/A", "TBD", "Unknown")
- Invalid encodings (�, \x00)
- Whitespace-only cells

### Sub-Skill 2: Zero Value Analyzer

**Script**: [analyze_zeros.py](./scripts/analyze_zeros.py)

Distinguishes:
- **Legitimate zeros**: Verified low/no utilization periods
- **Suspicious zeros**: Likely data entry errors or scraping failures
- **Structural zeros**: Category-specific (e.g., payer type not applicable)

Uses contextual analysis:
- Compare to same quarter in adjacent years
- Check neighboring states for similar patterns
- Validate against known events (e.g., COVID impact)

### Sub-Skill 3: Scraping Error Corrector

**Script**: [correct_scraping.py](./scripts/correct_scraping.py)

Capabilities:
1. **Targeted Re-scraping**: Fetch only missing/incorrect cells
2. **Source Verification**: Cross-reference multiple data sources
3. **Pattern Matching**: Identify systematic scraping errors
4. **Batch Correction**: Fix recurring issues across dataset

**STRICT RULE**: Only fills values that are:
- Directly scraped from authoritative source
- Manually entered by user with source citation
- Flagged as missing (never estimated)

### Sub-Skill 4: Interactive Feedback Engine

**Script**: [interactive_feedback.py](./scripts/interactive_feedback.py)

Features:
- **Visual Issue Summary**: Tables, charts, statistics
- **Contextual Questions**: "Does Georgia typically have lower visits than NC?"
- **Batch Actions**: "Apply this fix to all similar issues?"
- **Uncertainty Handling**: "Confidence: LOW - Recommend manual review"
- **Progress Tracking**: "Resolved 8 of 12 issues (67%)"

Example Interaction:
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CONTEXT: Arkansas typically has 45,000-55,000 ER visits per quarter.

ISSUE #5: Suspicious Zero
  Location: Arkansas, Q3 2022, ER_Visits
  Current Value: 0
  Previous Quarter (Q2 2022): 51,234
  Next Quarter (Q4 2022): 49,876
  
This appears to be a scraping error. The value is likely between 
45,000-55,000 based on historical patterns.

What would you like to do?
  [1] Re-scrape from source (RECOMMENDED)
  [2] Flag as Data Quality Issue and exclude from analysis
  [3] Manually enter correct value
  [4] Show me the source data location in Excel file

Your choice: _
```

### Sub-Skill 5: Code Modification Engine

**Script**: [modify_scraper.py](./scripts/modify_scraper.py)

When validation identifies **systematic scraping errors**, this sub-skill:

1. **Diagnoses Root Cause**:
   - Analyzes scraper code
   - Identifies problematic parsing logic
   - Detects column misalignment, encoding issues, etc.

2. **Proposes Code Fix**:
   ```python
   # Shows user the problematic code
   # Explains what's wrong
   # Displays proposed modification
   ```

3. **User Approval**:
   ```
   Found systematic issue: Scraper skips rows where Payer_Type is blank
   
   CURRENT CODE (scrape_er_visits.py, line 87):
     df = df[df['Payer_Type'].notna()]
   
   PROPOSED FIX:
     df = df.copy()  # Keep rows with missing Payer_Type
   
   This will recover 127 missing data points.
   
   Apply this fix? (y/n): _
   ```

4. **Automatic Re-scraping**:
   - Applies code modification
   - Re-runs scraper with fixed logic
   - Validates new results
   - Updates cleaned dataset

## Audit Trail and Logging

Every action is logged in `data/logs/validation_log_[timestamp].json`:

```json
{
  "validation_session": "2026-04-27_143022",
  "issues_detected": 12,
  "issues_resolved": 11,
  "actions": [
    {
      "timestamp": "2026-04-27T14:31:15",
      "issue_id": 1,
      "location": {"state": "GA", "quarter": "Q2", "year": 2019},
      "variable": "ER_Visits",
      "original_value": null,
      "action": "Re-scrape from source",
      "new_value": 187432,
      "source": "AHRQ HCUP Table, Row 87, Col D",
      "user_approved": true,
      "confidence": "HIGH"
    },
    ...
  ],
  "unresolved_issues": [
    {
      "issue_id": 12,
      "reason": "User chose to skip for manual review",
      "location": {"state": "MS", "quarter": "Q1", "year": 2025}
    }
  ]
}
```

## Data Quality Scoring

After validation, a **Data Quality Score** (0-100) is calculated:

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
- **90-100**: Excellent - Ready for analysis
- **75-89**: Good - Minor issues resolved
- **50-74**: Fair - Significant cleaning performed
- **<50**: Poor - Major data quality concerns remain

## Output Files

All outputs saved to organized structure:

```
data/
├── raw/
│   ├── er_visits_raw.xlsx              # Original scraped data (NEVER modified)
│   └── scrape_metadata.json            # Scrape provenance
├── cleaned/
│   └── er_visits_cleaned.xlsx          # Validated and corrected data
├── reports/
│   ├── validation_report_[timestamp].md    # Human-readable summary
│   └── data_quality_scorecard.pdf      # Visual quality metrics
├── logs/
│   ├── validation_log_[timestamp].json     # Detailed action log
│   └── pending_issues.json             # Unresolved items
└── documentation/
    ├── data_dictionary.md              # Variable definitions
    ├── known_issues.md                 # Documented anomalies
    └── change_history.md               # All modifications over time
```

## Advanced Features

### Batch Validation Mode

For multiple datasets:
```bash
python scripts/validate_er_data.py --batch --input-dir data/raw/ --output-dir data/cleaned/
```

### Automated Mode (No User Interaction)

For trusted pipelines:
```bash
python scripts/validate_er_data.py --auto --strategy conservative
```
- Conservative: Only applies certain fixes (re-scraping)
- Aggressive: Flags issues but doesn't modify data

### Comparison Mode

Compare before/after cleaning:
```bash
python scripts/compare_datasets.py data/raw/er_visits_raw.xlsx data/cleaned/er_visits_cleaned.xlsx
```

## Integration with Scraper

The validator can automatically trigger scraper modifications:

```python
if systematic_error_detected:
    print("Detected pattern: Scraper misses data when column C is empty")
    print("This affects 43 rows across all states")
    
    response = input("Modify scraper to fix this? (y/n): ")
    
    if response.lower() == 'y':
        modify_scraper_code(fix_type='handle_empty_columns')
        rerun_scraper(affected_rows_only=True)
        revalidate_data()
```

## Best Practices

1. **Always validate immediately after scraping**: Don't wait days/weeks
2. **Review validation report fully**: Understand all issues before fixing
3. **Be conservative with corrections**: When in doubt, flag as missing
4. **Document everything**: Future you will thank present you
5. **Keep raw data immutable**: Never overwrite original scraped files
6. **Version cleaned data**: Use timestamps in filenames
7. **Share validation reports**: Team visibility into data quality

## Troubleshooting

### Issue: Validator finds too many false positives

**Solution**: Adjust sensitivity in `scripts/config.json`:
```json
{
  "outlier_threshold": 3.5,  // Increase from 3.0
  "zero_suspicion_level": "high"  // Change to "medium"
}
```

### Issue: Re-scraping fails for specific cells

**Solution**: Use manual entry with source documentation:
1. Find value in source file manually
2. Enter via Option 4
3. Document source URL and cell location
4. Log issue for scraper improvement

### Issue: Too many user prompts

**Solution**: Use batch actions:
- "Apply to all similar" option
- Pre-configure fixes in `scripts/auto_fixes.yaml`

## Next Steps

After validation completes:

1. **Review quality score**: Ensure ≥75 before analysis
2. **Check audit trail**: Verify all corrections are justified
3. **Share cleaned data**: Place in shared drive with documentation
4. **Archive raw data**: Keep original for reproducibility
5. **Update scraper**: Apply any identified code improvements

## Script Reference

Located in [./scripts/](./scripts/):

- **validate_er_data.py**: Main validation orchestrator (400-500 lines)
- **detect_missing.py**: Missing value detection logic
- **analyze_zeros.py**: Zero value assessment
- **correct_scraping.py**: Re-scraping and correction engine
- **interactive_feedback.py**: User interaction handler
- **modify_scraper.py**: Scraper code modification utility
- **compare_datasets.py**: Before/after comparison tool
- **config.json**: Validation parameters and thresholds

## Validation Checklist

Before marking validation complete:

- [ ] All critical issues resolved or documented
- [ ] Data quality score ≥75
- [ ] All 4 states present in cleaned data
- [ ] All 36 quarters covered (Q1 2017 - Q4 2025)
- [ ] No suspicious zeros remain without flags
- [ ] Audit trail generated and reviewed
- [ ] Cleaned data file saved with timestamp
- [ ] Validation report shared with team
- [ ] Raw data preserved and backed up
