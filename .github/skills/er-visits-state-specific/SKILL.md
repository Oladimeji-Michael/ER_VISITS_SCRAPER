---
name: er-visits-state-specific
description: 'Fallback scraper for state-specific ER visits data from individual state URLs. Gets county-level data separately for each state (NC, GA, AR, MS). Use when: need state-specific data, county-level breakdown, or main HCUP scraper unavailable.'
argument-hint: 'Specify state code (NC, GA, AR, MS) or "all"'
---

# State-Specific ER Visits Data Scraper (Fallback)

## Purpose

Fallback scraper that retrieves emergency room visits data directly from individual state data portals. Each state has unique data structures, variables, and formats, so this skill delegates to state-specific sub-skills.

## When to Use

- When AHRQ HCUP data is unavailable or incomplete
- Need county-level granularity for specific states
- Require state-specific variables not in HCUP
- Need data directly from state health departments
- Want separate detailed datasets per state

## Available States

### ✅ Currently Implemented

1. **North Carolina** (`/er-visits-nc`)
   - Source: NC DETECT Annual ED Visit Trends
   - Granularity: County-level
   - Variables: All counties, annual trends

2. **Georgia** (`/er-visits-ga`)
   - Source: GA OASIS Data Tool
   - Granularity: County-level, Payor-specific
   - Variables: Multiple sections (Payor, Time, Geography, etc.)
   - Output: Multi-sheet workbook by Payor type

### 🔜 Coming Soon

3. **Arkansas** (Pending URL and specifications)
4. **Mississippi** (Pending URL and specifications)

## Architecture

```
er-visits-state-specific (Main Skill)
│
├── Sub-Skill: er-visits-nc (North Carolina)
│   ├── SKILL.md
│   └── scripts/scrape_nc.py
│
├── Sub-Skill: er-visits-ga (Georgia)
│   ├── SKILL.md
│   └── scripts/scrape_ga.py
│
├── Sub-Skill: er-visits-ar (Arkansas) [PLACEHOLDER]
│   └── [To be implemented]
│
└── Sub-Skill: er-visits-ms (Mississippi) [PLACEHOLDER]
    └── [To be implemented]
```

## Usage

### Option 1: Invoke Main Skill

Scrapes all available states:
```
/er-visits-state-specific
```

Scrape specific state:
```
/er-visits-state-specific NC
/er-visits-state-specific GA
```

### Option 2: Invoke State-Specific Sub-Skill

For more control, invoke individual state skills:

```
/er-visits-nc        # North Carolina only
/er-visits-ga        # Georgia only
```

## Output Structure

Each state produces separate output files:

```
data/
├── state_specific/
│   ├── north_carolina/
│   │   ├── nc_er_visits_counties.xlsx
│   │   └── nc_metadata.json
│   │
│   ├── georgia/
│   │   ├── ga_er_visits_by_payor.xlsx
│   │   │   ├── Sheet: Medicare
│   │   │   ├── Sheet: Medicaid
│   │   │   ├── Sheet: Private_Insurance
│   │   │   ├── Sheet: Self_Pay
│   │   │   └── Sheet: Other
│   │   └── ga_metadata.json
│   │
│   ├── arkansas/          # [To be added]
│   │   └── [Future]
│   │
│   └── mississippi/       # [To be added]
│       └── [Future]
```

## Procedure

### Step 1: Choose Execution Mode

**All States Mode**:
```python
# Automatically detects and runs all available state scrapers
/er-visits-state-specific all
```

**Single State Mode**:
```python
/er-visits-state-specific NC   # North Carolina only
/er-visits-state-specific GA   # Georgia only
```

### Step 2: Execution

The main skill orchestrates sub-skills:

1. Validates state code
2. Loads appropriate sub-skill
3. Executes state-specific scraper
4. Saves to state-specific output directory
5. Generates metadata
6. Returns summary

### Step 3: Validation

After scraping, validate each state's data:

```
/er-visits-validator data/state_specific/north_carolina/nc_er_visits_counties.xlsx
/er-visits-validator data/state_specific/georgia/ga_er_visits_by_payor.xlsx
```

## State-Specific Details

### North Carolina

**Sub-Skill**: [er-visits-nc](./nc/SKILL.md)

**Data Source**: https://ncdetect.org/annual-ed-visit-trends/

**Key Features**:
- County-level ED visit data
- Annual trends
- All NC counties included

**Output**:
- File: `data/state_specific/north_carolina/nc_er_visits_counties.xlsx`
- Columns: County, Year, ED_Visits, Population, Rate_Per_100k, etc.

### Georgia

**Sub-Skill**: [er-visits-ga](./ga/SKILL.md)

**Data Source**: https://oasis.state.ga.us/dtt/er

**Key Features**:
- County-level ED visit data
- **Payor-based organization** (main variable)
- Time range: 2017-2024
- All GA counties included
- Multiple dimensions: Age, Race, Sex, etc.

