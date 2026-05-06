# GA OASIS ER Visits Scraper - Implementation Summary

## Current Status: PARTIALLY IMPLEMENTED

The GA OASIS scraper has been analyzed and partially implemented with the following findings:

## Portal Analysis

### URL
https://oasis.state.ga.us/dtt/er

### Technology Stack
- **Backend**: ASP.NET Core
- **Frontend**: jQuery, DataTables
- **Security**: Content Security Policy (CSP), Anti-CSRF tokens
- **Data Format**: JSON API endpoints

### API Endpoint
- **URL**: `https://oasis.state.ga.us/dtt/ER/GetData`
- **Method**: POST
- **Content-Type**: application/json
- **Security**: Returns 403 Forbidden for direct HTTP requests (CSP restriction)

### Data Catalogs
- **Payors**: `/dtt/data/payor.json`
  - Medicaid payors
  - Medicare payors
  - Private Insurance
  - Self-Pay payors
  - All other payors
  - Peachcare payors
  - Unknown payors

- **Years**: `/dtt/data/timeER.json`
  - Available: 2002-2024
  - Target range: 2017-2024

- **Counties**: `/dtt/data/geographies.json`
  - All 159 Georgia counties
  - Located under "Counties" key
  - Each has: value, label, fips code

### API Request Structure
```json
{
  "GeoType": "County",
  "Geographies": ["Fulton"],
  "Times": ["2024"],
  "Measure": ["Number of ER Visits"],
  "AgeType": "All Ages",
  "Ages": ["All Ages"],
  "Race": ["All Races"],
  "Payor": ["Medicaid payors"],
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
```

## Implementation Challenges

### 1. CSP/anti-CSRF Protection
**Issue**: The portal has strict Content Security Policy that blocks direct API calls from outside the browser context. All HTTP requests return 403 Forbidden.

**Evidence**:
- Response headers include: `X-Frame-Options: DENY`, `Content-Security-Policy: default-src 'self'`
- Direct POST requests return 403 status
- Anti-forgery token extracted from HTML but still blocked

### 2. Dynamic Page Loading
**Issue**: Page elements load asynchronously via JavaScript, requiring waits and proper element selection.

**Evidence**:
- Selenium tests show element selection issues
- Need to wait for dropdown population
- Elements may not be immediately available

## Current Implementation

### What Works
1. **County Detection**: Successfully fetches all 159 GA counties from geographies.json
2. **Payor Mapping**: Correctly maps payor types to API values
3. **Session Management**: Initializes sessions and extracts anti-forgery tokens
4. **Output Structure**: Creates proper multi-sheet Excel workbook structure
5. **Error Handling**: Graceful fallbacks when Selenium unavailable

### What Doesn't Work
1. **Direct API Access**: Blocked by CSP (403 Forbidden)
2. **Selenium Automation**: Element selection issues, needs refinement
3. **Data Extraction**: Cannot complete full extraction cycle

## Recommended Solutions

### Option 1: Refined Selenium Implementation (RECOMMENDED)
**Pros**:
- Bypasses CSP completely
- Most reliable for JavaScript-heavy sites
- Can handle dynamic content

**Cons**:
- Requires browser driver setup
- Slower than direct API
- More complex to maintain

**Implementation Steps**:
1. Add proper WebDriverWait for element loading
2. Use JavaScript execution for better element interaction
3. Implement retry logic for transient failures
4. Add progress saving/resume capability
5. Run in batches to avoid overwhelming the portal

**Estimated Time**: 6-8 hours for full dataset (6,360 queries)

### Option 2: Manual Export via Portal
**Pros**:
- Guaranteed to work
- No coding required
- Can use portal's built-in export features

**Cons**:
- Not automated
- Time-consuming for large datasets
- Manual process for each payor/county/year combination

**Process**:
1. Visit https://oasis.state.ga.us/dtt/er
2. Select payor type
3. Select counties (can select multiple)
4. Select years
5. Click "Get Data"
6. Click "Save Data" to export
7. Repeat for each payor type

### Option 3: Contact GA DPH for API Access
**Pros**:
- Official, supported solution
- Clean data access
- Potentially bulk export available

**Cons**:
- May require approval
- May take time
- May have restrictions

**Contact**: ohip@dph.ga.gov

## File Structure

### Main Script
`.github/skills/er-visits-state-specific/ga/scripts/scrape_ga.py`

### Output
- `data/state_specific/georgia/ga_er_visits_by_payor.xlsx` - Multi-sheet workbook
- `data/state_specific/georgia/ga_metadata.json` - Metadata

### Worksheets Created
1. Medicare
2. Medicaid
3. Private Insurance
4. Self-Pay
5. Other
6. Summary (aggregated)
7. Metadata
8. Data_Dictionary

## Next Steps

### For Full Automation (Selenium Approach)
1. Install dependencies:
   ```bash
   pip install selenium webdriver-manager
   ```

2. Update the `query_oasis_api_selenium()` function with:
   - WebDriverWait for element loading
   - Better element selection strategies
   - JavaScript execution for complex interactions
   - Error handling and retry logic

3. Add progress saving:
   - Save intermediate results
   - Resume from last checkpoint
   - Handle interruptions gracefully

4. Optimize performance:
   - Reduce unnecessary page loads
   - Reuse browser sessions
   - Parallel processing (with rate limiting)

### For Manual Export
1. Use portal's "Save Data" button
2. Export one payor at a time
3. Use Excel to combine exports
4. Document export parameters

## Testing Recommendations

1. Start with small sample:
   - 1 payor (Medicaid)
   - 3 counties (Fulton, DeKalb, Gwinnett)
   - 2 years (2023, 2024)

2. Verify data accuracy:
   - Compare with portal manually
   - Check all demographic breakdowns
   - Validate totals

3. Scale up gradually:
   - Add more counties
   - Add more years
   - Add remaining payors

## Known Issues

1. **Selenium Element Selection**: Current implementation fails to locate "County" in dropdown
   - **Fix**: Use WebDriverWait and better selectors

2. **Tab Crashes**: Chrome tabs crash under load
   - **Fix**: Add delays, reduce concurrent operations

3. **Rate Limiting**: Portal may block aggressive scraping
   - **Fix**: Add random delays, respect robots.txt

4. **Data Parsing**: Response structure needs verification
   - **Fix**: Test with real data, adjust parsing logic

## Conclusion

The GA OASIS portal is well-structured but has security measures that prevent direct API access. The portal can be automated using Selenium with proper wait handling and element selection. For immediate needs, manual export via the portal is the most reliable option.

**Recommendation**: Use manual export for urgent data needs while refining the Selenium implementation for future automation.

## Contact

For questions about this implementation or the GA OASIS portal:
- Portal: https://oasis.state.ga.us/dtt/er
- Contact: ohip@dph.ga.gov
- Documentation: Portal has "Quick Start Guide" and "Definitions" links
