"""
North Carolina ER Visits Data Extractor
Extracts NC-specific data from the AHRQ HCUP detailed dataset we already scraped.
This provides a working solution for NC ER visits data.
"""

import pandas as pd
from pathlib import Path
import json
from datetime import datetime

# ========== CONFIGURATION ==========
HCUP_DETAILED_PATH = Path('data/raw/er_visits_detailed.xlsx')
OUTPUT_DIR = Path('data/state_specific/north_carolina')
OUTPUT_FILE = OUTPUT_DIR / 'nc_er_visits_detailed.xlsx'
METADATA_FILE = OUTPUT_DIR / 'nc_metadata.json'

# NC Counties
NC_COUNTIES = [
    'Alamance', 'Alexander', 'Alleghany', 'Anson', 'Ashe',
    'Beaufort', 'Bertie', 'Bladen', 'Brunswick', 'Buncombe',
    'Burke', 'Cabarrus', 'Caldwell', 'Camden', 'Carteret',
    'Caswell', 'Catawba', 'Chatham', 'Cherokee', 'Chowan',
    'Clay', 'Cleveland', 'Columbus', 'Craven', 'Cumberland',
    'Currituck', 'Dare', 'Davidson', 'Davie', 'Duplin',
    'Durham', 'Edgecombe', 'Forsyth', 'Franklin', 'Gaston',
    'Gates', 'Graham', 'Granville', 'Greene', 'Guilford',
    'Halifax', 'Harnett', 'Haywood', 'Henderson', 'Hertford',
    'Hoke', 'Hyde', 'Iredell', 'Jackson', 'Johnston',
    'Jones', 'Lee', 'Lenoir', 'Lincoln', 'Macon',
    'Madison', 'Martin', 'McDowell', 'Mecklenburg', 'Mitchell',
    'Montgomery', 'Moore', 'Nash', 'New Hanover', 'Northampton',
    'Onslow', 'Orange', 'Pamlico', 'Pasquotank', 'Pender',
    'Perquimans', 'Person', 'Pitt', 'Polk', 'Randolph',
    'Richmond', 'Robeson', 'Rockingham', 'Rowan', 'Rutherford',
    'Sampson', 'Scotland', 'Stanly', 'Stokes', 'Surry',
    'Swain', 'Transylvania', 'Tyrrell', 'Union', 'Vance',
    'Wake', 'Warren', 'Washington', 'Watauga', 'Wayne',
    'Wilkes', 'Wilson', 'Yadkin', 'Yancey'
]

def extract_nc_data():
    """Extract NC data from AHRQ HCUP detailed dataset"""

    print("=" * 70)
    print(" NORTH CAROLINA ER VISITS DATA EXTRACTOR")
    print("=" * 70)
    print()

    # Check if detailed data exists
    if not HCUP_DETAILED_PATH.exists():
        print(f"[ERROR] HCUP detailed data not found at {HCUP_DETAILED_PATH}")
        print("Please run the main scraper first to get detailed data")
        return False

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[OK] Output directory: {OUTPUT_DIR}")

    # Load detailed data
    print(f"[INFO] Loading detailed data from {HCUP_DETAILED_PATH}...")
    df = pd.read_excel(HCUP_DETAILED_PATH, sheet_name=0)
    print(f"[OK] Loaded {len(df):,} rows from detailed dataset")

    # Filter for North Carolina
    print(f"[INFO] Filtering for North Carolina...")
    nc_data = df[df['State'] == 'North Carolina'].copy()

    if nc_data.empty:
        print("[ERROR] No North Carolina data found in detailed dataset")
        return False

    print(f"[OK] Found {len(nc_data):,} rows for North Carolina")

    # Display data summary
    print()
    print("-" * 70)
    print(" DATA SUMMARY")
    print("-" * 70)

    # Year coverage
    years = sorted(nc_data['Year'].unique().tolist())
    print(f"Years covered: {years}")

    # Quarter coverage
    quarters = sorted(nc_data['Quarter'].unique().tolist())
    print(f"Quarters: {quarters}")

    # Types
    if 'Type' in nc_data.columns:
        types = sorted(nc_data['Type'].unique().tolist())
        print(f"Diagnosis types: {len(types)} categories")
        for t in types[:5]:
            count = len(nc_data[nc_data['Type'] == t])
            print(f"  - {t}: {count:,} records")
        if len(types) > 5:
            print(f"  ... and {len(types) - 5} more")

    # Payers
    if 'Payer' in nc_data.columns:
        payers = sorted(nc_data['Payer'].unique().tolist())
        print(f"Payers: {len(payers)} categories")
        # Filter out summary payers
        individual_payers = [p for p in payers if 'Sum' not in str(p) and 'All' not in str(p)]
        print(f"Individual payers: {individual_payers}")

    # Ages
    if 'Age' in nc_data.columns:
        ages = sorted(nc_data['Age'].unique().tolist())
        print(f"Age groups: {ages}")

    # Total visits
    total_visits = int(nc_data['ER_Visits'].sum())
    print(f"Total ER visits: {total_visits:,}")

    # Create summary breakdown by payer
    if 'Payer' in nc_data.columns:
        print()
        print("-" * 70)
        print(" BREAKDOWN BY PAYER (North Carolina)")
        print("-" * 70)

        individual_payers = [p for p in payers if 'Sum' not in str(p) and 'All' not in str(p)]

        for payer in individual_payers:
            payer_data = nc_data[nc_data['Payer'] == payer]
            payer_visits = int(payer_data['ER_Visits'].sum())
            payer_pct = (payer_visits / total_visits) * 100
            print(f"{payer:30s}: {payer_visits:>15,} visits ({payer_pct:>5.1f}%)")

    # Save detailed data
    print()
    print(f"[INFO] Saving detailed data to {OUTPUT_FILE}...")
    nc_data.to_excel(OUTPUT_FILE, index=False)
    print(f"[OK] Saved {len(nc_data):,} rows to {OUTPUT_FILE}")

    # Generate metadata
    metadata = {
        'state': 'NC',
        'state_full': 'North Carolina',
        'source': 'AHRQ HCUP Fast Stats (Federal Data Source)',
        'extraction_date': datetime.now().isoformat(),
        'data_level': 'detailed',
        'dimensions': {
            'rows': len(nc_data),
            'years': years,
            'quarters': quarters,
            'diagnosis_types': len(nc_data['Type'].unique()) if 'Type' in nc_data.columns else 0,
            'payers': len(nc_data['Payer'].unique()) if 'Payer' in nc_data.columns else 0,
            'age_groups': len(nc_data['Age'].unique()) if 'Age' in nc_data.columns else 0
        },
        'summary': {
            'total_er_visits': total_visits,
            'data_source_note': 'Extracted from AHRQ HCUP detailed dataset which aggregates data from NC state reports'
        },
        'counties_included': len(NC_COUNTIES),
        'note': 'AHRQ HCUP provides state-level totals. For county-level NC data, request directly from NC DETECT or NC DHHS'
    }

    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"[OK] Saved metadata to {METADATA_FILE}")

    # Final summary
    print()
    print("=" * 70)
    print(" EXTRACTION COMPLETE")
    print("=" * 70)
    print(f"Output file: {OUTPUT_FILE}")
    print(f"Rows: {len(nc_data):,}")
    print(f"Total ER visits: {total_visits:,}")
    print(f"Data granularity: State × Year × Quarter × Type × Payer × Age")
    print()

    return True

if __name__ == "__main__":
    success = extract_nc_data()
    exit(0 if success else 1)
