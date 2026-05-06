# ER Visits Data Dictionary

## Dataset Overview

**Name**: Emergency Room Visits by State, Quarter, and Payer
**Source**: AHRQ HCUP Fast Stats
**Coverage**: 2017 Q1 through 2025 Q4
**States**: Georgia (GA), North Carolina (NC), Arkansas (AR), Mississippi (MS)
**Granularity**: Quarterly

## Variables

### Core Identifiers

#### State
- **Type**: Categorical (String)
- **Length**: 2 characters
- **Valid Values**: 'GA', 'NC', 'AR', 'MS'
- **Description**: Two-letter state abbreviation
- **Full Names**:
  - GA = Georgia
  - NC = North Carolina
  - AR = Arkansas
  - MS = Mississippi
- **Missing Values**: Not allowed (data quality check enforced)

#### Year
- **Type**: Numeric (Integer)
- **Range**: 2017 – 2025
- **Description**: Four-digit year
- **Missing Values**: Not allowed (data quality check enforced)

#### Quarter
- **Type**: Categorical (String)
- **Valid Values**: 'Q1', 'Q2', 'Q3', 'Q4'
- **Description**: Calendar quarter
  - Q1 = January - March
  - Q2 = April - June
  - Q3 = July - September
  - Q4 = October - December
- **Missing Values**: Not allowed (data quality check enforced)

### Metrics

#### ER_Visits
- **Type**: Numeric (Integer)
- **Description**: Total number of emergency department visits
- **Unit**: Count (number of visits)
- **Typical Range**:
  - Georgia: 150,000 – 300,000 per quarter
  - North Carolina: 180,000 – 350,000 per quarter
  - Arkansas: 40,000 – 80,000 per quarter
  - Mississippi: 40,000 – 70,000 per quarter
- **Missing Values**: Flagged as DATA_NOT_AVAILABLE if truly missing from source
- **Zero Values**: Validated for suspicion (zeros typically indicate data errors)
- **Validation**: Outlier detection at ±3 standard deviations from state mean

#### Payer_Type (Optional)
- **Type**: Categorical (String)
- **Description**: Primary expected payer for the visit
- **Valid Values** (typical):
  - 'Medicare'
  - 'Medicaid'
  - 'Private Insurance'
  - 'Self-Pay'
  - 'No Charge'
  - 'Other'
- **Missing Values**: May be absent in some source files
- **Notes**: Not all source files include payer breakdown

### Data Quality Flags

#### Data_Quality_Flag
- **Type**: Categorical (String)
- **Valid Values**:
  - 'CLEAN': Original value passed all validation checks
  - 'CORRECTED': Value was modified during validation
  - 'DATA_NOT_AVAILABLE': Missing from source, not estimated
  - 'FLAGGED_OUTLIER': Statistical outlier, retained but flagged
  - 'USER_VERIFIED': Manually entered by user with source citation
- **Description**: Indicates data quality status after validation
- **Only in**: Cleaned dataset (`data/cleaned/er_visits_cleaned.xlsx`)

#### ER_Visits_original
- **Type**: Numeric
- **Description**: Original value before any corrections
- **Only in**: Cleaned dataset when value was modified
- **Purpose**: Preserves transparency and auditability

## Data Completeness

### Expected Record Count
- **States**: 4 (GA, NC, AR, MS)
- **Years**: 9 (2017-2025)
- **Quarters**: 4 (Q1-Q4)
- **Total Expected**: 4 × 9 × 4 = **144 records minimum**

If payer type breakdown exists:
- **Payer Types**: ~6 categories
- **Total with Payer Breakdown**: 144 × 6 = **864 records**

### Missing Data Handling

The validation pipeline categorizes missing data:

1. **Structural Missing**: Data legitimately not collected (e.g., payer type not reported)
   - Action: Documented, no correction attempted

2. **Scraping Error**: Missing due to technical issues
   - Action: Re-scrape from source

3. **Source Missing**: Data not available in AHRQ source
   - Action: Flagged as DATA_NOT_AVAILABLE, never estimated

**CRITICAL**: This dataset NEVER contains estimated, interpolated, or fabricated values.

## Data Quality Metrics

### Quality Score Components

Quality Score = 100 - (weighted sum of issues)

**Issue Weights**:
- Missing Values: -5 points each
- Suspicious Zeros: -3 points each
- Statistical Outliers: -1 point each
- Duplicate Records: -10 points each
- Type Errors: -7 points each

**Score Interpretation**:
- 90-100: Excellent quality
- 75-89: Good quality
- 50-74: Fair quality, use with caution
- <50: Poor quality, not recommended for analysis

### Validation Checks Applied

Every record undergoes **15 validation checks**:

1. NULL/NaN detection
2. Empty string detection
3. Placeholder value detection ('N/A', 'TBD', etc.)
4. Zero value context analysis
5. State coverage verification
6. Quarter completeness
7. Year range validation
8. Statistical outlier detection (±3 SD)
9. Negative value detection
10. Duplicate record detection
11. Data type validation
12. String consistency checks
13. Temporal consistency
14. Cross-state comparisons
15. Seasonal pattern validation

## Usage Notes

### Temporal Trends
- **COVID-19 Impact**: Q1 2020 - Q2 2021 may show unusual patterns
- **Seasonal Variations**: Q4 often shows increased ER utilization (flu season)
- **Policy Changes**: Medicaid expansion timing varies by state

### State Comparisons
- **Population Differences**: NC > GA > MS > AR (adjust for per-capita analysis)
- **Rurality**: MS and AR have higher rural populations
- **Healthcare Access**: Varies significantly across states

### Limitations
- Data reflects visits, not unique patients (individuals may have multiple visits)
- Payer type may reflect expected payer, not actual payment
- Out-of-state residents may be included in some counts
- Definitions and collection methods may vary over time

## Audit Trail

All data modifications are logged in:
- **File**: `data/logs/validation_log_[timestamp].json`
- **Contains**:
  - Original value
  - New value
  - Reason for change
  - Source of correction
  - User approval status
  - Timestamp

## Citation

When using this data, cite:

> HCUP Fast Stats. Healthcare Cost and Utilization Project (HCUP). 
> Agency for Healthcare Research and Quality, Rockville, MD. 
> Retrieved [Date] from www.hcup-us.ahrq.gov/faststats/landing.jsp

## Change Log

| Date | Change | Affected Records |
|------|--------|------------------|
| 2026-04-27 | Initial dataset creation | All |
| [Future dates will be logged here] | | |

## Contact

For questions about data definitions or validation procedures, consult:
- Validation reports in `data/reports/`
- Audit logs in `data/logs/`
- Skill documentation in `.github/skills/*/SKILL.md`
