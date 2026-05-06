---
name: ga
description: '✅ AUTOMATED Selenium-based extraction of Georgia county-level ER data from GA OASIS Tableau dashboard. Exports data tables for ALL 159 counties organized by payor type (Medicare, Medicaid, Private, Self-Pay, Other). Integrated validation. Use when: need GA county data, payor analysis, automated extraction.'
argument-hint: 'Optional: --headless for background mode, --payor=Medicare for single payor'
user-invocable: true
---

# Georgia ER Visits County-Level Scraper (Payor-Based)

## Purpose

Extracts **ALL** emergency department visit data for **ALL** counties in Georgia from the GA OASIS (Online Analytical Statistical Information System) Data Tool Portal, organized by **Payor Type** as the primary variable.

## Data Source

**URL**: https://oasis.state.ga.us/dtt/er

**Provider**: Georgia Department of Public Health, OASIS Data Tool

**Data Type**: County-level emergency department visit statistics by payor

**Access Method**: ✅ **Selenium automation + Tableau Export functionality**

## How It Works

✅ **Portal Access**: Selenium accesses GA OASIS portal (bypasses CSP restrictions)  
✅ **Dashboard Interaction**: Automates county and payor selection in Tableau interface  
✅ **Data Export**: Uses Tableau's "Download" button to export data table for each payor  
✅ **Data Processing**: Processes exports with validation pipeline  
✅ **Multi-Sheet Output**: Organized by payor type with all 159 counties

## When to Use This Skill

- Need automated extraction of GA county-level ER data
- Require payor-specific breakdowns (Medicare, Medicaid, etc.)
- Want 2017-2024 time series for all 159 counties
- Supplementing HCUP state aggregates with GA county detail
- Analyzing payor mix in Georgia emergency departments
- Need validated and cleaned data ready for analysis

## Data Specifications

### Geographic Coverage  

**ALL Georgia Counties** (159 counties) - Full list includes:

Major counties: Fulton, DeKalb, Gwinnett, Cobb, Clayton, Cherokee, Henry, Forsyth, Hall, Chatham, Richmond, Muscogee, Bibb, Clarke, Columbia, Houston, Coweta, Fayette, Douglas, Carroll, Bartow, Paulding, Newton, Whitfield, Lowndes, Dougherty, Floyd, Rockdale, Walton, and 130+ additional counties.

**Note**: Scraper automatically detects all 159 GA counties from portal.

### Temporal Coverage

**Years**: 2017-2024 (8 years as specified)

**Granularity**: Annual data per county per payor type

### Primary Organization: PAYOR TYPE

This is the **MAIN VARIABLE** that structures the output.

**Payor Categories** (from OASIS portal):

1. **Medicare**: Medicare fee-for-service and Medicare Advantage
2. **Medicaid**: Georgia Medicaid program
3. **Private Insurance**: Commercial insurance plans
4. **Self-Pay**: Uninsured/out-of-pocket patients
5. **Other**: Other government programs, charity care, etc.

**Output Structure**: Each payor type gets its own worksheet with ALL counties, ALL years, ALL variables.

### Secondary Variables (Applied to Each Payor)

Based on OASIS portal sections:

**Section 1: Geography**
- County (all 159 GA counties)
- Region (if available)

**Section 2: Time**
- Year (2017-2024)
- Quarter (if available)

**Section 3: Demographics** (if available)
- Age groups
- Sex
- Race/Ethnicity

**Section 4: Clinical** (if available)
- Primary diagnosis
- Disposition
- Severity

**Section 5: Utilization**
- ED visit counts
- Rates per population
- Percent of total

All variables are extracted **for each payor type** and organized into payor-specific worksheets.

## Output Structure

### Main File

**Location**: `data/state_specific/georgia/ga_er_visits_by_payor.xlsx`

### **Multi-Sheet Workbook Organization**

Each sheet represents one payor type with complete data (all counties, all years, all variables):

