"""
North Carolina ER Visits - File Processor for Manual Downloads
Processes manually downloaded NC DETECT Tableau data into clean .xlsx format

================================================================================
REALITY CHECK: NC DETECT uses Tableau Public which CANNOT be automated
================================================================================

This portal: https://ncdetect.org/annual-ed-visit-trends/
  - ❌ Has NO API endpoint for data extraction
  - ❌ Requires JavaScript rendering (can't be scraped with requests)
  - ❌ Download button requires manual menu selections
  - ❌ Network requests don't expose raw data
  - ❌ Chrome DevTools capture doesn't work (protected endpoints)

SOLUTION: Manual download (2 minutes) + This script (automated cleaning)

================================================================================
INSTRUCTIONS
================================================================================

STEP 1: MANUAL DOWNLOAD (You do this)
--------------------------------------
1. Visit: https://ncdetect.org/annual-ed-visit-trends/
2. Wait for Tableau dashboard to fully load
3. Look for download icon in Tableau toolbar (⬇️ or ⋯ menu)
4. Click → Select "Data" or "Crosstab" format (NOT Image/PDF)
5. Save the .csv or .xlsx file to this directory:
   → data/state_specific/north_carolina/downloads/

STEP 2: RUN THIS SCRIPT (Automated)
------------------------------------
python scrape_nc_process_manual.py

This script will:
  ✅ Find your downloaded file
  ✅ Standardize column names
  ✅ Filter to 100 NC counties only
  ✅ Remove duplicates and invalid values
  ✅ Validate data quality
  ✅ Save clean multi-sheet .xlsx workbook

================================================================================
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
import sys
from typing import Optional

# ========== CONFIGURATION ==========

# All 100 North Carolina counties
NC_COUNTIES = [
    'Alamance', 'Alexander', 'Alleghany', 'Anson', 'Ashe', 'Avery', 'Beaufort', 'Bertie',
    'Bladen', 'Brunswick', 'Buncombe', 'Burke', 'Cabarrus', 'Caldwell', 'Camden', 'Carteret',
    'Caswell', 'Catawba', 'Chatham', 'Cherokee', 'Chowan', 'Clay', 'Cleveland', 'Columbus',
    'Craven', 'Cumberland', 'Currituck', 'Dare', 'Davidson', 'Davie', 'Duplin', 'Durham',
    'Edgecombe', 'Forsyth', 'Franklin', 'Gaston', 'Gates', 'Graham', 'Granville', 'Greene',
    'Guilford', 'Halifax', 'Harnett', 'Haywood', 'Henderson', 'Hertford', 'Hoke', 'Hyde',
    'Iredell', 'Jackson', 'Johnston', 'Jones', 'Lee', 'Lenoir', 'Lincoln', 'McDowell',
    'Macon', 'Madison', 'Martin', 'Mecklenburg', 'Mitchell', 'Montgomery', 'Moore', 'Nash',
    'New Hanover', 'Northampton', 'Onslow', 'Orange', 'Pamlico', 'Pasquotank', 'Pender',
    'Perquimans', 'Person', 'Pitt', 'Polk', 'Randolph', 'Richmond', 'Robeson', 'Rockingham',
    'Rowan', 'Rutherford', 'Sampson', 'Scotland', 'Stanly', 'Stokes', 'Surry', 'Swain',
    'Transylvania', 'Tyrrell', 'Union', 'Vance', 'Wake', 'Warren', 'Washington', 'Watauga',
    'Wayne', 'Wilkes', 'Wilson', 'Yadkin', 'Yancey'
]

# Paths
BASE_DIR = Path(__file__).parent.parent.parent.parent.parent
OUTPUT_DIR = BASE_DIR / 'data' / 'state_specific' / 'north_carolina'
DOWNLOAD_DIR = OUTPUT_DIR / 'downloads'
CLEANED_FILE = OUTPUT_DIR / 'nc_er_visits_counties.xlsx'

# ========== HELPER FUNCTIONS ==========

def find_latest_download() -> Optional[Path]:
    """Find the most recent .csv or .xlsx file in download directory"""
    print("\n🔍 Looking for downloaded file...")
    
    if not DOWNLOAD_DIR.exists():
        DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
        print(f"❌ Download directory created but empty: {DOWNLOAD_DIR}")
        return None
    
    # Find all .csv and .xlsx files
    csv_files = list(DOWNLOAD_DIR.glob('*.csv'))
    xlsx_files = list(DOWNLOAD_DIR.glob('*.xlsx'))
    all_files = csv_files + xlsx_files
    
    if not all_files:
        print(f"❌ No .csv or .xlsx files found in: {DOWNLOAD_DIR}")
        return None
    
    # Get most recent file
    latest = max(all_files, key=lambda f: f.stat().st_mtime)
    
    file_age = datetime.now() - datetime.fromtimestamp(latest.stat().st_mtime)
    print(f"✅ Found: {latest.name}")
    print(f"   Modified: {file_age.days} days, {file_age.seconds // 3600} hours ago")
    
    return latest

def load_file(file_path: Path) -> pd.DataFrame:
    """Load CSV or Excel file into DataFrame"""
    print(f"\n📂 Loading: {file_path.name}")
    
    try:
        if file_path.suffix == '.csv':
            # Try different encodings
            for encoding in ['utf-8', 'latin-1', 'cp1252']:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    print(f"   ✅ Loaded with {encoding} encoding")
                    break
                except:
                    continue
            else:
                df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
        
        print(f"   📊 Shape: {df.shape[0]} rows × {df.shape[1]} columns")
        print(f"   📋 Columns: {list(df.columns)}")
        
        return df
        
    except Exception as e:
        print(f"❌ Failed to load file: {e}")
        return None

def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names to expected format"""
    print("\n🔧 Standardizing column names...")
    
    rename_map = {}
    
    for col in df.columns:
        col_str = str(col).strip()
        col_lower = col_str.lower()
        
        # County/Geography
        if any(x in col_lower for x in ['county', 'geography', 'location', 'geo']):
            rename_map[col] = 'County'
        
        # Year/Time
        elif any(x in col_lower for x in ['year', 'time', 'period']):
            rename_map[col] = 'Year'
        
        # ED Visits
        elif any(x in col_lower for x in ['ed visit', 'er visit', 'emergency', 'visits', 'count']):
            if 'rate' not in col_lower and 'per' not in col_lower:
                rename_map[col] = 'ED_Visits'
        
        # Population
        elif 'population' in col_lower or 'pop ' in col_lower:
            rename_map[col] = 'Population'
        
        # Rate
        elif any(x in col_lower for x in ['rate', 'per 100', 'per capita']):
            rename_map[col] = 'Rate_Per_100k'
    
    if rename_map:
        df = df.rename(columns=rename_map)
        print(f"   ✅ Renamed {len(rename_map)} columns")
        for old, new in rename_map.items():
            print(f"      {old} → {new}")
    else:
        print("   ℹ️  No column renaming needed")
    
    print(f"\n   Final columns: {list(df.columns)}")
    
    return df

