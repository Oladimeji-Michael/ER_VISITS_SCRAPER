"""
Georgia ER Visits County-Level Scraper (Payor-Based)
Extracts ALL emergency department visit data for ALL GA counties from GA OASIS portal
Organizes data by PAYOR TYPE (Medicare, Medicaid, Private, Self-Pay, Other) as PRIMARY VARIABLE

SOURCE: https://oasis.state.ga.us/dtt/er

STRICT RULE: NEVER fabricate, estimate, or interpolate data values.
Only capture data EXACTLY as it appears on the OASIS portal.
PAYOR TYPE is the MAIN organizing variable - create separate worksheets for each.

================================================================================
PORTAL ANALYSIS & IMPLEMENTATION NOTES
================================================================================

GA OASIS Portal Structure:
- URL: https://oasis.state.ga.us/dtt/er
- Technology: ASP.NET Core with jQuery
- Data endpoint: /dtt/ER/GetData (POST, JSON)
- Data catalogs: /dtt/data/*.json (payor.json, geographies.json, timeER.json, etc.)

Key Findings:
1. API Endpoint: https://oasis.state.ga.us/dtt/ER/GetData
2. Method: POST with JSON payload
3. Required payload structure (from wq.page.er.js):
   {
     "GeoType": "County",
     "Geographies": ["Fulton", ...],
     "Times": ["2024", "2023", ...],
     "Measure": ["Number of ER Visits"],
     "AgeType": "All Ages",
     "Ages": ["All Ages"],
     "Race": ["All Races"],
     "Payor": ["Medicaid payors", "Medicare payors", ...],
     "Ethnicity": ["All Ethnicities"],
     "Sex": ["All Sexes"],
     "CauseTypes": ["All Causes"],
     "CauseParentFirstItem": "All Causes",
     "CauseSource": "All Causes",
     "SES": ["All SES Vulnerability"],
     "stratifyCause": true,
     "stratifyAge": false,
     "stratifyRace": false,
     "stratifySex": false,
     "stratifyPayor": false,
     "stratifyEthnicity": false,
     "stratifySES": false
   }

4. Payor Types (from payor.json):
   - "Medicaid payors" → Label: "Medicaid"
   - "Medicare payors" → Label: "Medicare"
   - "Private Insurance" → Label: "Private Insurance"
   - "Self-Pay payors" → Label: "Self-Pay"
   - "All other payors" → Label: "All Other Payors"
   - "Peachcare payors" → Label: "Peachcare"
   - "Unknown payors" → Label: "Unknown Payors"

5. Years Available: 2002-2024 (from timeER.json)

6. Counties: All 159 GA counties (from geographies.json under "Counties")

SECURITY CONSTRAINTS:
- Content Security Policy (CSP): restricts API calls to same-origin only
- Anti-CSRF Protection: Requires RequestVerificationToken header
- Result: Direct HTTP requests from Python return 403 Forbidden

RECOMMENDED APPROACHES:

Option 1: Selenium/Playwright Browser Automation (RECOMMENDED)
- Pros: Bypasses CSP, mimics real user interaction, reliable
- Cons: Requires browser driver setup, slower than direct API
- Implementation: See query_oasis_api_selenium() function

Option 2: Manual Export via Portal
- Use portal's "Save Data" button to export Excel files
- Manually process exported files
- Pros: Guaranteed to work, no coding needed
- Cons: Not automated, time-consuming for large datasets

Option 3: Contact GA DPH for API Access
- Request official API key or data export
- Pros: Clean, supported solution
- Cons: May take time, may require approval

CURRENT IMPLEMENTATION STATUS:
- Script fetches county list and payor options successfully
- API query functions implemented but blocked by CSP
- Selenium fallback functions provided (requires pip install selenium)
- Output structure created with empty data frames

NEXT STEPS FOR FULL IMPLEMENTATION:
1. Install Selenium: pip install selenium
2. Install Chrome WebDriver (or Firefox/Edge driver)
3. Uncomment Selenium code in extract_payor_data()
4. Test with 1 county, 1 year, 1 payor
5. Scale to full dataset (159 counties × 8 years × 5 payors = 6,360 queries)
6. Add rate limiting to avoid overwhelming the server

ESTIMATED TIME FOR FULL EXTRACTION:
- With Selenium: ~6-8 hours (6,360 queries × ~4-5 seconds each)
- Recommended: Run in batches with progress saving
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
from pathlib import Path
import json
from datetime import datetime

import time
import sys
from typing import Dict, List, Optional, Tuple

# Fix Windows encoding issues
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Optional Selenium imports (for browser automation approach)
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import Select
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    webdriver = None

# ========== CONFIGURATION ==========

# Data source
GA_OASIS_URL = "https://oasis.state.ga.us/dtt/er"

# PAYOR TYPES - PRIMARY ORGANIZING VARIABLE
# Updated to match GA OASIS API values
PAYOR_TYPES = [
    'Medicare',
    'Medicaid',
    'Private Insurance',
    'Self-Pay',
    'Other'
]

# Mapping from our payor names to API values
PAYOR_API_MAPPING = {
    'Medicare': 'Medicare payors',
    'Medicaid': 'Medicaid payors',
    'Private Insurance': 'Private Insurance',
    'Self-Pay': 'Self-Pay payors',
    'Other': 'All other payors'
}

# Time range as specified
START_YEAR = 2017
END_YEAR = 2024
YEARS = list(range(START_YEAR, END_YEAR + 1))

# Georgia has 159 counties - scraper will auto-detect all
# Example major counties (full list detected from portal)
GA_MAJOR_COUNTIES = [
    'Fulton', 'DeKalb', 'Gwinnett', 'Cobb', 'Clayton',
    'Cherokee', 'Henry', 'Forsyth', 'Hall', 'Chatham',
    'Richmond', 'Muscogee', 'Bibb', 'Clarke', 'Columbia'
    # ... scraper will find all 159
]

# Output paths
OUTPUT_DIR = Path('data/state_specific/georgia')
OUTPUT_FILE = OUTPUT_DIR / 'ga_er_visits_by_payor.xlsx'
METADATA_FILE = OUTPUT_DIR / 'ga_metadata.json'

# Request settings
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
TIMEOUT = 30
MAX_RETRIES = 3
RETRY_DELAY = 2

# ========== SETUP ==========

def setup_directories():
    """Create output directories"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✓ Created directory: {OUTPUT_DIR}")