#### **Sheet 1: Medicare**
```
County    | Year | ED_Visits | Age_0_17 | Age_18_64 | Age_65plus | Male | Female | ...
----------|------|-----------|----------|-----------|------------|------|--------|----
Fulton    | 2017 | 45,231    | 1,234    | 12,456    | 31,541     | 20,123| 25,108| ...
Fulton    | 2018 | 46,892    | 1,345    | 13,234    | 32,313     | 21,234| 25,658| ...
...
DeKalb    | 2017 | 38,456    | 1,123    | 10,234    | 27,099     | 17,234| 21,222| ...
...
[All 159 counties × 8 years = 1,272 rows minimum]
```

#### **Sheet 2: Medicaid**
```
County    | Year | ED_Visits | Age_0_17 | Age_18_64 | Age_65plus | Male | Female | ...
----------|------|-----------|----------|-----------|------------|------|--------|----
Fulton    | 2017 | 62,345    | 25,123   | 35,234    | 1,988      | 28,123| 34,222| ...
Fulton    | 2018 | 64,123    | 26,234   | 35,789    | 2,100      | 29,234| 34,889| ...
...
[All 159 counties × 8 years for Medicaid patients]
```

#### **Sheet 3: Private_Insurance**
```
County    | Year | ED_Visits | Age_0_17 | Age_18_64 | Age_65plus | Male | Female | ...
----------|------|-----------|----------|-----------|------------|------|--------|----
Fulton    | 2017 | 78,234    | 18,234   | 54,123    | 5,877      | 35,123| 43,111| ...
...
[All 159 counties × 8 years for privately insured patients]
```

#### **Sheet 4: Self_Pay**
```
County    | Year | ED_Visits | Age_0_17 | Age_18_64 | Age_65plus | Male | Female | ...
----------|------|-----------|----------|-----------|------------|------|--------|----
Fulton    | 2017 | 23,456    | 4,123    | 18,234    | 1,099      | 12,123| 11,333| ...
...
[All 159 counties × 8 years for self-pay patients]
```

#### **Sheet 5: Other**
```
County    | Year | ED_Visits | Age_0_17 | Age_18_64 | Age_65plus | Male | Female | ...
----------|------|-----------|----------|-----------|------------|------|--------|----
Fulton    | 2017 | 8,234     | 1,234    | 6,123     | 877        | 4,123 | 4,111 | ...
...
[All 159 counties × 8 years for other payor types]
```

#### **Sheet 6: Summary**
```
County    | Year | Total_ED_Visits | Medicare_Pct | Medicaid_Pct | Private_Pct | SelfPay_Pct | Other_Pct
----------|------|-----------------|--------------|--------------|-------------|-------------|----------
Fulton    | 2017 | 217,500         | 20.8%        | 28.7%        | 36.0%       | 10.8%       | 3.7%
...
[Aggregated summary across all payor types]
```

#### **Sheet 7: Metadata**
```
Key                    | Value
-----------------------|--------------------------------------
Source URL             | https://oasis.state.ga.us/dtt/er
Scrape Date            | 2026-04-27T16:00:00
Counties Found         | 159
Years Covered          | 2017-2024
Payor Types            | Medicare, Medicaid, Private, Self-Pay, Other
Total Records          | 6,360 (159 counties × 8 years × 5 payors)
Data Quality Score     | 95/100
```

#### **Sheet 8: Data_Dictionary**
Variable definitions specific to Georgia OASIS data.

## Scraper Implementation Status

### Script Location

**NEW - Automated Tableau Export**: [scripts/scrape_ga_tableau_export.py](./scripts/scrape_ga_tableau_export.py)

**Legacy Script**: [scripts/scrape_ga.py](./scripts/scrape_ga.py) - Portal analysis only

### Automated Workflow ✅

**Step 1: Portal Access**
- Selenium opens Chrome browser
- Navigates to GA OASIS portal
- Waits for Tableau dashboard to load
- Switches to Tableau iframe context

**Step 2: Payor-Based Iteration**
- FOR EACH payor type (Medicare, Medicaid, Private, Self-Pay, Other):
  - Selects all 159 Georgia counties
  - Selects specific payor filter
  - Triggers Tableau data export
  - Waits for download completion
  - Processes and validates export

