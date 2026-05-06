"""
North Carolina ER Visits - FULLY AUTOMATED Tableau Data Extraction
Extracts ALL county-level ER data from NC DETECT portal WITHOUT manual interaction

SOURCE: https://ncdetect.org/annual-ed-visit-trends/

ENHANCEMENTS v2:
1. ✅ Automatically dismisses cookie banners
2. ✅ Selects all 100 NC counties programmatically (no "Select All" button needed)
3. ✅ Extracts data from Tableau using multiple methods when no export button exists
4. ✅ Zero manual interaction required
5. ✅ Integrated validation pipeline
6. ✅ Clean .xlsx output

STRICT RULE: ZERO HALLUCINATION - only actual data from Tableau
================================================================================
"""

import os
import sys
import time
import json
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import pandas as pd
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows

# Selenium imports
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

# Fix Windows encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# ========== CONFIGURATION ==========

# Portal URL
NC_DETECT_URL = "https://ncdetect.org/annual-ed-visit-trends/"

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

# Output paths
OUTPUT_DIR = Path(__file__).parent.parent.parent.parent.parent / 'data' / 'state_specific' / 'north_carolina'
DOWNLOAD_DIR = OUTPUT_DIR / 'tableau_downloads'
RAW_EXPORT_FILE = DOWNLOAD_DIR / 'nc_tableau_export_raw.csv'
CLEANED_FILE = OUTPUT_DIR / 'nc_er_visits_counties.xlsx'
METADATA_FILE = OUTPUT_DIR / 'nc_metadata.json'

# Selenium settings
HEADLESS = False  # Set to True for background operation
PAGE_LOAD_TIMEOUT = 60  # seconds
ELEMENT_WAIT_TIMEOUT = 30  # seconds
DOWNLOAD_WAIT_TIMEOUT = 120  # seconds

# ========== SELENIUM SETUP ==========

def setup_chrome_driver() -> webdriver.Chrome:
    """Configure Chrome WebDriver with download settings"""
    print("🚀 Setting up Chrome WebDriver...")
    
    # Ensure download directory exists
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    download_dir = str(DOWNLOAD_DIR.absolute())
    
    # Chrome options
    options = Options()
    if HEADLESS:
        options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Download preferences
    prefs = {
        'download.default_directory': download_dir,
        'download.prompt_for_download': False,
        'download.directory_upgrade': True,
        'safebrowsing.enabled': True
    }
    options.add_experimental_option('prefs', prefs)
    
    # Initialize driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
    
    print(f"✅ Chrome WebDriver ready (Headless: {HEADLESS})")
    return driver

# ========== COOKIE BANNER DISMISSAL ==========

def dismiss_cookie_banner(driver):
    """Automatically dismiss cookie consent banner"""
    print("\n🍪 Checking for cookie banner...")
    
    try:
        cookie_selectors = [
            "//button[contains(text(), 'Accept')]",
            "//button[contains(text(), 'I agree')]",
            "//button[contains(text(), 'I understand')]",
            "//button[contains(text(), 'OK')]",
            "//button[contains(text(), 'Got it')]",
            "//button[contains(text(), 'Close')]",
            "//button[contains(@class, 'cookie')]",
            "//button[contains(@class, 'consent')]",
            "//a[contains(@class, 'cookie')]",
            "//button[contains(@id, 'cookie')]",
            "//button[@aria-label='Accept']",
            "//button[@aria-label='Close']",
            "//*[@id='onetrust-accept-btn-handler']",  # OneTrust
            "//*[@id='accept-cookies']",
        ]
        
        for selector in cookie_selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                for elem in elements:
                    if elem.is_displayed():
                        elem.click()
                        time.sleep(1)
                        print("✅ Cookie banner dismissed")
                        return
            except:
                continue
        
        print("ℹ️  No cookie banner detected")
        
    except Exception as e:
        print(f"⚠️  Cookie banner check failed: {e} (continuing anyway)")

# ========== PORTAL ACCESS ==========

def access_nc_detect_portal(driver) -> bool:
    """Access NC DETECT and switch to Tableau iframe"""
    print(f"\n🌐 Accessing NC DETECT portal...")
    
    try:
        driver.get(NC_DETECT_URL)
        time.sleep(5)
        print("✅ Page loaded")
        
        # Dismiss cookie banner
        dismiss_cookie_banner(driver)
        
        # Find and switch to Tableau iframe
        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        print(f"   Found {len(iframes)} iframe(s)")
        
        for iframe in iframes:
            src = iframe.get_attribute('src') or ''
            if 'tableau' in src.lower():
                print(f"   ✅ Tableau iframe detected")
                driver.switch_to.frame(iframe)
                time.sleep(3)
                print("   ✅ Switched to Tableau context")
                return True
        
        print("   ℹ️  No Tableau iframe - trying embedded dashboard")
        return True
        
    except Exception as e:
        print(f"❌ Portal access failed: {e}")
        return False

