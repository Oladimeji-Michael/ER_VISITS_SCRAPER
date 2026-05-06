---
description: >
  Mississippi state-specific ER visits scraper
invocationPattern: >
  mississippi er visits, ms emergency room data, 
  mississippi county-level ed data, ms state portal scraping
matchingStyle: flexible  
actionExamples:
  - Get ER visits for all Mississippi counties
  - Scrape Mississippi emergency department data
  - Extract MS state-specific ER statistics
---

# Mississippi ER Visits County-Level Scraper

**STATUS: PENDING USER SPECIFICATION**

This sub-skill will scrape emergency room/ED visits data for **ALL counties in Mississippi** from the Mississippi state-specific data portal.

---

## ⚠️ USER ACTION REQUIRED

This scraper requires the following information from the user:

### 1. Data Source URL
- **Question**: What is the Mississippi state portal URL for ER/ED visits data?
- **Expected format**: `https://...`
- **Example formats**:
  - `https://msdh.ms.gov/data/emergency-room`
  - `https://mississippi.health.gov/analytics/...`
  - Direct link to data portal or tool

### 2. Data Variables
- **Question**: What variables/sections are available on the Mississippi portal?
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
- **Question**: How should Mississippi data be organized?
- **Options**:
  - Single worksheet with all data
  - Multiple worksheets (by what criterion?)
  - Separate files per year/county/variable

---

## Template Structure

Once user provides specifications, this scraper will:

### 1. **Data Extraction**
- Source: `[USER TO PROVIDE URL]`
- Coverage: ALL Mississippi counties (82 counties)
- Time range: `[USER TO SPECIFY]`
- Variables: `[USER TO SPECIFY]`

### 2. **Output Format**
- Location: `data/state_specific/mississippi/ms_er_visits.xlsx`
- Structure: `[USER TO SPECIFY - single sheet or multi-sheet]`
- Sheets:
  - Data sheet(s): `[Structure TBD]`
  - Metadata sheet: Source, scrape date, coverage
  - Data_Dictionary sheet: Variable definitions

### 3. **Quality Standards**
- ✅ **Zero Hallucination**: Only actual portal data, NEVER estimated
- ✅ **Complete Coverage**: All 82 MS counties
- ✅ **Audit Trail**: Detailed scraping metadata
- ✅ **Validation**: Missing data checks, duplicate detection

---

## Integration with Main System

Once implemented, this Mississippi scraper will:

1. **Be invoked** via:
   - Direct: `python .github/skills/er-visits-state-specific/ms/scripts/scrape_ms.py`
   - Orchestrator: `python run_state_specific.py --state MS`
   - Claude skill: User invokes with "get Mississippi ER data" or similar

2. **Output** will:
   - Save to `data/state_specific/mississippi/` directory
   - Follow same structure as NC/GA scrapers
   - Include metadata.json with scraping details

3. **Validation** will:
   - Use existing validator skill (`er-visits-validator`)
   - Check for missing counties, years, variables
   - Flag data quality issues

---

## Next Steps

**User, please provide**:

1. **Mississippi portal URL**
2. **Available variables/sections** on the portal
3. **Primary organizing variable** (if any, like GA's "Payor")
4. **Time range** available
5. **Preferred output structure** (single vs multi-sheet)

Once you provide these specifications, the scraper will be implemented following the same standards as NC and GA.

---

## Mississippi Counties Reference

Mississippi has **82 counties**:

Adams, Alcorn, Amite, Attala, Benton, Bolivar, Calhoun, Carroll, Chickasaw, Choctaw, Claiborne, Clarke, Clay, Coahoma, Copiah, Covington, DeSoto, Forrest, Franklin, George, Greene, Grenada, Hancock, Harrison, Hinds, Holmes, Humphreys, Issaquena, Itawamba, Jackson, Jasper, Jefferson, Jefferson Davis, Jones, Kemper, Lafayette, Lamar, Lauderdale, Lawrence, Leake, Lee, Leflore, Lincoln, Lowndes, Madison, Marion, Marshall, Monroe, Montgomery, Neshoba, Newton, Noxubee, Oktibbeha, Panola, Pearl River, Perry, Pike, Pontotoc, Prentiss, Quitman, Rankin, Scott, Sharkey, Simpson, Smith, Stone, Sunflower, Tallahatchie, Tate, Tippah, Tishomingo, Tunica, Union, Walthall, Warren, Washington, Wayne, Webster, Wilkinson, Winston, Yalobusha, Yazoo

**Total**: 82 counties

Expected output records: **82 counties × [number of years] = [TBD] records**

---

## Template Script

A placeholder scraper script structure is available at:
```
.github/skills/er-visits-state-specific/ms/scripts/scrape_ms.py
```

This will be populated once user provides specifications.

---

**Last Updated**: 2025-01-XX  
**Status**: Awaiting user specifications  
**Ready for implementation**: ✗ No (pending URL + variable details)
