---
description: >
  Arkansas state-specific ER visits scraper
invocationPattern: >
  arkansas er visits, ar emergency room data, 
  arkansas county-level ed data, ar state portal scraping
matchingStyle: flexible  
actionExamples:
  - Get ER visits for all Arkansas counties
  - Scrape Arkansas emergency department data
  - Extract AR state-specific ER statistics
---

# Arkansas ER Visits County-Level Scraper

**STATUS: PENDING USER SPECIFICATION**

This sub-skill will scrape emergency room/ED visits data for **ALL counties in Arkansas** from the Arkansas state-specific data portal.

---

## ⚠️ USER ACTION REQUIRED

This scraper requires the following information from the user:

### 1. Data Source URL
- **Question**: What is the Arkansas state portal URL for ER/ED visits data?
- **Expected format**: `https://...`
- **Example formats**:
  - `https://arkansas.gov/health/data/er`
  - `https://healthanalytics.arkansas.gov/...`
  - Direct link to data portal or tool

### 2. Data Variables
- **Question**: What variables/sections are available on the Arkansas portal?
- **Examples from other states**:
  - NC: County, Year, ED_Visits, Age groups, Chief complaints
  - GA: Payor (primary), County, Year, Demographics, Clinical
- **User should specify**:
  - Primary organizing variable (e.g., Payor, Diagnosis, etc.)
  - Time range available (years)
  - Geographic granularity (county-level confirmed)
  - Demographic breakdowns (age, sex, race, etc.)
  - Clinical variables (diagnosis, severity, etc.)

### 3. Portal Structure
- **Question**: How is the data accessed?
  - Interactive query tool (filters/dropdowns)
  - Downloadable files (Excel, CSV)
  - API endpoints
  - Data tables in HTML

### 4. Output Requirements
- **Question**: How should Arkansas data be organized?
- **Options**:
  - Single worksheet with all data
  - Multiple worksheets (by what criterion?)
  - Separate files per year/county/variable

---

## Template Structure

Once user provides specifications, this scraper will:

### 1. **Data Extraction**
- Source: `[USER TO PROVIDE URL]`
- Coverage: ALL Arkansas counties (75 counties)
- Time range: `[USER TO SPECIFY]`
- Variables: `[USER TO SPECIFY]`

### 2. **Output Format**
- Location: `data/state_specific/arkansas/ar_er_visits.xlsx`
- Structure: `[USER TO SPECIFY - single sheet or multi-sheet]`
- Sheets:
  - Data sheet(s): `[Structure TBD]`
  - Metadata sheet: Source, scrape date, coverage
  - Data_Dictionary sheet: Variable definitions

### 3. **Quality Standards**
- ✅ **Zero Hallucination**: Only actual portal data, NEVER estimated
- ✅ **Complete Coverage**: All 75 AR counties
- ✅ **Audit Trail**: Detailed scraping metadata
- ✅ **Validation**: Missing data checks, duplicate detection

---

## Integration with Main System

Once implemented, this Arkansas scraper will:

1. **Be invoked** via:
   - Direct: `python .github/skills/er-visits-state-specific/ar/scripts/scrape_ar.py`
   - Orchestrator: `python run_state_specific.py --state AR`
   - Claude skill: User invokes with "get Arkansas ER data" or similar

2. **Output** will:
   - Save to `data/state_specific/arkansas/` directory
   - Follow same structure as NC/GA scrapers
   - Include metadata.json with scraping details

3. **Validation** will:
   - Use existing validator skill (`er-visits-validator`)
   - Check for missing counties, years, variables
   - Flag data quality issues

---

## Next Steps

**User, please provide**:

1. **Arkansas portal URL**
2. **Available variables/sections** on the portal
3. **Primary organizing variable** (if any, like GA's "Payor")
4. **Time range** available
5. **Preferred output structure** (single vs multi-sheet)

Once you provide these specifications, the scraper will be implemented following the same standards as NC and GA.

---

## Arkansas Counties Reference

Arkansas has **75 counties**:

Arkansas, Ashley, Baxter, Benton, Boone, Bradley, Calhoun, Carroll, Chicot, Clark, Clay, Cleburne, Cleveland, Columbia, Conway, Craighead, Crawford, Crittenden, Cross, Dallas, Desha, Drew, Faulkner, Franklin, Fulton, Garland, Grant, Greene, Hempstead, Hot Spring, Howard, Independence, Izard, Jackson, Jefferson, Johnson, Lafayette, Lawrence, Lee, Lincoln, Little River, Logan, Lonoke, Madison, Marion, Miller, Mississippi, Monroe, Montgomery, Nevada, Newton, Ouachita, Perry, Phillips, Pike, Poinsett, Polk, Pope, Prairie, Pulaski, Randolph, Saline, Scott, Searcy, Sebastian, Sevier, Sharp, St. Francis, Stone, Union, Van Buren, Washington, White, Woodruff, Yell

**Total**: 75 counties

Expected output records: **75 counties × [number of years] = [TBD] records**

---

## Template Script

A placeholder scraper script structure is available at:
```
.github/skills/er-visits-state-specific/ar/scripts/scrape_ar.py
```

This will be populated once user provides specifications.

---

**Last Updated**: 2025-01-XX  
**Status**: Awaiting user specifications  
**Ready for implementation**: ✗ No (pending URL + variable details)