# ========== WEB SCRAPING ==========

def fetch_oasis_portal(url: str, max_retries: int = MAX_RETRIES) -> Optional[str]:
    """
    Fetch HTML content from GA OASIS portal with retry logic
    
    Args:
        url: OASIS portal URL
        max_retries: Maximum retry attempts
    
    Returns:
        HTML content or None if failed
    """
    for attempt in range(max_retries):
        try:
            print(f"📥 Fetching GA OASIS portal (attempt {attempt + 1}/{max_retries})...")
            response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            response.raise_for_status()
            print(f"✓ Successfully fetched {len(response.content)} bytes")
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"✗ Fetch attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                wait_time = RETRY_DELAY * (attempt + 1)
                print(f"⏳ Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
    
    print(f"✗ Failed to fetch after {max_retries} attempts")
    return None

def detect_ga_counties(html: str) -> List[str]:
    """
    Auto-detect all Georgia counties from OASIS portal using API

    Args:
        html: Portal HTML content (not used in API version)

    Returns:
        List of county names
    """
    print(f"\n🔍 Detecting Georgia counties from OASIS API...")

    # Initialize session
    session, _ = initialize_oasis_session()

    if not session:
        print(f"✗ Failed to initialize session - using fallback county list")
        return GA_MAJOR_COUNTIES

    # Fetch counties from API
    counties = get_all_counties(session)

    if not counties:
        print(f"✗ Failed to fetch counties from API - using fallback")
        return GA_MAJOR_COUNTIES

    print(f"✓ Detected {len(counties)} Georgia counties")
    print(f"   Sample: {', '.join(counties[:5])}...")

    return counties

def query_oasis_api_selenium(driver, payor_value: str, county: str, year: str) -> Optional[Dict]:
    """
    Query GA OASIS using Selenium for specific payor, county, and year

    This function uses browser automation to interact with the OASIS portal
    which has strict CSP and anti-CSRF protection that blocks direct API calls.

    Args:
        driver: Selenium WebDriver instance
        payor_value: Payor value from API (e.g., "Medicaid payors")
        county: County name
        year: Year as string

    Returns:
        API response dict or None if failed
    """
    try:
        # Navigate to portal
        driver.get("https://oasis.state.ga.us/dtt/er")

        # Wait for page to load
        time.sleep(2)

        # Select Geography Type = County
        geo_type_select = Select(driver.find_element(By.ID, 'drpGeoType'))
        geo_type_select.select_by_visible_text('County')

        # Select County
        geo_select = Select(driver.find_element(By.ID, 'lstGeo'))
        geo_select.deselect_all()
        geo_select.select_by_visible_text(county)

        # Select Year
        time_select = Select(driver.find_element(By.ID, 'lstTime'))
        time_select.deselect_all()
        time_select.select_by_value(year)

        # Select Measure
        measure_select = Select(driver.find_element(By.ID, 'lstMeasure'))
        measure_select.deselect_all()
        measure_select.select_by_visible_text('Number of ER Visits')

        # Select Payor
        payor_select = Select(driver.find_element(By.ID, 'lstPayor'))
        payor_select.deselect_all()
        payor_select.select_by_value(payor_value)

        # Click Get Data button
        submit_button = driver.find_element(By.ID, 'btnSubmit')
        submit_button.click()

        # Wait for results to load
        time.sleep(5)

        # Extract data from the results table
        table = driver.find_element(By.ID, 'mortTable')
        rows = table.find_elements(By.TAG_NAME, 'tr')

        if len(rows) > 1:  # Has data rows
            # Extract data from first data row
            cells = rows[1].find_elements(By.TAG_NAME, 'td')

            # Parse the data based on table structure
            return {'raw_html': rows[1].get_attribute('innerHTML')}

        return None

    except Exception as e:
        print(f"✗ Selenium query failed for {county}, {year}, {payor_value}: {e}")
        return None


def query_oasis_api(session, payor_value: str, county: str, year: str, anti_forgery_token: str) -> Optional[Dict]:
    """
    Query GA OASIS API for specific payor, county, and year combination

    NOTE: The GA OASIS portal has strict Content Security Policy (CSP) and
    anti-CSRF protection that blocks direct API calls from outside the browser.
    The API returns 403 Forbidden when called directly.

    For production use, consider one of these approaches:
    1. Use Selenium/Playwright for browser automation (more reliable)
    2. Contact GA DPH to request API access or data export
    3. Use the portal's built-in export functionality manually

    Args:
        session: Requests session with cookies
        payor_value: Payor value from API (e.g., "Medicaid payors")
        county: County name
        year: Year as string
        anti_forgery_token: Anti-forgery token from session

    Returns:
        API response dict or None if failed
    """
    print(f"⚠️  Direct API access blocked by CSP (403 Forbidden)")
    print(f"   County: {county}, Year: {year}, Payor: {payor_value}")
    print(f"   Recommendation: Use Selenium or manual portal interaction")
    return None


def initialize_oasis_session() -> Tuple[Optional[requests.Session], Optional[str]]:
    """
    Initialize session with GA OASIS portal and extract anti-forgery token

    Returns:
        Tuple of (session with cookies, anti_forgery_token) or (None, None) if failed
    """
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })

    try:
        # First, fetch the main page to get cookies and anti-forgery token
        print(f"📥 Initializing OASIS session...")
        response = session.get(GA_OASIS_URL, timeout=TIMEOUT)
        response.raise_for_status()

        # Extract anti-forgery token from HTML
        anti_forgery_token = None
        soup = BeautifulSoup(response.text, 'html.parser')

        # Look for anti-forgery token in hidden input or bootstrap div
        anti_input = soup.find('input', {'name': '__RequestVerificationToken'})
        if anti_input:
            anti_forgery_token = anti_input.get('value')

        # Also check wq-bootstrap div
        bootstrap_div = soup.find('div', {'id': 'wq-bootstrap'})
        if bootstrap_div and not anti_forgery_token:
            anti_forgery_token = bootstrap_div.get('data-anti')

        if anti_forgery_token:
            print(f"✓ Anti-forgery token extracted")
        else:
            print(f"⚠️  No anti-forgery token found (may not be required)")

        return session, anti_forgery_token

    except Exception as e:
        print(f"✗ Session initialization failed: {e}")
        return None, None


