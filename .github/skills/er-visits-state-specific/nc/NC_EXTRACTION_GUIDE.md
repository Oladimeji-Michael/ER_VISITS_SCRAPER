# NC DETECT Data Extraction Guide

## 🎯 Quick Answer: Most Reliable Method

**For production/critical work**, use **Manual Download** + **Automated Cleaning**:

1. **Visit**: https://ncdetect.org/annual-ed-visit-trends/
2. **Select**: All 100 counties using the Tableau filter
3. **Export**: Click download button if available (look for ⬇️ icon in Tableau toolbar)
4. **Save**: Download the .csv or .xlsx file
5. **Process**: Run the cleaning script to standardize and validate

### Why Manual is Better

Tableau Public (what NC DETECT uses) has these limitations:
- ❌ No JavaScript API
- ❌ No guaranteed export button
- ❌ No programmatic filter control
- ❌ Network requests may be encoded/protected

**Result**: Full automation is unreliable. Manual download takes 2 minutes and always works.

---

## ⚡ Network Capture Script (Experimental)

If you want to try automation, use: `scrape_nc_tableau_public.py`

**What it does**:
- Enables Chrome network monitoring
- Captures Tableau data requests
- Extracts from DOM if needed
- Produces .xlsx with whatever data it finds

**What it CAN'T guarantee**:
- Full dataset (may only get visible data)
- All 100 counties (can't automate filter selection)
- Export button click (button may not exist)

**When it works**: Tableau has rendered data in DOM or made accessible xhr requests  
**When it fails**: Tableau uses WebSockets, encrypted data, or requires authentication

---

## 📋 Manual Download Steps (Detailed)

### Step 1: Access Portal
```
https://ncdetect.org/annual-ed-visit-trends/
```

### Step 2: Wait for Tableau to Load
- You'll see a loading indicator
- Wait until the visualization shows data
- Dismiss any cookie banners

### Step 3: Select All Counties

**Look for county filter** (usually on left or right side):
- Click the dropdown or filter icon
- Option A: Click "All" if available
- Option B: Use search box to select counties individually
- Option C: Click "Select All" checkbox if it exists

**If you don't see filters**: The dashboard may show all counties by default

### Step 4: Export Data

**Look for Tableau toolbar** (usually top-right of visualization):
- Find download icon (⬇️) or three-dot menu (⋯)
- Click it
- Select "Data" or "Crosstab" (not "Image" or "PDF")
- Choose .csv or .xlsx format
- Save the file

**If no download button**: Take a screenshot or copy-paste visible data

### Step 5: Process the Downloaded File

Run the cleaning script on your downloaded file:

```python
import pandas as pd
from pathlib import Path

# Load your downloaded file
df = pd.read_csv('path/to/your/download.csv')  # or read_excel()

# Standardize columns
rename_map = {}
for col in df.columns:
    col_lower = col.lower()
    if 'county' in col_lower:
        rename_map[col] = 'County'
    elif 'year' in col_lower:
        rename_map[col] = 'Year'
    elif any(x in col_lower for x in ['ed visit', 'er visit', 'emergency']):
        rename_map[col] = 'ED_Visits'

df = df.rename(columns=rename_map)

# Filter to NC counties
NC_COUNTIES = [
    'Alamance', 'Alexander', 'Alleghany', # ... (all 100)
]
df = df[df['County'].isin(NC_COUNTIES)]

# Clean data
df = df.drop_duplicates()
df['ED_Visits'] = pd.to_numeric(df['ED_Visits'], errors='coerce')
df = df[df['ED_Visits'].notna()]

# Save clean version
df.to_excel('nc_er_visits_clean.xlsx', index=False)
```

---

## 🔧 Troubleshooting

### No Download Button Visible

**Solution 1**: Right-click on the visualization
- Select "View Data" or "Download"

**Solution 2**: Use browser developer tools
- Open Chrome DevTools (F12)
- Go to Network tab
- Refresh the page
- Look for .csv or .json responses with data

**Solution 3**: Screenshot + OCR
- Take screenshots of the data table
- Use OCR tool to extract text
- Clean manually

### Can't Select All Counties

**Solution**: Select manually (tedious but works)
- Click each county one by one
- Or select major counties (top 20 by population)
- Document which counties you selected

### Export Only Shows Visualization

**Solution**: Make sure you select "Data" not "Image"
- Tableau has different export types
- "Crosstab" gives you the data table
- "Image" gives you a picture

---

## 📁 Expected Output

After processing, you should have:

**File**: `nc_er_visits_counties.xlsx`

**Structure**:
```
Sheet 1: County_Data
Columns: County, Year, ED_Visits, [Population], [Rate_Per_100k]
Rows: ~100-500 (depending on years available)

Sheet 2: Metadata
Source: NC DETECT URL
Method: Manual download + automated cleaning
Date: [extraction date]
Counties: 100
Records: [row count]
```

**Sample Data**:
| County      | Year | ED_Visits | Population | Rate_Per_100k |
|-------------|------|-----------|------------|---------------|
| Wake        | 2023 | 245000    | 1150000    | 21304         |
| Mecklenburg | 2023 | 289000    | 1110000    | 26036         |
| Durham      | 2023 | 89000     | 325000     | 27385         |

---

## ✅ Validation Checklist

Before considering data complete:

- [ ] All 100 NC counties present (or document which are missing)
- [ ] ED_Visits are positive integers (no zeros, negatives, or text)
- [ ] Years are reasonable (2010-2025 range)
- [ ] No duplicate County-Year combinations
- [ ] Total visits match what you see in Tableau visualization
- [ ] Metadata sheet documents extraction details

---

## 🆘 Still Having Issues?

1. **Contact NC DETECT directly**:
   - Email: dataaccess@ncdetect.org
   - Ask about: bulk data export, API access, or downloadable files

2. **Use alternative data source**:
   - AHRQ HCUP (national data including NC)
   - CDC WONDER (county-level hospital data)
   - Request official NC DETECT data access

3. **Document what you did**:
   - Save screenshots of the dashboard
   - Note which counties you selected
   - Save the raw download before cleaning
   - Keep record of extraction date

This creates a paper trail for your research.

---

## 📊 Data Quality Notes

**NC DETECT data may have**:
- Suppressed values (< 11 visits shown as "suppressed" for privacy)
- Missing counties (rural counties with low visit counts)
- Aggregated categories (age groups, visit types)
- Provisional data (recent quarters may be incomplete)

**Always**:
- Check the portal for data quality notes
- Verify totals against published reports
- Document any data limitations in your analysis

---

## Summary

| Method | Reliability | Automation | Time | Best For |
|--------|------------|------------|------|----------|
| **Manual Download** | ⭐⭐⭐⭐⭐ | ❌ | 5 min | Production |
| **Network Capture** | ⭐⭐ | 🟡 | 2 min | Exploration |
| **Official Request** | ⭐⭐⭐⭐⭐ | ❌ | 2-4 weeks | Research |

**Recommendation**: Start with manual download. If you need regular updates, request official access.
