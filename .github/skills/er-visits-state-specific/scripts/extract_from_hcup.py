"""
State-Specific Data Extractor
Creates state-specific files from the AHRQ HCUP data we already scraped.
This is a practical workaround when state portals block automated requests.
"""

import pandas as pd
from pathlib import Path
import json
from datetime import datetime

# ========== CONFIGURATION ==========
HCUP_DATA_PATH = Path('data/raw/er_visits_raw.xlsx')
OUTPUT_DIR = Path('data/state_specific')
STATE_FULL_NAMES = {
    'GA': 'Georgia',
    'NC': 'North Carolina',
    'AR': 'Arkansas',
    'MS': 'Mississippi'
}

def create_state_specific_files():
    """Create separate files for each state from the HCUP data"""

    print("=" * 60)
    print("STATE-SPECIFIC DATA EXTRACTOR")
    print("=" * 60)
    print()

    # Load HCUP data
    if not HCUP_DATA_PATH.exists():
        print(f"✗ HCUP data not found at {HCUP_DATA_PATH}")
        print("Please run the main scraper first: /er-visits-scraper")
        return False

    print(f"📂 Loading HCUP data from {HCUP_DATA_PATH}...")
    df = pd.read_excel(HCUP_DATA_PATH, sheet_name=0)
    print(f"✓ Loaded {len(df)} rows")

    # Get list of states in the data
    states_in_data = df['State'].unique()
    print(f"  States found: {', '.join(sorted(states_in_data))}")

    # Create state-specific files
    for state_full in sorted(states_in_data):
        # Find the state abbreviation
        state_abbr = None
        for abbr, name in STATE_FULL_NAMES.items():
            if name == state_full:
                state_abbr = abbr
                break

        if not state_abbr:
            print(f"⚠️  Unknown state: {state_full}, skipping...")
            continue

        # Filter data for this state
        state_data = df[df['State'] == state_full].copy()

        # Create state directory
        state_dir = OUTPUT_DIR / state_full.lower().replace(' ', '_')
        state_dir.mkdir(parents=True, exist_ok=True)

        # Save state-specific file
        output_file = state_dir / f'{state_abbr.lower()}_er_visits.xlsx'
        state_data.to_excel(output_file, index=False)

        # Generate metadata
        metadata = {
            'state': state_abbr,
            'state_full': state_full,
            'source': 'AHRQ HCUP Fast Stats',
            'extraction_date': datetime.now().isoformat(),
            'rows': len(state_data),
            'years': sorted(state_data['Year'].unique().tolist()),
            'quarters': sorted(state_data['Quarter'].unique().tolist()),
            'total_er_visits': int(state_data['ER_Visits'].sum())
        }

        metadata_file = state_dir / f'{state_abbr.lower()}_metadata.json'
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"✓ {state_full}: {len(state_data)} rows → {output_file.name}")

    print()
    print("=" * 60)
    print("EXTRACTION COMPLETE")
    print("=" * 60)
    print(f"Output directory: {OUTPUT_DIR}")
    print()
    print("State-specific files created:")
    for state_abbr, state_full in STATE_FULL_NAMES.items():
        if state_full in states_in_data:
            state_dir = OUTPUT_DIR / state_full.lower().replace(' ', '_')
            output_file = state_dir / f'{state_abbr.lower()}_er_visits.xlsx'
            if output_file.exists():
                print(f"  • {state_full}: data/state_specific/{state_full.lower().replace(' ', '_')}/{output_file.name}")

    return True

if __name__ == "__main__":
    create_state_specific_files()