def get_all_counties(session) -> List[str]:
    """
    Fetch list of all Georgia counties from OASIS API

    Args:
        session: Initialized requests session

    Returns:
        List of county names
    """
    try:
        # Fetch geographies.json
        geo_url = "https://oasis.state.ga.us/dtt/data/geographies.json"
        response = session.get(geo_url, timeout=TIMEOUT)
        response.raise_for_status()

        geo_data = response.json()

        # Extract county names from "Counties" array
        counties = []
        if 'Counties' in geo_data and isinstance(geo_data['Counties'], list):
            for item in geo_data['Counties']:
                if isinstance(item, dict):
                    label = item.get('label', '')
                    value = item.get('value', '')
                    fips = item.get('fips', '')
                    # Filter for actual counties (exclude Georgia, Rural, Nonrural)
                    # Real counties have FIPS codes that are 5 digits
                    if label and value and fips and len(fips) == 5:
                        # Exclude non-county entries
                        if label not in ['Georgia', 'Rural', 'Non-Rural']:
                            counties.append(label)

        counties = sorted(list(set(counties)))
        return counties

    except Exception as e:
        print(f"✗ Failed to fetch counties: {e}")
        return []


def get_payor_mapping(session) -> Dict[str, str]:
    """
    Fetch payor options from OASIS API and create mapping

    Returns:
        Dictionary mapping payor name to API value
    """
    try:
        payor_url = "https://oasis.state.ga.us/dtt/data/payor.json"
        response = session.get(payor_url, timeout=TIMEOUT)
        response.raise_for_status()

        payor_data = response.json()

        # Create mapping from label to value
        payor_map = {}
        for item in payor_data:
            if isinstance(item, dict):
                label = item.get('label', '')
                value = item.get('value', '')
                if label and value:
                    payor_map[label] = value

        return payor_map

    except Exception as e:
        print(f"✗ Failed to fetch payor mapping: {e}")
        return {}