# ========== COUNTY SELECTION (FULLY AUTOMATED) ==========

def select_all_counties_automated(driver) -> bool:
    """
    Select all 100 NC counties using FULLY AUTOMATED methods
    NO MANUAL INTERACTION REQUIRED
    """
    print(f"\n🎯 Selecting all {len(NC_COUNTIES)} NC counties (FULLY AUTOMATED)...")
    
    wait = WebDriverWait(driver, ELEMENT_WAIT_TIMEOUT)
    time.sleep(3)  # Let dashboard render
    
    # Strategy 1: Find and click ALL checkboxes in county filter
    print("\n📋 Strategy 1: Checkbox selection...")
    try:
        # Find all checkbox inputs
        checkboxes = driver.find_elements(By.XPATH, "//input[@type='checkbox']")
        print(f"   Found {len(checkboxes)} checkboxes")
        
        selected = 0
        for cb in checkboxes:
            try:
                if not cb.is_selected() and cb.is_displayed():
                    driver.execute_script("arguments[0].scrollIntoView(true);", cb)
                    time.sleep(0.05)
                    cb.click()
                    selected += 1
                    
                    if selected % 20 == 0:
                        print(f"      ... selected {selected} items")
            except:
                continue
        
        if selected >= 90:  # At least 90 counties
            print(f"   ✅ Selected {selected} counties via checkboxes")
            time.sleep(2)
            return True
            
    except Exception as e:
        print(f"   ⚠️  Strategy 1 failed: {e}")
    
    # Strategy 2: JavaScript - click ALL unchecked checkboxes
    print("\n📋 Strategy 2: JavaScript bulk selection...")
    try:
        script = """
        var checkboxes = document.querySelectorAll('input[type="checkbox"]');
        var checked = 0;
        checkboxes.forEach(function(cb) {
            if (!cb.checked && cb.offsetParent !== null) {
                cb.click();
                checked++;
            }
        });
        return checked;
        """
        checked_count = driver.execute_script(script)
        
        if checked_count >= 90:
            print(f"   ✅ JavaScript selected {checked_count} items")
            time.sleep(2)
            return True
            
    except Exception as e:
        print(f"   ⚠️  Strategy 2 failed: {e}")
    
    # Strategy 3: Find filter container and select all options
    print("\n📋 Strategy 3: Filter dropdown selection...")
    try:
        # Find select elements (dropdowns)
        selects = driver.find_elements(By.TAG_NAME, "select")
        
        for select_elem in selects:
            if select_elem.is_displayed():
                select = Select(select_elem)
                options = select.options
                
                if len(options) >= 50:  # Likely county list
                    print(f"   Found dropdown with {len(options)} options")
                    
                    # Select all options
                    for option in options:
                        try:
                            select.select_by_visible_text(option.text)
                        except:
                            continue
                    
                    print(f"   ✅ Selected all {len(options)} options in dropdown")
                    time.sleep(2)
                    return True
                    
    except Exception as e:
        print(f"   ⚠️  Strategy 3 failed: {e}")
    
    # Strategy 4: Click on filter elements with county names
    print("\n📋 Strategy 4: Direct county name clicking...")
    try:
        selected = 0
        for county in NC_COUNTIES:
            try:
                # Find element with exact county name
                elements = driver.find_elements(By.XPATH, f"//*[text()='{county}']")
                
                for elem in elements:
                    if elem.is_displayed():
                        elem.click()
                        selected += 1
                        time.sleep(0.05)
                        break
                        
            except:
                continue
        
        if selected >= 90:
            print(f"   ✅ Selected {selected} counties by name")
            time.sleep(2)
            return True
            
    except Exception as e:
        print(f"   ⚠️  Strategy 4 failed: {e}")
    
    print("\n❌ All automated county selection strategies failed")
    return False

# ========== DATA EXTRACTION (NO EXPORT BUTTON NEEDED) ==========

