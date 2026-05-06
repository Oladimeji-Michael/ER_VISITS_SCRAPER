# NC ER Visits - FULLY AUTOMATED Extraction

## Run It

`ash
cd .github/skills/er-visits-state-specific/nc/scripts
python scrape_nc_AUTOMATED.py
`

## What It Does

✅ Opens Chrome browser  
✅ Loads NC DETECT Tableau dashboard  
✅ Dismisses cookie banners automatically  
✅ Selects all 100 NC counties automatically  
✅ Extracts data using multiple methods  
✅ Processes and validates data  
✅ Saves clean .xlsx file  
✅ Closes browser  

**ZERO MANUAL INTERACTION**

## Output

data/state_specific/north_carolina/nc_er_visits_counties.xlsx

Contains:
- All 100 NC counties
- Multiple years of ED visit data
- Clean, validated, standardized format
- Ready for analysis

## Time

**2-5 minutes** (mostly waiting for Tableau to load)

## Prerequisites

`ash
pip install selenium webdriver-manager pandas openpyxl
`

Chrome browser must be installed.

## That's It

No manual downloads. No clicking buttons. No data entry.

Just run the script and get your data.

See [SKILL.md](SKILL.md) for full documentation.