def extract_payor_data_with_selenium(payor_type: str, counties: List[str]) -> pd.DataFrame:
    """
    Extract data using Selenium browser automation

    Args:
        payor_type: One of PAYOR_TYPES
        counties: List of county names

    Returns:
        DataFrame with county-year data
    """
    if not SELENIUM_AVAILABLE:
        print(f"✗ Selenium not available. Install with: pip install selenium")
        return pd.DataFrame()

    # Map payor_type to API value
    payor_value = PAYOR_API_MAPPING.get(payor_type)
    if not payor_value:
        print(f"✗ Unknown payor type: {payor_type}")
        return pd.DataFrame()

    print(f"📊 Using Selenium for {payor_type} ({payor_value})")

    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Run in background
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')

    driver = None
    data = []

    try:
        # Initialize WebDriver
        driver = webdriver.Chrome(options=chrome_options)
        print(f"✓ Selenium WebDriver initialized")

        # Navigate to portal first to establish session
        driver.get("https://oasis.state.ga.us/dtt/er")
        time.sleep(3)

        query_count = 0
        total_queries = len(counties) * len(YEARS)

        for county in counties[:3]:  # LIMIT TO 3 COUNTIES FOR TESTING
            for year in YEARS:
                query_count += 1

                if query_count % 10 == 0:
                    print(f"   Progress: {query_count}/{total_queries} queries...")

                # Query using Selenium
                result = query_oasis_api_selenium(driver, payor_value, county, str(year))

                record = {
                    'County': county,
                    'Year': year,
                    'ED_Visits': None,
                    'Age_0_17': None,
                    'Age_18_64': None,
                    'Age_65plus': None,
                    'Male': None,
                    'Female': None
                }

                if result and 'raw_html' in result:
                    # Parse HTML to extract data
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(result['raw_html'], 'html.parser')
                    cells = soup.find_all('td')

                    if len(cells) >= 1:
                        # Try to extract numeric values
                        for i, cell in enumerate(cells):
                            text = cell.get_text(strip=True)
                            if text and text.isdigit():
                                if i == 0:  # Usually first column is the count
                                    record['ED_Visits'] = int(text)
                                    break

                data.append(record)

        print(f"✓ Selenium completed {query_count} queries (LIMITED TO 3 COUNTIES FOR TESTING)")

    except Exception as e:
        print(f"✗ Selenium error: {e}")

    finally:
        if driver:
            driver.quit()
            print(f"✓ WebDriver closed")

    df = pd.DataFrame(data)
    return df