**Output**:
- File: `data/state_specific/georgia/ga_er_visits_by_payor.xlsx`
- **Multi-sheet workbook**:
  - Sheet 1: Medicare data (all variables, all counties, 2017-2024)
  - Sheet 2: Medicaid data (all variables, all counties, 2017-2024)
  - Sheet 3: Private Insurance data (all variables, all counties, 2017-2024)
  - Sheet 4: Self-Pay data (all variables, all counties, 2017-2024)
  - Sheet 5: Other/Unknown data (all variables, all counties, 2017-2024)

### Arkansas (Placeholder)

**Status**: ⏳ Awaiting URL and specifications

**Planned Features**:
- County-level data
- State-specific variables
- Consistent output format

### Mississippi (Placeholder)

**Status**: ⏳ Awaiting URL and specifications

**Planned Features**:
- County-level data
- State-specific variables
- Consistent output format

## Extensibility

### Adding New States

To add Arkansas or Mississippi later:

1. **Create sub-skill folder**:
   ```
   .github/skills/er-visits-state-specific/ar/
   .github/skills/er-visits-state-specific/ms/
   ```

2. **Create SKILL.md** with state-specific details

3. **Create scraper script**:
   ```
   scripts/scrape_ar.py
   scripts/scrape_ms.py
   ```

4. **Update main orchestrator** in `scripts/run_state_specific.py`

5. **Test and validate**

The architecture is designed for easy addition of new states without modifying existing code.

## Integration with Main Pipeline

This skill complements the main AHRQ HCUP scraper:

```
Primary Data Source:
  /er-visits-scraper → HCUP state-level aggregates

Fallback/Detailed Source:
  /er-visits-state-specific → State portals, county-level detail
```

**Use both** for comprehensive coverage:
- HCUP: State-level totals, consistent methodology
- State-specific: County-level detail, state-specific variables

## Error Handling

Each state scraper handles:

1. **Network failures**: Retry with exponential backoff
2. **HTML/DOM changes**: Flexible selectors with fallbacks
3. **Missing counties**: Logs warnings, continues with available data
4. **Data format changes**: Version detection and adaptation
5. **Payor category variations**: Flexible mapping (GA specific)

## Quality Assurance

### Validation Checks (per state)

1. **Completeness**: All counties present
2. **Time coverage**: Expected years included
3. **Data types**: Numeric fields are numeric
4. **Range validation**: Values within expected bounds
5. **No hallucination**: Only real scraped data, never estimated

### Georgia-Specific Checks

1. **Payor completeness**: All major payor types present
2. **Cross-sheet consistency**: Same counties across all sheets
3. **Variable alignment**: All variables correspond to Payor sections

## Best Practices

1. ✅ **Run after main scraper**: Use as supplement, not replacement
2. ✅ **Validate each state separately**: Different data structures require different validation
3. ✅ **Check for updates**: State portals may change structure
4. ✅ **Document anomalies**: Note any unusual patterns per state
5. ✅ **Preserve raw HTML**: Optionally save source for debugging

## Troubleshooting

### Issue: State portal structure changed

**Solution**: 
1. Check state-specific SKILL.md for known issues
2. Review scraper logs for parsing errors
3. Update selectors in state scraper script
4. Test with small sample first

### Issue: Missing counties

**Solution**:
1. Check if county name spelling changed
2. Verify county still exists (mergers/splits)
3. Check scraper logs for skipped counties
4. Manual verification against source

### Issue: Georgia payor mismatch

**Solution**:
1. Review available payor categories on OASIS site
2. Update PAYOR_TYPES list in scraper
3. Check for renamed categories (e.g., "Medicare" → "Medicare/Medicare Advantage")

## Metadata Tracking

Each state generates metadata:

```json
{
  "state": "NC",
  "source_url": "https://ncdetect.org/annual-ed-visit-trends/",
  "scrape_date": "2026-04-27T15:00:00",
  "counties_found": 100,
  "years_covered": [2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024],
  "total_records": 800,
  "scraper_version": "1.0.0"
}
```

## Next Steps

After scraping state-specific data:

1. **Validate**: Run `/er-visits-validator` on each state file
2. **Compare**: Cross-reference with HCUP totals
3. **Analyze**: Use county-level detail for deep dives
4. **Document**: Note any state-specific data quality issues

## State Sub-Skill Reference

- [North Carolina Sub-Skill](./nc/SKILL.md) - NC DETECT portal scraper
- [Georgia Sub-Skill](./ga/SKILL.md) - GA OASIS portal scraper
- Arkansas Sub-Skill - *Coming soon*
- Mississippi Sub-Skill - *Coming soon*

## Update Window

🔄 **This skill is designed for easy updates**

When Arkansas and Mississippi specifications are ready:
1. Provide URL and variable details
2. I'll create sub-skill and scraper
3. No changes needed to existing NC/GA code
4. Seamless integration into existing workflow

---

**Status**: ✅ NC and GA Ready | ⏳ AR and MS Pending Specifications