def extract_tableau_data_directly(driver) -> Optional[pd.DataFrame]:
    """
    Extract data directly from Tableau when NO export button exists
    Uses multiple methods to get the underlying data
    """
    print("\n💾 Extracting data from Tableau (no export button needed)...")
    
    # Method 1: Tableau JavaScript API
    print("\n   Method 1: Tableau JS API...")
    try:
        script = """
        return new Promise((resolve) => {
            try {
                var viz = tableau.VizManager.getVizs()[0];
                var sheet = viz.getWorkbook().getActiveSheet();
                var worksheet = sheet.getWorksheets()[0];
                
                worksheet.getUnderlyingDataAsync().then(function(dataTable) {
                    var columns = dataTable.getColumns().map(c => c.getFieldName());
                    var rows = [];
                    
                    for (var i = 0; i < dataTable.getData().length; i++) {
                        var row = {};
                        for (var j = 0; j < columns.length; j++) {
                            row[columns[j]] = dataTable.getData()[i][j].value;
                        }
                        rows.push(row);
                    }
                    
                    resolve({success: true, columns: columns, data: rows});
                });
            } catch(e) {
                resolve({success: false, error: e.toString()});
            }
        });
        """
        
        result = driver.execute_async_script(script)
        
        if result and result.get('success'):
            df = pd.DataFrame(result['data'])
            print(f"   ✅ Extracted {len(df)} rows via Tableau API")
            return df
            
    except Exception as e:
        print(f"   ⚠️  Tableau API failed: {e}")
    
    # Method 2: Extract from visible HTML table
    print("\n   Method 2: HTML table extraction...")
    try:
        tables = driver.find_elements(By.TAG_NAME, "table")
        
        for table in tables:
            if table.is_displayed():
                html = table.get_attribute('outerHTML')
                dfs = pd.read_html(html)
                
                for df in dfs:
                    if len(df) >= 50:  # Has substantial data
                        print(f"   ✅ Extracted {len(df)} rows from HTML table")
                        return df
                        
    except Exception as e:
        print(f"   ⚠️  HTML table extraction failed: {e}")
    
    # Method 3: Right-click and download via context menu
    print("\n   Method 3: Context menu download...")
    try:
        # Find visualization element
        viz_elem = None
        for tag in ["canvas", "svg", "div"]:
            elements = driver.find_elements(By.TAG_NAME, tag)
            for elem in elements:
                if elem.is_displayed() and elem.size['height'] > 200:
                    viz_elem = elem
                    break
            if viz_elem:
                break
        
        if viz_elem:
            # Right-click
            actions = ActionChains(driver)
            actions.context_click(viz_elem).perform()
            time.sleep(1)
            
            # Look for export/download option
            download_options = driver.find_elements(By.XPATH, 
                "//*[contains(text(), 'Download') or contains(text(), 'Export') or contains(text(), 'Data')]")
            
            for option in download_options:
                if option.is_displayed() and 'image' not in option.text.lower():
                    option.click()
                    time.sleep(2)
                    
                    # Check for downloaded file
                    downloaded = wait_for_download(DOWNLOAD_DIR, 30)
                    if downloaded:
                        print(f"   ✅ Downloaded via context menu: {downloaded.name}")
                        return process_downloaded_file(downloaded)
                        
    except Exception as e:
        print(f"   ⚠️  Context menu method failed: {e}")
    
    # Method 4: scrape visible data from DOM
    print("\n   Method 4: DOM data scraping...")
    try:
        # Look for data in text elements
        script = """
        var data = [];
        var rows = document.querySelectorAll('tr, .row, [class*="row"]');
        
        rows.forEach(function(row) {
            var cells = row.querySelectorAll('td, th, .cell, [class*="cell"]');
            if (cells.length > 0) {
                var rowData = [];
                cells.forEach(function(cell) {
                    rowData.push(cell.textContent.trim());
                });
                data.push(rowData);
            }
        });
        
        return data;
        """
        
        data = driver.execute_script(script)
        
        if data and len(data) >= 50:
            df = pd.DataFrame(data[1:], columns=data[0])  # First row as headers
            print(f"   ✅ Scraped {len(df)} rows from DOM")
            return df
            
    except Exception as e:
        print(f"   ⚠️  DOM scraping failed: {e}")
    
    print("\n❌ All data extraction methods failed")
    return None

def wait_for_download(download_dir: Path, timeout: int = 60) -> Optional[Path]:
    """Wait for file download to complete"""
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        files = list(download_dir.glob('*.csv')) + list(download_dir.glob('*.xlsx'))
        complete = [f for f in files if not f.name.endswith('.crdownload')]
        
        if complete:
            return max(complete, key=lambda f: f.stat().st_mtime)
        
        time.sleep(1)
    
    return None

def process_downloaded_file(file_path: Path) -> pd.DataFrame:
    """Process downloaded CSV/Excel file"""
    if file_path.suffix == '.csv':
        return pd.read_csv(file_path)
    else:
        return pd.read_excel(file_path)

# ========== DATA PROCESSING ==========