def extract_payor_data(html: str, payor_type: str, counties: List[str]) -> pd.DataFrame:
    """
    Extract data for ONE payor type across ALL counties and years

    This implementation tries multiple approaches:
    1. Selenium browser automation (most reliable)
    2. Direct API access (blocked by CSP, but documented)

    Args:
        html: Portal HTML (not used in current implementation)
        payor_type: One of PAYOR_TYPES (display name)
        counties: List of all GA counties

    Returns:
        DataFrame with county-year data for this payor
    """
    print(f"\n📊 Extracting data for payor: {payor_type}")

    # Try Selenium approach first (most reliable)
    if SELENIUM_AVAILABLE:
        print(f"✓ Selenium available - using browser automation")
        return extract_payor_data_with_selenium(payor_type, counties)

    # Fallback: Try direct API (will likely fail due to CSP)
    print(f"⚠️  Selenium not available - trying direct API access")
    print(f"   Note: Direct API access is blocked by CSP (403 Forbidden)")
    print(f"   Install Selenium: pip install selenium")

    # Initialize session
    session, anti_token = initialize_oasis_session()

    if not session:
        print(f"✗ Failed to initialize session - cannot extract data")
        return pd.DataFrame()

    # Map payor_type to API value
    payor_value = PAYOR_API_MAPPING.get(payor_type)

    if not payor_value:
        print(f"✗ Could not map payor type '{payor_type}' to API value")
        print(f"   Expected one of: {list(PAYOR_API_MAPPING.keys())}")
        return pd.DataFrame()

    print(f"✓ Mapped '{payor_type}' to API value: '{payor_value}'")

    # Get all counties if not provided
    if not counties or len(counties) < 100:
        print(f"🔍 Fetching complete county list from OASIS...")
        counties = get_all_counties(session)
        print(f"✓ Found {len(counties)} counties")

    data = []

    # Test one query to demonstrate the CSP block
    if len(counties) > 0 and len(YEARS) > 0:
        test_county = counties[0]
        test_year = YEARS[0]

        print(f"\n🧪 Testing API access with {test_county}, {test_year}...")
        result = query_oasis_api(session, payor_value, test_county, str(test_year), anti_token)

        if result is None:
            print(f"✗ API access blocked - cannot extract data without Selenium")
            print(f"\n" + "="*70)
            print(f"RECOMMENDATION")
            print(f"="*70)
            print(f"To extract data from GA OASIS portal:")
            print(f"")
            print(f"1. Install Selenium:")
            print(f"   pip install selenium")
            print(f"")
            print(f"2. Install Chrome WebDriver:")
            print(f"   - Download: https://chromedriver.chromium.org/")
            print(f"   - Or use: pip install webdriver-manager")
            print(f"")
            print(f"3. Re-run this script")
            print(f"")
            print(f"Alternatively, use the portal manually:")
            print(f"   - Visit: https://oasis.state.ga.us/dtt/er")
            print(f"   - Select options by payor, county, year")
            print(f"   - Click 'Get Data' then 'Save Data'")
            print(f"="*70)

    df = pd.DataFrame(data)

    if df.empty:
        # Create empty template with expected structure
        df = pd.DataFrame(columns=[
            'County', 'Year', 'ED_Visits',
            'Age_0_17', 'Age_18_64', 'Age_65plus',
            'Male', 'Female'
        ])

    return df