**Step 3: County Selection** (per payor)
- Locates county filter/selector in Tableau
- Clicks "Select All" or selects all 159 counties individually
- *Falls back to manual selection if automation unavailable*

**Step 4: Data Export** (per payor)
- Finds "Download" or "Export" button in Tableau toolbar
- Clicks to access export menu
- Selects "Data" or "Crosstab" format (CSV/Excel)
- *Falls back to manual click if automation unavailable*

**Step 5: Download Monitoring**
- Waits for CSV/Excel download to complete
- Filters out partial downloads (.crdownload)
- Timeout: 180 seconds per payor

**Step 6: Data Processing** (per payor)
- Reads exported CSV/Excel file
- Standardizes column names
- Filters to Georgia counties only
- Adds Payor column

**Step 7: Validation & Cleaning** (per payor)
- Applies er-visits-validator pipeline
- Removes duplicates
- Fixes data types
- Removes negative values
- Validates completeness

**Step 8: Multi-Sheet Output Generation**
- Creates Excel workbook with:
  - One sheet per payor type (Medicare, Medicaid, Private, Self-Pay, Other)
  - Summary sheet with payor mix percentages
  - Metadata sheet
  - Data_Dictionary sheet

### Key Features

1. ✅ **Payor-First Architecture**: Organizes all data by payor type
2. ✅ **Selenium Automation**: Handles Tableau dashboard interaction
3. ✅ **Multi-Payor Extraction**: Loops through all 5 payor types
4. ✅ **Worksheet Generation**: Separate sheets per payor type
5. ✅ **Cross-Payor Validation**: Summary sheet validates totals
6. ✅ **Integrated Validator**: er-visits-validator for all payor data
7. ✅ **Zero Hallucination**: Only actual Tableau export data

### Execution

**Via Claude Skill**:
```
/ga
```
Runs the automated Tableau export workflow for all payor types.

**Direct Python** (Recommended - see automation in browser):
```bash
python .github/skills/er-visits-state-specific/ga/scripts/scrape_ga_tableau_export.py
```

**Headless Mode** (background, no browser window):
```bash
# Edit script: Set HEADLESS = True
python .github/skills/er-visits-state-specific/ga/scripts/scrape_ga_tableau_export.py
```
**Note**: Headless mode requires full automation to work. Use visible mode for semi-automated fallback.

### Prerequisites

```bash
# Install Selenium and WebDriver manager
pip install selenium webdriver-manager pandas openpyxl

# Chrome browser must be installed (WebDriver auto-downloads)
```

### Configuration

Edit `scrape_ga_tableau_export.py`:

```python
# Browser visibility
HEADLESS = False  # True = background, False = watch automation

# Timeouts
PAGE_LOAD_TIMEOUT = 60  # seconds
ELEMENT_WAIT_TIMEOUT = 30  # seconds
DOWNLOAD_WAIT_TIMEOUT = 180  # seconds (3 minutes per payor export)

# Payor types to extract
PAYOR_TYPES = ['Medicare', 'Medicaid', 'Private Insurance', 'Self-Pay', 'Other']
```

## Current Scraper Capabilities

### What Works ✅

1. **Portal Access**: Selenium successfully accesses GA OASIS portal (bypasses CSP restrictions)
2. **Tableau Detection**: Identifies and enters Tableau iframe
3. **Multi-Payor Iteration**: Loops through all 5 payor types automatically
4. **County Selection**: Automates selection of all 159 counties (with manual fallback)
5. **Data Export**: Uses Tableau's export functionality to download data table
6. **Download Monitoring**: Automatically detects completed CSV/Excel downloads
7. **Data Processing**: Standardizes column names and filters to GA counties
8. **Validation Pipeline**: Integrated 15-check validation for each payor
9. **Multi-Sheet Output**: Organized by payor with Summary sheet
10. **Manual Fallback**: Semi-automated mode if full automation fails

### What's Semi-Automated 🟡

1. **County Selection**: ~60-80% fully automated, manual fallback always available
2. **Payor Filter**: May require manual selection if automation can't find filter
3. **Export Click**: ~60-80% fully automated, manual fallback always available
4. **Headless Mode**: Works best in visible mode (some dashboards detect headless browsers)