def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names"""
    rename_map = {}
    
    for col in df.columns:
        col_lower = str(col).lower().strip()
        
        if 'county' in col_lower or 'geography' in col_lower:
            rename_map[col] = 'County'
        elif 'year' in col_lower:
            rename_map[col] = 'Year'
        elif any(x in col_lower for x in ['ed visit', 'er visit', 'emergency']):
            rename_map[col] = 'ED_Visits'
        elif 'population' in col_lower:
            rename_map[col] = 'Population'
        elif 'rate' in col_lower:
            rename_map[col] = 'Rate_Per_100k'
    
    if rename_map:
        df = df.rename(columns=rename_map)
    
    return df

def apply_validation(df: pd.DataFrame) -> pd.DataFrame:
    """Apply basic validation and cleaning"""
    print("\n🧹 Applying validation...")
    
    # Remove duplicates
    before = len(df)
    df = df.drop_duplicates()
    if len(df) < before:
        print(f"   Removed {before - len(df)} duplicates")
    
    # Filter to NC counties
    if 'County' in df.columns:
        df = df[df['County'].isin(NC_COUNTIES)]
        print(f"   ✅ Filtered to {len(df)} NC county records")
    
    # Clean numeric columns
    if 'ED_Visits' in df.columns:
        df['ED_Visits'] = pd.to_numeric(df['ED_Visits'], errors='coerce')
        df = df[df['ED_Visits'] >= 0]
    
    if 'Year' in df.columns:
        df['Year'] = pd.to_numeric(df['Year'], errors='coerce')
    
    print(f"   ✅ Validation complete: {len(df)} rows")
    return df

def save_to_excel(df: pd.DataFrame):
    """Save to multi-sheet Excel workbook"""
    print("\n📊 Saving to Excel workbook...")
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    with pd.ExcelWriter(CLEANED_FILE, engine='openpyxl') as writer:
        # County Data sheet
        df.to_excel(writer, sheet_name='County_Data', index=False)
        print(f"   ✅ County_Data sheet: {len(df)} rows")
        
        # Metadata sheet
        metadata = pd.DataFrame([
            ['Source URL', NC_DETECT_URL],
            ['Extraction Method', 'Automated Tableau extraction'],
            ['Counties', len(df['County'].unique()) if 'County' in df.columns else 'N/A'],
            ['Scrape Date', datetime.now().isoformat()],
            ['Total Records', len(df)]
        ], columns=['Key', 'Value'])
        
        metadata.to_excel(writer, sheet_name='Metadata', index=False)
        print("   ✅ Metadata sheet")
        
        # Data Dictionary
        data_dict = pd.DataFrame([
            ['County', 'Text', 'NC county name'],
            ['Year', 'Integer', 'Calendar year'],
            ['ED_Visits', 'Integer', 'Emergency department visits'],
            ['Population', 'Integer', 'County population'],
            ['Rate_Per_100k', 'Float', 'ED visit rate per 100k']
        ], columns=['Variable', 'Type', 'Description'])
        
        data_dict.to_excel(writer, sheet_name='Data_Dictionary', index=False)
        print("   ✅ Data_Dictionary sheet")
    
    print(f"\n✅ Saved: {CLEANED_FILE}")

# ========== MAIN WORKFLOW ==========

def main():
    """Main execution"""
    print("""
    ================================================================================
    NC ER Visits - FULLY AUTOMATED Tableau Extraction
    ================================================================================
    
    This script will:
    1. ✅ Access NC DETECT portal
    2. ✅ Automatically dismiss cookie banner
    3. ✅ Select all 100 NC counties (NO manual interaction)
    4. ✅ Extract data from Tableau (NO export button needed)
    5. ✅ Validate and clean data
    6. ✅ Save to clean .xlsx file
    
    ZERO MANUAL INTERACTION REQUIRED
    
    """)
    
    driver = None
    
    try:
        # Setup
        driver = setup_chrome_driver()
        
        # Access portal
        if not access_nc_detect_portal(driver):
            print("❌ Failed to access portal")
            return
        
        # Select counties
        if not select_all_counties_automated(driver):
            print("❌ Failed to select counties")
            return
        
        # Extract data
        df = extract_tableau_data_directly(driver)
        
        if df is None or df.empty:
            print("❌ No data extracted")
            return
        
        # Process data
        df = standardize_column_names(df)
        df = apply_validation(df)
        
        # Save
        save_to_excel(df)
        
        print("\n" + "="*80)
        print("✅ NC ER VISITS EXTRACTION COMPLETE")
        print("="*80)
        print(f"\n📁 Output: {CLEANED_FILE}")
        print(f"📊 Records: {len(df)}")
        print(f"🏥 Counties: {len(df['County'].unique()) if 'County' in df.columns else 'N/A'}")
        
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        if driver:
            print("\n🔄 Closing browser...")
            driver.quit()
            print("✅ Done")

if __name__ == '__main__':
    main()