def filter_nc_counties(df: pd.DataFrame) -> pd.DataFrame:
    """Filter to only North Carolina counties"""
    print("\n🏥 Filtering to NC counties...")
    
    if 'County' not in df.columns:
        print("   ⚠️  No 'County' column found - skipping filter")
        return df
    
    before = len(df)
    
    # Clean county names (remove "County" suffix if present)
    df['County'] = df['County'].astype(str).str.strip()
    df['County'] = df['County'].str.replace(' County', '', regex=False)
    df['County'] = df['County'].str.replace(' county', '', regex=False)
    
    # Filter to NC counties
    df = df[df['County'].isin(NC_COUNTIES)]
    
    after = len(df)
    found_counties = df['County'].unique()
    
    print(f"   ✅ Filtered: {before} → {after} rows")
    print(f"   📍 Found {len(found_counties)} NC counties")
    
    missing = set(NC_COUNTIES) - set(found_counties)
    if missing:
        print(f"   ⚠️  Missing {len(missing)} counties: {', '.join(sorted(list(missing)[:10]))}")
        if len(missing) > 10:
            print(f"      ... and {len(missing) - 10} more")
    
    return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate data"""
    print("\n🧹 Cleaning data...")
    
    # Remove duplicates
    before = len(df)
    df = df.drop_duplicates()
    if len(df) < before:
        print(f"   ✅ Removed {before - len(df)} duplicates")
    
    # Clean numeric columns
    if 'ED_Visits' in df.columns:
        df['ED_Visits'] = pd.to_numeric(df['ED_Visits'], errors='coerce')
        df = df[df['ED_Visits'].notna()]
        df = df[df['ED_Visits'] >= 0]
        print(f"   ✅ Cleaned ED_Visits column (removed negatives/nulls)")
    
    if 'Year' in df.columns:
        df['Year'] = pd.to_numeric(df['Year'], errors='coerce')
        df = df[df['Year'].between(2010, 2030)]
        print(f"   ✅ Cleaned Year column (2010-2030 range)")
    
    if 'Population' in df.columns:
        df['Population'] = pd.to_numeric(df['Population'], errors='coerce')
        print(f"   ✅ Cleaned Population column")
    
    if 'Rate_Per_100k' in df.columns:
        df['Rate_Per_100k'] = pd.to_numeric(df['Rate_Per_100k'], errors='coerce')
        print(f"   ✅ Cleaned Rate_Per_100k column")
    
    # Sort
    if 'County' in df.columns and 'Year' in df.columns:
        df = df.sort_values(['County', 'Year'])
        print(f"   ✅ Sorted by County, Year")
    
    print(f"\n   📊 Final: {len(df)} rows")
    
    return df

def validate_data(df: pd.DataFrame):
    """Print validation summary"""
    print("\n✅ DATA VALIDATION SUMMARY")
    print("=" * 70)
    
    if 'County' in df.columns:
        counties = df['County'].unique()
        print(f"Counties: {len(counties)} unique")
        print(f"  Sample: {', '.join(sorted(counties)[:5])}...")
    
    if 'Year' in df.columns:
        years = sorted(df['Year'].unique())
        print(f"Years: {years}")
    
    if 'ED_Visits' in df.columns:
        total_visits = df['ED_Visits'].sum()
        avg_visits = df['ED_Visits'].mean()
        print(f"ED Visits:")
        print(f"  Total: {total_visits:,.0f}")
        print(f"  Average: {avg_visits:,.0f}")
        print(f"  Min: {df['ED_Visits'].min():,.0f}")
        print(f"  Max: {df['ED_Visits'].max():,.0f}")
    
    print(f"\nTotal Records: {len(df)}")
    print("=" * 70)

def save_excel(df: pd.DataFrame):
    """Save to multi-sheet Excel workbook"""
    print(f"\n💾 Saving to: {CLEANED_FILE}")
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    with pd.ExcelWriter(CLEANED_FILE, engine='openpyxl') as writer:
        # Main data
        df.to_excel(writer, sheet_name='County_Data', index=False)
        print(f"   ✅ County_Data sheet: {len(df)} rows")
        
        # Metadata
        metadata = pd.DataFrame([
            ['Source_URL', 'https://ncdetect.org/annual-ed-visit-trends/'],
            ['Portal', 'NC DETECT Annual ED Visit Trends'],
            ['Extraction_Method', 'Manual Download + Automated Processing'],
            ['Processing_Date', datetime.now().isoformat()],
            ['Total_Records', len(df)],
            ['Counties_Count', len(df['County'].unique()) if 'County' in df.columns else 'N/A'],
            ['Years_Covered', ', '.join(map(str, sorted(df['Year'].unique()))) if 'Year' in df.columns else 'N/A'],
        ], columns=['Key', 'Value'])
        
        metadata.to_excel(writer, sheet_name='Metadata', index=False)
        print(f"   ✅ Metadata sheet")
        
        # Data Dictionary
        data_dict_rows = []
        
        if 'County' in df.columns:
            data_dict_rows.append(['County', 'Text', 'North Carolina county name'])
        if 'Year' in df.columns:
            data_dict_rows.append(['Year', 'Integer', 'Calendar year'])
        if 'ED_Visits' in df.columns:
            data_dict_rows.append(['ED_Visits', 'Integer', 'Emergency department visit count'])
        if 'Population' in df.columns:
            data_dict_rows.append(['Population', 'Integer', 'County population estimate'])
        if 'Rate_Per_100k' in df.columns:
            data_dict_rows.append(['Rate_Per_100k', 'Float', 'ED visits per 100,000 population'])
        
        # Add any other columns
        for col in df.columns:
            if col not in ['County', 'Year', 'ED_Visits', 'Population', 'Rate_Per_100k']:
                data_dict_rows.append([col, str(df[col].dtype), 'Additional variable from source'])
        
        data_dict = pd.DataFrame(data_dict_rows, columns=['Variable', 'Type', 'Description'])
        data_dict.to_excel(writer, sheet_name='Data_Dictionary', index=False)
        print(f"   ✅ Data_Dictionary sheet")
    
    print(f"\n✅ SUCCESS! File saved: {CLEANED_FILE}")

# ========== MAIN WORKFLOW ==========

def main():
    """Main processing workflow"""
    print("""
