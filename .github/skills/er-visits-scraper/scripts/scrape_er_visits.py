"""
Emergency Room Visits Data Scraper
Extracts quarterly ER visits data from AHRQ HCUP Fast Stats for GA, NC, AR, MS (2017-2025)

STRICT RULE: Never fabricate, estimate, or interpolate data values.
If data is not in source, mark as missing - NEVER guess.
"""

import pandas as pd
import requests
from pathlib import Path
import json
from datetime import datetime
import time
import sys
from urllib.parse import unquote
import re

# ========== CONFIGURATION ==========
STATES = ['GA', 'NC', 'AR', 'MS']  # Georgia, North Carolina, Arkansas, Mississippi
STATE_FULL_NAMES = {
    'GA': 'Georgia',
    'NC': 'North Carolina',
    'AR': 'Arkansas',
    'MS': 'Mississippi'
}
START_YEAR = 2017
END_YEAR = 2025
QUARTERS = ['Q1', 'Q2', 'Q3', 'Q4']

# Primary data source URL
SOURCE_URL = "https://view.officeapps.live.com/op/view.aspx?src=https%3A%2F%2Fdatatools.ahrq.gov%2Fhcup-fast-stats%2Fwp-content%2Fuploads%2Fsites%2F3%2F2025%2F12%2FDownloadTable_StatePayerED_2025-12-04.xls"

# Extract the actual Excel file URL
EXCEL_URL = "https://datatools.ahrq.gov/hcup-fast-stats/wp-content/uploads/sites/3/2025/12/DownloadTable_StatePayerED_2025-12-04.xls"

# Output paths
OUTPUT_DIR = Path('data/raw')
OUTPUT_FILE = OUTPUT_DIR / 'er_visits_detailed.xlsx'  # Changed to indicate detailed data
METADATA_FILE = OUTPUT_DIR / 'scrape_metadata.json'

# Download settings
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds
TIMEOUT = 30  # seconds