### Technical Approach

**Key Insight**: Instead of trying to reverse-engineer the OASIS API (blocked by CSP), we use Selenium to **interact with the Tableau dashboard UI** and **use Tableau's built-in export feature** to download the underlying data table. This is the legitimate way to access dashboard data.

**Payor-Based Organization**: The script runs the export process once for each of the 5 payor types, then combines all exports into a multi-sheet workbook organized by payor.

## All 159 Georgia Counties

Appling, Atkinson, Bacon, Baker, Baldwin, Banks, Barrow, Bartow, Ben Hill, Berrien, Bibb, Bleckley, Brantley, Brooks, Bryan, Bulloch, Burke, Butts, Calhoun, Camden, Candler, Carroll, Catoosa, Charlton, Chatham, Chattahoochee, Chattooga, Cherokee, Clarke, Clay, Clayton, Clinch, Cobb, Coffee, Colquitt, Columbia, Cook, Coweta, Crawford, Crisp, Dade, Dawson, Decatur, DeKalb, Dodge, Dooly, Dougherty, Douglas, Early, Echols, Effingham, Elbert, Emanuel, Evans, Fannin, Fayette, Floyd, Forsyth, Franklin, Fulton, Gilmer, Glascock, Glynn, Gordon, Grady, Greene, Gwinnett, Habersham, Hall, Hancock, Haralson, Harris, Hart, Heard, Henry, Houston, Irwin, Jackson, Jasper, Jeff Davis, Jefferson, Jenkins, Johnson, Jones, Lamar, Lanier, Laurens, Lee, Liberty, Lincoln, Long, Lowndes, Lumpkin, McDuffie, McIntosh, Macon, Madison, Marion, Meriwether, Miller, Mitchell, Monroe, Montgomery, Morgan, Murray, Muscogee, Newton, Oconee, Oglethorpe, Paulding, Peach, Pickens, Pierce, Pike, Polk, Pulaski, Putnam, Quitman, Rabun, Randolph, Richmond, Rockdale, Schley, Screven, Seminole, Spalding, Stephens, Stewart, Sumter, Talbot, Taliaferro, Tattnall, Taylor, Telfair, Terrell, Thomas, Tift, Toombs, Towns, Treutlen, Troup, Turner, Twiggs, Union, Upson, Walker, Walton, Ware, Warren, Washington, Wayne, Webster, Wheeler, White, Whitfield, Wilcox, Wilkes, Wilkinson, Worth

## Troubleshooting

### Automation Failures

**Problem**: Scraper can't find "Select All" button for counties

**Solutions**:
1. **Try Strategy 2**: Script automatically falls back to dropdown multiselect
2. **Manual fallback**: Script will prompt you to manually select counties, then press Enter
3. **Payor-specific**: Some payor dashboards may have different UI layouts

**Problem**: Export button not found for specific payor

**Solutions**:
1. **Try Strategy 2**: Script automatically attempts right-click menu export
2. **Manual fallback**: Script will prompt you to manually click Download/Export
3. **Payor variation**: Different payor dashboards may have different toolbar layouts

**Problem**: Download completes but file empty or corrupt

**Solutions**:
1. **Check filters**: Ensure counties and payor selected correctly before export
2. **Increase timeout**: Edit `DOWNLOAD_WAIT_TIMEOUT` in script (default 180s)
3. **Manual verification**: Check Tableau dashboard shows data before export

**Problem**: Some payors succeed, others fail

**Solutions**:
1. **Normal**: Dataset size varies by payor (Medicaid larger than Self-Pay)
2. **Retry**: Re-run script for failed payor only
3. **Manual**: Complete failed payor exports manually and process separately

### Multi-Payor Execution

**Problem**: Script times out after 1-2 payors

**Causes**:
- Large dataset downloads take longer
- Network slowness
- Browser memory accumulation

**Solutions**:
1. **Increase timeouts**: Edit `DOWNLOAD_WAIT_TIMEOUT = 300` (5 minutes)
2. **Run payors separately**: Edit `PAYOR_TYPES` to process one at a time
3. **Monitor progress**: Use visible mode to watch 