================================================================================
    NC ER VISITS - MANUAL DOWNLOAD PROCESSOR
================================================================================

This script processes manually downloaded NC DETECT data into clean .xlsx

⚠️  IF YOU HAVEN'T DOWNLOADED THE FILE YET:
    1. Visit: https://ncdetect.org/annual-ed-visit-trends/
    2. Look for Tableau download icon (⬇️ or ⋯)
    3. Select "Data" or "Crosstab" format
    4. Save to: {download_dir}
    5. Run this script again

================================================================================
    """.format(download_dir=DOWNLOAD_DIR))
    
    # Find downloaded file
    file_path = find_latest_download()
    
    if not file_path:
        print("\n" + "=" * 70)
        print("❌ NO FILE FOUND")
        print("=" * 70)
        print(f"\nPlease download the file first and save it to:")
        print(f"  {DOWNLOAD_DIR}")
        print(f"\nThen run this script again.")
        return 1
    
    # Ask user to confirm
    print(f"\n{'=' * 70}")
    response = input(f"Process this file? (yes/no): ").strip().lower()
    
    if response not in ['yes', 'y']:
        print("❌ Cancelled")
        return 0
    
    # Process the file
    df = load_file(file_path)
    if df is None or df.empty:
        print("❌ Failed to load file or file is empty")
        return 1
    
    df = standardize_columns(df)
    df = filter_nc_counties(df)
    df = clean_data(df)
    
    if df.empty:
        print("\n❌ No data remaining after cleaning")
        return 1
    
    validate_data(df)
    save_excel(df)
    
    print("\n" + "=" * 70)
    print("✅ NC ER VISITS PROCESSING COMPLETE")
    print("=" * 70)
    print(f"\n📁 Output file: {CLEANED_FILE}")
    print(f"📊 Total records: {len(df)}")
    if 'County' in df.columns:
        print(f"🏥 Counties: {len(df['County'].unique())}")
    if 'Year' in df.columns:
        print(f"📅 Years: {', '.join(map(str, sorted(df['Year'].unique())))}")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