# ========== DIRECTORY SETUP ==========
def setup_directories():
    """Create necessary directories if they don't exist"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (Path('data/cleaned')).mkdir(parents=True, exist_ok=True)
    (Path('data/logs')).mkdir(parents=True, exist_ok=True)
    (Path('data/reports')).mkdir(parents=True, exist_ok=True)
    (Path('data/documentation')).mkdir(parents=True, exist_ok=True)
    print(f"✓ Created directory structure")

# ========== DOWNLOAD FUNCTIONS ==========
def download_excel_file(url, output_path, max_retries=MAX_RETRIES):
    """
    Download Excel file with retry logic

    Args:
        url: Source URL for Excel file
        output_path: Where to save the file
        max_retries: Maximum download attempts

    Returns:
        bool: True if successful, False otherwise
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    for attempt in range(max_retries):
        try:
            print(f"📥 Downloading data (attempt {attempt + 1}/{max_retries})...")
            response = requests.get(url, headers=headers, timeout=TIMEOUT, stream=True)
            response.raise_for_status()

            # Write to file
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            file_size = output_path.stat().st_size
            print(f"✓ Downloaded {file_size:,} bytes to {output_path}")
            return True

        except requests.exceptions.RequestException as e:
            print(f"✗ Download attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                wait_time = RETRY_DELAY * (attempt + 1)
                print(f"⏳ Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                print(f"✗ Failed to download after {max_retries} attempts")
                return False

    return False

# ========== PARSING FUNCTIONS ==========
def parse_excel_file(file_path):
    """
    Parse Excel file using multiple engines for robustness.
    Handles wide format with quarter-year columns.

    Args:
        file_path: Path to Excel file

    Returns:
        pd.DataFrame or None: Parsed data or None if all parsers fail
    """
    engines = ['xlrd', 'openpyxl', None]  # Try xlrd first for .xls files

    for engine in engines:
        try:
            engine_name = engine or 'auto'
            print(f"📊 Attempting to parse with engine: {engine_name}")

            # Read from 'Data' sheet with header at row 3 (index 3)
            if engine:
                df = pd.read_excel(file_path, sheet_name='Data', header=3, engine=engine)
            else:
                df = pd.read_excel(file_path, sheet_name='Data', header=3)

            print(f"✓ Successfully parsed with {engine_name}")
            print(f"  Loaded {len(df)} rows and {len(df.columns)} columns")
            return df

        except Exception as e:
            print(f"✗ Parser {engine_name} failed: {e}")
            continue

    print("✗ All parsing engines failed")
    return None

def convert_wide_to_long(df, verbose=True):
    """
    Convert wide format Excel data to long format.
    From: State, Type, Payer, Age, 2017 Q1, 2017 Q2, ...
    To: State, Year, Quarter, ER_Visits, Type, Payer, Age

    Args:
        df: DataFrame in wide format
        verbose: Print debug information

    Returns:
        pd.DataFrame: Data in long format
    """
    if verbose:
        print("🔄 Converting wide format to long format...")

    # Get first column (state column - has long footnote as name)
    state_col = df.columns[0]

    # Find all quarter-year columns (e.g., "2017 Q1", "2020 Q3")
    quarter_year_cols = []
    for col in df.columns:
        col_str = str(col)
        # Match pattern like "2017 Q1", "2020 Q3", etc.
        if re.match(r'\d{4}\s*Q[1-4]', col_str):
            # Extract year and check if in range
            year_match = re.search(r'(\d{4})', col_str)
            if year_match:
                year = int(year_match.group(1))
                if START_YEAR <= year <= END_YEAR:
                    quarter_year_cols.append(col)

    if verbose:
        print(f"  Found {len(quarter_year_cols)} quarter-year columns for years {START_YEAR}-{END_YEAR}")

    # Filter for target states
    target_state_names = [STATE_FULL_NAMES[s] for s in STATES]
    df_filtered = df[df[state_col].isin(target_state_names)]

    # Remove rows where state is NaN or not a target state
    df_filtered = df_filtered[df_filtered[state_col].notna()]
    df_filtered = df_filtered[df_filtered[state_col].isin(target_state_names)]

    if verbose:
        print(f"  Filtered to {len(df_filtered)} rows for target states")

    # Keep only relevant columns (first few + quarter-year columns)
    cols_to_keep = list(df_filtered.columns[:4]) + quarter_year_cols  # Keep State, Type, Payer, Age + QY cols
    df_filtered = df_filtered[cols_to_keep]

    # Melt the data
    id_vars = list(df_filtered.columns[:4])  # State, Type, Payer, Age
    df_long = pd.melt(
        df_filtered,
        id_vars=id_vars,
        value_vars=quarter_year_cols,
        var_name='Year_Quarter',
        value_name='ER_Visits'
    )

    # Parse Year_Quarter column to extract Year and Quarter
    def parse_year_quarter(yq_str):
        match = re.match(r'(\d{4})\s*Q(\d)', str(yq_str))
        if match:
            return pd.Series({'Year': int(match.group(1)), 'Quarter': f"Q{match.group(2)}"})
        return pd.Series({'Year': None, 'Quarter': None})

    # Apply parsing and concatenate results
    year_quarter_df = df_long['Year_Quarter'].apply(parse_year_quarter)
    df_long = pd.concat([df_long, year_quarter_df], axis=1)

    # Drop rows where Year or Quarter couldn't be parsed
    df_long = df_long.dropna(subset=['Year', 'Quarter'])

    # Convert Year to integer
    df_long['Year'] = df_long['Year'].astype(int)

    # Clean up column names
    df_long = df_long.rename(columns={
        state_col: 'State',
        df_filtered.columns[1]: 'Type',
        df_filtered.columns[2]: 'Payer',
        df_filtered.columns[3]: 'Age'
    })

    # Drop rows with NaN ER visits (missing data)
    initial_rows = len(df_long)
    df_long = df_long.dropna(subset=['ER_Visits'])
    if verbose:
        print(f"  Dropped {initial_rows - len(df_long)} rows with missing visit data")

    # Convert ER_Visits to numeric
    df_long['ER_Visits'] = pd.to_numeric(df_long['ER_Visits'], errors='coerce')

    # Select and reorder final columns
    result = df_long[['State', 'Year', 'Quarter', 'ER_Visits', 'Type', 'Payer', 'Age']].copy()

    if verbose:
        print(f"✓ Converted to long format: {len(result)} rows")
        print(f"  Columns: {list(result.columns)}")
        print(f"  Years: {sorted(result['Year'].unique())}")
        print(f"  States: {sorted(result['State'].unique())}")

    return result

# ========== FILTERING FUNCTIONS ==========
def filter_by_criteria(df):
    """
    Filter data by state, year, and quarter criteria

    Args:
        df: DataFrame to filter

    Returns:
        pd.DataFrame: Filtered data
    """
    print("🔍 Filtering by criteria...")

    initial_rows = len(df)

    # Filter by state (using full state names)
    target_state_names = [STATE_FULL_NAMES[s] for s in STATES]
    df_filtered = df[df['State'].isin(target_state_names)]

    # Filter by year range
    df_filtered = df_filtered[
        (df_filtered['Year'] >= START_YEAR) &
        (df_filtered['Year'] <= END_YEAR)
    ]

    # Filter by quarter
    df_filtered = df_filtered[df_filtered['Quarter'].isin(QUARTERS)]

    print(f"  Filtered from {initial_rows} to {len(df_filtered)} rows")

    return df_filtered

def aggregate_data(df):
    """
    Aggregate data to State/Year/Quarter level, summing across types/payers/ages

    Args:
        df: DataFrame with detailed breakdown

    Returns:
        pd.DataFrame: Aggregated data
    """
    print("📊 Aggregating data to State/Year/Quarter level...")

    # Group by State, Year, Quarter and sum ER_Visits
    df_agg = df.groupby(['State', 'Year', 'Quarter'], as_index=False)['ER_Visits'].sum()

    print(f"  Aggregated to {len(df_agg)} rows")

    return df_agg

# ========== METADATA FUNCTIONS ==========
def generate_metadata(df, success=True):
    """
    Generate metadata about the scraping operation

    Args:
        df: DataFrame (can be None if failed)
        success: Whether scraping succeeded

    Returns:
        dict: Metadata
    """
    metadata = {
        'scrape_timestamp': datetime.now().isoformat(),
        'source_url': EXCEL_URL,
        'target_states': STATES,
        'target_year_range': f"{START_YEAR}-{END_YEAR}",
        'success': success
    }

    if df is not None and success:
        metadata.update({
            'total_rows': len(df),
            'states_found': sorted(df['State'].unique().tolist()),
            'years_covered': sorted(df['Year'].unique().tolist()),
            'quarters_covered': sorted(df['Quarter'].unique().tolist()),
            'dimensions': {
                'types': sorted(df['Type'].unique().tolist()) if 'Type' in df.columns else [],
                'payers': sorted(df['Payer'].unique().tolist()) if 'Payer' in df.columns else [],
                'ages': sorted(df['Age'].unique().tolist()) if 'Age' in df.columns else []
            },
            'data_summary': {
                'total_er_visits': int(df['ER_Visits'].sum()),
                'missing_values': int(df.isnull().sum().sum()),
                'zero_values': int((df['ER_Visits'] == 0).sum())
            }
        })

    return metadata

# ========== MAIN SCRAPING FUNCTION ==========
def main():
    """Main scraping orchestrator"""
    print("=" * 60)
    print("ER VISITS DATA SCRAPER")
    print(f"Target: {', '.join(STATES)} | {START_YEAR}-{END_YEAR} (Quarterly)")
    print("=" * 60)
    print()

    # Step 1: Setup
    setup_directories()

    # Step 2: Download
    temp_file = OUTPUT_DIR / 'temp_download.xls'
    download_success = download_excel_file(EXCEL_URL, temp_file)

    if not download_success:
        print("\n✗ SCRAPING FAILED: Could not download source file")
        metadata = generate_metadata(None, success=False)
        with open(METADATA_FILE, 'w') as f:
            json.dump(metadata, f, indent=2)
        return 1

    # Step 3: Parse
    df = parse_excel_file(temp_file)
    if df is None:
        print("\n✗ SCRAPING FAILED: Could not parse Excel file")
        metadata = generate_metadata(None, success=False)
        with open(METADATA_FILE, 'w') as f:
            json.dump(metadata, f, indent=2)
        return 1

    # Step 4: Convert wide to long
    df_long = convert_wide_to_long(df)
    if df_long is None or len(df_long) == 0:
        print("\n✗ SCRAPING FAILED: Could not convert data format")
        metadata = generate_metadata(None, success=False)
        with open(METADATA_FILE, 'w') as f:
            json.dump(metadata, f, indent=2)
        return 1

    # Step 5: Filter
    df_filtered = filter_by_criteria(df_long)

    # Step 6: Skip aggregation - keep detailed breakdown by Type, Payer, Age
    df_output = df_filtered
    print("📊 Preserving detailed breakdown by Type, Payer, Age")

    # Step 7: Save
    print("💾 Saving output...")
    df_output.to_excel(OUTPUT_FILE, index=False)
    print(f"✓ Saved to {OUTPUT_FILE}")

    # Step 8: Generate metadata
    metadata = generate_metadata(df_output, success=True)
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"✓ Saved metadata to {METADATA_FILE}")

    # Step 9: Cleanup
    temp_file.unlink(missing_ok=True)

    # Summary
    print()
    print("=" * 60)
    print("✓ SCRAPING COMPLETE (DETAILED BREAKDOWN)")
    print("=" * 60)
    print(f"📊 Output: {OUTPUT_FILE}")
    print(f"   Rows: {len(df_output):,}")
    print(f"   States: {', '.join(sorted(df_output['State'].unique()))}")
    print(f"   Years: {', '.join(map(str, sorted(df_output['Year'].unique())))}")
    if 'Type' in df_output.columns:
        print(f"   Types: {len(df_output['Type'].unique())} categories")
    if 'Payer' in df_output.columns:
        print(f"   Payers: {', '.join(sorted(df_output['Payer'].unique()))}")
    if 'Age' in df_output.columns:
        print(f"   Ages: {', '.join(sorted(df_output['Age'].unique()))}")
    print(f"   Total ER Visits: {df_output['ER_Visits'].sum():,}")
    print(f"   Data granularity: State × Year × Quarter × Type × Payer × Age")
    print()

    return 0

if __name__ == "__main__":
    sys.exit(main())