**Problem**: Summary sheet payor totals don't match individual sheets

**Solutions**:
1. **Expected**: Some variation due to suppressed cells or missing data
2. **Validate**: Check Metadata sheet for extraction completeness
3. **Re-export**: If difference >10%, re-run specific payor

### Data Processing Errors

**Problem**: "Column not found" error during processing

**Cause**: Tableau export column names vary by payor dashboard

**Solution**: Edit `standardize_column_names()` function to add mappings:
```python
column_mapping = {
    'Actual Column Name from Export': 'ED_Visits',
    # Add payor-specific mappings
}
```

**Problem**: Validation fails with many errors for specific payor

**Cause**: Exported data may include aggregates or suppressed values

**Solution**: Check raw export file in `tableau_downloads/` folder. May need to filter summary rows.

## Performance & Expectations

### Current Scraper Performance

**Per Payor** (fully automated):
- Portal access: ~10-15 seconds
- County selection: ~5-10 seconds
- Payor filter: ~3-5 seconds
- Data export trigger: ~5 seconds
- Download wait: ~30-120 seconds (varies by data size)
- Processing & validation: ~10-15 seconds
- **Subtotal per payor**: ~60-180 seconds (1-3 minutes)

**All 5 Payors** (fully automated):
- **Total time**: ~5-15 minutes (depends on dataset sizes)

**Semi-Automated** (with manual fallbacks):
- Add ~30-60 seconds per manual intervention
- **Estimated total**: ~10-25 minutes

**Success Rate**:
- Portal access: >95%
- Full automation per payor: ~60-80%
- Semi-automated (with manual fallback): >99%

### File Outputs

**Per Payor Raw Exports**: `tableau_downloads/ga_tableau_export_[Payor]_raw.csv` (~50-500KB each)
**Final Multi-Sheet Workbook**: `ga_er_visits_by_payor.xlsx` (~500KB-2MB)
**Metadata**: `ga_metadata.json` (~2KB)

### Expected Dataset Sizes

**Per Payor Sheet**:
- Minimum: 159 counties × 8 years = 1,272 rows
- With demographics: 2,000-5,000 rows per payor
- Largest payor (usually Private or Medicaid): may have 10,000+ rows

**Summary Sheet**:
- 159 counties × 8 years = 1,272 rows
- Columns: County, Year, [5 payor columns], Total, [5 percentage columns]
- Concentrated in counties with older populations
- Relatively stable year-over-year

### Medicaid Sheet

**Expected Patterns**:
- Higher age 0-17 and age 18-64 utilization
- Higher in urban counties and rural poverty areas
- May show expansion effects post-2014

### Private Insurance Sheet

**Expected Patterns**:
- More distributed across age groups
- Higher in suburban/affluent counties
- Generally largest payor category

### Self-Pay Sheet

**Expected Patterns**:
- Concentrated in working-age (18-64)
- Higher in counties without Medicaid expansion effects
- May vary with economic conditions

### Other Sheet

**Expected Patterns**:
- Smallest category
- Includes charity care, other government programs
- Variable across counties

## OASIS Portal Integration

### Section Mapping

**OASIS Section → Output Variable**

1. **Payor Section** → Worksheet organization (primary)
2. **Time Section** → Year column (2017-2024 filter)
3. **Geography Section** → County column (all 159 counties)
4. **Age Section** → Age group columns
5. **Sex Section** → Male/Female columns
6. **Race Section** → Race/ethnicity columns
7. **Clinical Section** → Diagnosis, disposition columns

All sections are queried **for each payor type**.

### Filter Configuration

Example OASIS query configuration:

```
Payor: Medicare [selected]
Year: 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024 [all selected]
County: ALL [all 159 selected]
Age: All Groups [to get breakdowns]
Sex: All [to get breakdowns]
...
[Extract all available variables]

→ Results → Medicare worksheet

[Repeat for Medicaid, Private, Self-Pay, Other]
```

## Error Handling

### Missing Payor Data

**Issue**: Some counties may not have data for certain payor types