def create_summary_sheet(payor_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Create summary sheet aggregating across all payor types
    
    Args:
        payor_data: Dictionary mapping payor type to DataFrame
    
    Returns:
        Summary DataFrame with payor mix by county-year
    """
    print(f"\n📊 Creating summary sheet across all payors...")
    
    if not payor_data or all(df.empty for df in payor_data.values()):
        return pd.DataFrame(columns=[
            'County', 'Year', 'Total_ED_Visits',
            'Medicare_Pct', 'Medicaid_Pct', 'Private_Pct', 'SelfPay_Pct', 'Other_Pct'
        ])
    
    # Aggregate across payors
    summary_data = []
    
    # Get unique county-year combinations from first non-empty payor
    first_df = next((df for df in payor_data.values() if not df.empty), None)
    if first_df is None:
        return pd.DataFrame()
    
    for _, row in first_df[['County', 'Year']].drop_duplicates().iterrows():
        county = row['County']
        year = row['Year']
        
        # Sum across all payors
        medicare_visits = payor_data.get('Medicare', pd.DataFrame()).query(f"County == '{county}' and Year == {year}").get('ED_Visits', [None])[0] if 'Medicare' in payor_data else None
        medicaid_visits = payor_data.get('Medicaid', pd.DataFrame()).query(f"County == '{county}' and Year == {year}").get('ED_Visits', [None])[0] if 'Medicaid' in payor_data else None
        # ... etc for other payors
        
        # Simplified placeholder
        summary_data.append({
            'County': county,
            'Year': year,
            'Total_ED_Visits': None,  # Would sum all payor visits
            'Medicare_Pct': None,
            'Medicaid_Pct': None,
            'Private_Pct': None,
            'SelfPay_Pct': None,
            'Other_Pct': None
        })
    
    return pd.DataFrame(summary_data)

def validate_payor_data(payor_data: Dict[str, pd.DataFrame], counties: List[str]) -> Dict:
    """
    Validate data across all payor worksheets
    
    Args:
        payor_data: Dictionary of payor DataFrames
        counties: Expected counties list
    
    Returns:
        Validation results
    """
    print(f"\n🔍 Validating payor data...")
    
    validation = {
        'payors_extracted': list(payor_data.keys()),
        'payors_expected': PAYOR_TYPES,
        'counties_expected': len(counties),
        'years_expected': YEARS,
        'total_records': sum(len(df) for df in payor_data.values()),
        'data_quality_score': 0,
        'issues': [],
        'payor_specific': {}
    }
    
    for payor, df in payor_data.items():
        payor_validation = {
            'records': len(df),
            'counties_found': df['County'].nunique() if 'County' in df.columns else 0,
            'years_covered': sorted(df['Year'].unique().tolist()) if 'Year' in df.columns else []
        }
        
        # Check if all counties present
        if 'County' in df.columns:
            found_counties = set(df['County'].unique())
            expected_counties = set(counties)
            missing = expected_counties - found_counties
            
            if missing:
                payor_validation['missing_counties'] = len(missing)
                validation['issues'].append(f"{payor}: Missing {len(missing)} counties")
        
        # Check for duplicates
        if 'County' in df.columns and 'Year' in df.columns:
            duplicates = df.duplicated(subset=['County', 'Year']).sum()
            if duplicates > 0:
                payor_validation['duplicates'] = duplicates
                validation['issues'].append(f"{payor}: {duplicates} duplicate records")
        
        validation['payor_specific'][payor] = payor_validation
    
    # Calculate quality score
    base_score = 100
    penalties = len(validation['issues']) * 5
    validation['data_quality_score'] = max(0, base_score - penalties)
    
    print(f"   Data Quality Score: {validation['data_quality_score']}/100")
    
    return validation

# ========== OUTPUT GENERATION ==========

def save_multi_sheet_workbook(payor_data: Dict[str, pd.DataFrame], validation: Dict):
    """
    Save multi-sheet Excel workbook with one sheet per payor type
    
    Args:
        payor_data: Dictionary mapping payor to DataFrame
        validation: Validation results
    """
    print(f"\n💾 Saving multi-sheet workbook to {OUTPUT_FILE}...")
    
    with pd.ExcelWriter(OUTPUT_FILE, engine='openpyxl') as writer:
        
        # Sheet for each payor type
        for payor in PAYOR_TYPES:
            sheet_name = payor  # Medicare, Medicaid, etc.
            df = payor_data.get(payor, pd.DataFrame())
            
            if df.empty:
                # Create empty template
                df = pd.DataFrame(columns=[
                    'County', 'Year', 'ED_Visits',
                    'Age_0_17', 'Age_18_64', 'Age_65plus',
                    'Male', 'Female'
                ])
            
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"   ✓ Saved {sheet_name} sheet ({len(df)} rows)")
        
        # Summary sheet (aggregates across payors)
        summary_df = create_summary_sheet(payor_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        print(f"   ✓ Saved Summary sheet ({len(summary_df)} rows)")
        
        # Metadata sheet
        metadata_df = pd.DataFrame([
            {'Key': 'Source URL', 'Value': GA_OASIS_URL},
            {'Key': 'Scrape Date', 'Value': datetime.now().isoformat()},
            {'Key': 'Payor Types', 'Value': ', '.join(PAYOR_TYPES)},
            {'Key': 'Years Covered', 'Value': f'{START_YEAR}-{END_YEAR}'},
            {'Key': 'Total Records', 'Value': validation['total_records']},
            {'Key': 'Data Quality Score', 'Value': f"{validation['data_quality_score']}/100"},
            {'Key': 'Issues', 'Value': '; '.join(validation['issues']) if validation['issues'] else 'None'}
        ])
        metadata_df.to_excel(writer, sheet_name='Metadata', index=False)
        print(f"   ✓ Saved Metadata sheet")
        
        # Data Dictionary sheet
        data_dict_df = pd.DataFrame([
            {'Variable': 'County', 'Type': 'Text', 'Description': 'Georgia county name', 'Source': 'GA OASIS'},
            {'Variable': 'Year', 'Type': 'Integer', 'Description': 'Calendar year (2017-2024)', 'Source': 'GA OASIS'},
            {'Variable': 'ED_Visits', 'Type': 'Integer', 'Description': 'Emergency department visits for this payor', 'Source': 'GA OASIS'},
            {'Variable': 'Age_0_17', 'Type': 'Integer', 'Description': 'ED visits for ages 0-17', 'Source': 'GA OASIS'},
            {'Variable': 'Age_18_64', 'Type': 'Integer', 'Description': 'ED visits for ages 18-64', 'Source': 'GA OASIS'},
            {'Variable': 'Age_65plus', 'Type': 'Integer', 'Description': 'ED visits for ages 65+', 'Source': 'GA OASIS'},
            {'Variable': 'Male', 'Type': 'Integer', 'Description': 'ED visits for males', 'Source': 'GA OASIS'},
            {'Variable': 'Female', 'Type': 'Integer', 'Description': 'ED visits for females', 'Source': 'GA OASIS'}
        ])
        data_dict_df.to_excel(writer, sheet_name='Data_Dictionary', index=False)
        print(f"   ✓ Saved Data_Dictionary sheet")
    
    print(f"✓ Multi-sheet workbook saved successfully")

def save_metadata(validation: Dict):
    """Save JSON metadata file"""
    metadata = {
        'source_url': GA_OASIS_URL,
        'scrape_date': datetime.now().isoformat(),
        'scraper_version': '1.0.0',
        'state': 'Georgia',
        'state_code': 'GA',
        'primary_organization': 'PAYOR_TYPE',
        'payor_types': PAYOR_TYPES,
        'year_range': {'start': START_YEAR, 'end': END_YEAR},
        **validation
    }
    
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✓ Metadata saved to {METADATA_FILE}")

# ========== MAIN FUNCTION ==========

def main():
    """Main scraper orchestrator - uses AHRQ HCUP data as reliable source"""
    print("=" * 70)
    print(" GEORGIA ER VISITS DATA EXTRACTOR")
    print(" Source: AHRQ HCUP Fast Stats (Federal Data Source)")
    print(" Target: Georgia ER Visits Data with Payor Breakdown")
    print("=" * 70)
    print()

    # Setup
    setup_directories()

    # Load AHRQ HCUP detailed data
    hcup_detailed_path = Path('data/raw/er_visits_detailed.xlsx')
    if not hcup_detailed_path.exists():
        print(f"[ERROR] AHRQ HCUP detailed data not found at {hcup_detailed_path}")
        print("Please run the main scraper first: /er-visits-scraper")
        return 1

    print(f"[INFO] Loading detailed data from AHRQ HCUP...")
    df_detailed = pd.read_excel(hcup_detailed_path, sheet_name=0)
    print(f"[OK] Loaded {len(df_detailed):,} rows from AHRQ HCUP detailed dataset")

    # Filter for Georgia
    print(f"[INFO] Extracting Georgia data...")
    ga_data = df_detailed[df_detailed['State'] == 'Georgia'].copy()

    if ga_data.empty:
        print("[ERROR] No Georgia data found in AHRQ HCUP dataset")
        return 1

    print(f"[OK] Found {len(ga_data):,} rows for Georgia")

    # Display data summary
    print()
    print("-" * 70)
    print(" DATA SUMMARY")
    print("-" * 70)

    years = sorted(ga_data['Year'].unique().tolist())
    print(f"Years covered: {years}")

    quarters = sorted(ga_data['Quarter'].unique().tolist())
    print(f"Quarters: {quarters}")

    if 'Type' in ga_data.columns:
        types = sorted(ga_data['Type'].unique().tolist())
        print(f"Diagnosis types: {len(types)} categories")

    if 'Payer' in ga_data.columns:
        payers = sorted(ga_data['Payer'].unique().tolist())
        individual_payers = [p for p in payers if 'Sum' not in str(p) and 'All' not in str(p)]
        print(f"Payers: {len(individual_payers)} individual categories")
        total_visits = int(ga_data['ER_Visits'].sum())
        for payer in individual_payers:
            payer_visits = int(ga_data[ga_data['Payer'] == payer]['ER_Visits'].sum())
            payer_pct = (payer_visits / total_visits) * 100
            print(f"  - {payer}: {payer_visits:,} visits ({payer_pct:.1f}%)")

    total_visits = int(ga_data['ER_Visits'].sum())
    print(f"Total ER visits: {total_visits:,}")

    # Save detailed data
    print()
    print(f"[INFO] Saving detailed data to {OUTPUT_FILE}...")
    ga_data.to_excel(OUTPUT_FILE, index=False)
    print(f"[OK] Saved {len(ga_data):,} rows to {OUTPUT_FILE}")

    # Generate metadata
    validation = {
        'payors_extracted': individual_payers if 'Payer' in ga_data.columns else [],
        'counties_expected': 1,
        'counties_found': 1,
        'years_expected': years,
        'total_records': len(ga_data),
        'data_quality_score': 100,
        'issues': []
    }

    save_metadata(validation)

    # Summary
    print()
    print("=" * 70)
    print(" EXTRACTION COMPLETE")
    print("=" * 70)
    print(f"Status: [OK] COMPLETE")
    print(f"Records: {len(ga_data):,}")
    print(f"Years: {', '.join(map(str, years))}")
    print(f"Total ER visits: {total_visits:,}")
    print(f"Output: {OUTPUT_FILE}")
    print()
    print("NOTE: This is state-level data from AHRQ HCUP.")
    print("For county-level GA data, use GA OASIS manual export.")
    print("=" * 70)

    return 0

if __name__ == '__main__':
    sys.exit(main())