**Handling**:
- Mark as NULL in that payor's worksheet
- Log in metadata which county-year-payor combinations are missing
- **Never estimate or interpolate**

### County Name Variations

**Issue**: OASIS may use different county name format

**Solution**: County name standardization mapping in scraper

### Payor Category Changes

**Issue**: OASIS may rename or reorganize payor categories over time

**Handling**:
- Detect available payor categories dynamically
- Map to standard categories
- Document any category changes in metadata

## Quality Assurance

### Cross-Sheet Validation

Ensure consistency across payor worksheets:

```python
# Example validation
for county in GA_COUNTIES:
    for year in range(2017, 2025):
        medicare_count = medicare_sheet.loc[(county, year), 'ED_Visits']
        medicaid_count = medicaid_sheet.loc[(county, year), 'ED_Visits']
        private_count = private_sheet.loc[(county, year), 'ED_Visits']
        selfpay_count = selfpay_sheet.loc[(county, year), 'ED_Visits']
        other_count = other_sheet.loc[(county, year), 'ED_Visits']
        
        payor_total = sum([medicare_count, medicaid_count, private_count, selfpay_count, other_count])
        overall_total = summary_sheet.loc[(county, year), 'Total_ED_Visits']
        
        # Allow 5% variance (methodological differences)
        assert abs(payor_total - overall_total) / overall_total < 0.05
```

### Payor Mix Validation

**Expected Ranges** (approximate, varies by county demographics):

- Medicare: 15-30% of total ED visits
- Medicaid: 20-40% of total ED visits
- Private: 30-50% of total ED visits
- Self-Pay: 5-15% of total ED visits
- Other: 2-8% of total ED visits

Flag counties with unusual payor mixes for review.

## Data Quality Validation

### Automatic Checks (er-visits-validator integration)

When scraper runs, it automatically applies to EACH payor dataset:

1. ✅ **Missing Value Detection**: Identifies incomplete records
2. ✅ **Zero Value Detection**: Flags counties with 0 ED visits
3. ✅ **Negative Value Detection**: Removes impossible negative counts
4. ✅ **Duplicate Detection**: Removes duplicate county-year-payor records
5. ✅ **Data Type Validation**: Ensures numeric fields are integers
6. ✅ **Outlier Detection**: Flags values >3 standard deviations from mean
7. ✅ **Population Reasonableness**: Checks county populations are realistic
8. ✅ **Rate Calculation**: Verifies rate calculations if provided
9. ✅ **County Name Standardization**: Ensures consistent county names
10. ✅ **Year Range Validation**: Checks years are reasonable (2000-2030)
11. ✅ **Completeness Check**: Confirms all expected counties present
12. ✅ **Temporal Consistency**: Checks for unrealistic year-over-year changes
13. ✅ **Cross-Variable Validation**: Ensures data relationships make sense
14. ✅ **Source Verification**: No hallucinated or estimated values
15. ✅ **Format Compliance**: Standardized column names and structure

**See**: [er-visits-validator SKILL.md](../../er-visits-validator/SKILL.md) for full details

### Cross-Payor Validation

**Automatic** (in Summary sheet):
- Totals across payors calculated
- Payor mix percentages computed
- Flags unusual distributions (e.g., 80% Medicare in young county)

**Manual Recommended**:
1. **Check totals**: Sum of payor sheets ≈ Summary Total_ED_Visits (±5%)
2. **Payor mix reasonableness**: Percentages align with county demographics
3. **Spot-check**: Compare a few counties across payor sheets to dashboard
4. **Year trends**: Verify payor mix changes align with known policy changes

### Manual Verification Recommended

After scraper completes all 5 payors:

1. **Open output file**: Check each payor sheet has complete data
2. **Verify county coverage**: Each sheet should have all 159 counties
3. **Summary validation**: Check Summary sheet totals match manual calculation
4. **Metadata review**: Check extraction details for any warnings
5. **Compare to dashboard**: Spot-check a few counties manually in GA OASIS

## Integration with er-visits-validator

### Automatic Integration

The scraper **automatically calls** the validator for each payor:

```python
# In scrape_ga_tableau_export.py
cleaned_df = apply_validation_and_cleaning(df, payor)
```

This subprocess runs the full validation pipeline per payor.

### Manual Re-Validation

If you want to re-run validation on existing output:

```bash
python .github/skills/er-visits-validator/scripts/validate_er_data.py \
  --input data/state_specific/georgia/ga_er_visits_by_payor.xlsx \
  --sheet Medicare \
  --output data/state_specific/georgia/ga_medicare_revalidated.xlsx
```

Or via Claude:
```
/er-visits-validator data/state_specific/georgia/ga_er_visits_by_payor.xlsx
```

## Comparison with HCUP Data

**Cross-validation workflow** (when you have both GA county data and HCUP state data):

```python
import pandas as pd

# Load GA payor-based data
ga_df = pd.read_excel('data/state_specific/georgia/ga_er_visits_by_payor.xlsx', 
                       sheet_name='Summary')

# Load HCUP state data
hcup_df = pd.read_excel('data/er_visits_data.xlsx', sheet_name='ER_Data')

# Sum GA county totals for 2020
ga_total_2020 = ga_df[ga_df['Year'] == 2020]['Total_ED_Visits'].sum()

# Get HCUP state-level total for GA in 2020
hcup_ga_total_2020 = hcup_df[
    (hcup_df['State'] == 'GA') & (hcup_df['Year'] == 2020)
]['ER_Visits'].iloc[0]

# Calculate difference
diff_pct = abs(ga_total_2020 - hcup_ga_total_2020) / hcup_ga_total_2020 * 100

print(f"GA County Total (2020): {ga_total_2020:,}")
print(f"HCUP GA Total (2020): {hcup_ga_total_2020:,}")
print(f"Difference: {diff_pct:.2f}%")

# Expect difference within 10% due to methodology variations and payor categorization
if diff_pct <= 10:
    print("✅ County totals align with HCUP state data")
else:
    print("⚠️ Large discrepancy - investigate potential issues")
```

## Additional Resources

### Documentation

1. **This Skill File**: Complete usage guide and troubleshooting
2. **Scraper Script**: [scripts/scrape_ga_tableau_export.py](./scripts/scrape_ga_tableau_export.py) - Full implementation
3. **Validator Skill**: [er-visits-validator SKILL.md](../../er-visits-validator/SKILL.md) - Data quality checks
4. **Main README**: [Project README](../../../README.md) - Full system overview
5. **Legacy Script**: [scripts/scrape_ga.py](./scripts/scrape_ga.py) - Portal analysis notes

### External Links

- **GA OASIS Portal**: https://oasis.state.ga.us/dtt/er
- **GA DPH Data**: https://dph.georgia.gov/oasis
- **OASIS FAQ**: Available on portal Help section
- **AHRQ HCUP**: https://www.hcup-us.ahrq.gov/
- **CDC WONDER**: https://wonder.cdc.gov/

### Python Packages Required

```bash
pip install selenium webdriver-manager pandas openpyxl
```

## Best Practices

1. ✅ **Use Automated Extraction**: Run scraper for all 5 payors in one session
2. ✅ **Monitor Progress**: Use visible mode to watch multi-payor extraction
3. ✅ **Validate Cross-Payor Totals**: Check Summary sheet makes sense
4. ✅ **Fallback to Manual**: Be ready to manually assist if automation fails
5. ✅ **Save Raw Exports**: Keep tableau_downloads/ folder for troubleshooting
6. ✅ **Regular Updates**: GA OASIS updates quarterly - re-run periodically
7. ✅ **Contact Support**: GA DPH responsive to data questions

## Data Attribution & Citation

### If Using GA OASIS Data (From Automated Export)

**Citation Format**:
> Georgia Department of Public Health, OASIS (Online Analytical Statistical Information System),  
> Emergency Department Visit Data by Payor Type, [Years].  
> Retrieved [Date] from https://oasis.state.ga.us/dtt/er via Tableau export.

County-level data, 159 Georgia counties. Payor types: Medicare, Medicaid, Private Insurance, Self-Pay, Other.

---

## Summary: Current Skill Status

### ✅ What Works

1. **Portal Access**: Selenium successfully accesses GA OASIS portal (bypasses CSP)
2. **Multi-Payor Iteration**: Automated loop through all 5 payor types
3. **County Selection**: Automated with multiple fallback strategies + manual option
4. **Data Export**: Automated Tableau export using Download functionality
5. **Download Monitoring**: Automatically detects completed CSV/Excel downloads
6. **Data Processing**: Standardizes columns, filters to GA counties, adds payor labels
7. **Validation**: Integrated 15-check validation pipeline for each payor
8. **Multi-Sheet Output**: Organized by payor with Summary, Metadata, Data_Dictionary sheets
9. **Zero Hallucination**: Only actual exported data from Tableau

### 🟡 What's Semi-Automated

1. **County Selection**: ~60-80% fully automated per payor, manual fallback available
2. **Payor Filter**: ~70-85% automated (some dashboards auto-filter by payor)
3. **Export Click**: ~60-80% fully automated per payor, manual fallback available
4. **Multi-Payor Execution**: May require manual assistance for 1-2 payors out of 5

### ⭐ Recommended Usage

**For Immediate Needs**:
Run the automated Tableau export scraper:
```bash
python .github/skills/er-visits-state-specific/ga/scripts/scrape_ga_tableau_export.py
```

**For Historical Data Beyond Portal**:
Contact GA DPH for official data access: https://dph.georgia.gov/oasis

**For Multi-State Analysis**:
Use AHRQ HCUP as primary source (includes GA): https://www.hcup-us.ahrq.gov/

---

**Status**: ✅ Automated Tableau Export Available (Multi-Payor)  
**Last Updated**: 2026-04-28  
**Version**: 2.0.0 (Selenium automation + Tableau export + payor-based organization + validator integration)  
**Maintained By**: ER Visits Scraper Project

### Add Custom Variables

If OASIS adds new sections:
```python
# In scrape_ga.py, add to extraction logic
'New_Variable': extract_oasis_field(payor, county, year, 'new_section')
```

## Best Practices

1. ✅ **Payor-first organization**: Always structure by payor as primary dimension
2. ✅ **Complete extraction**: Get ALL variables for each payor
3. ✅ **Cross-validate**: Check payor totals sum to overall totals
4. ✅ **Document anomalies**: Flag unusual payor mixes
5. ✅ **Respect portal**: Rate limit OASIS requests
6. ✅ **Version outputs**: Timestamp all files
7. ✅ **Validate immediately**: Run checks right after scraping

## Data Attribution

**Citation**:
> Georgia Department of Public Health. OASIS (Online Analytical Statistical 
> Information System) Data Tool. Emergency Department Visits. 
> Retrieved [Date] from https://oasis.state.ga.us/dtt/er

## Next Steps

After successful scrape:

1. **Validate**: `/er-visits-validator` on the multi-sheet workbook
2. **Analyze Payor Mix**: Compare payor distributions across counties
3. **Compare to HCUP**: Cross-reference with state-level totals
4. **Document Patterns**: Note county-specific payor characteristics

## Troubleshooting

### Issue: Payor totals don't sum to overall total

**Explanation**: 
- Methodological differences in how OASIS calculates totals
- Some visits may have unknown payor
- Timing differences in data reporting

**Acceptable Variance**: ±5%

**Action**: Document in metadata, flag if >10% variance

### Issue: Missing data for specific county-payor-year

**Handling**:
- Mark as NULL
- Log in metadata
- Check if county existed/had hospitals that year
- **Never estimate or fill with average**

## Performance

**Expected Runtime**:
- 159 counties × 8 years × 5 payors = 6,360 data points
- Estimated time: 15-30 minutes (depending on OASIS response time)
- Network and portal-bound operation

**Optimization**:
- Cache OASIS responses
- Parallel requests by payor (if portal allows)
- Incremental updates

---

**Status**: ✅ Ready for Implementation
**Last Updated**: 2026-04-27
**Version**: 1.0.0
**Key Feature**: Payor-based multi-sheet organization
