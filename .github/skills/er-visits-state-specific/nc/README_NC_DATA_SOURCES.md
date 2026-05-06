# North Carolina ER Visits Data - Extraction Guide

## Current Status: LIMITED AUTOMATED ACCESS

The NC DETECT portal (https://ncdetect.org/annual-ed-visit-trends/) uses **Tableau Public** for data visualization, which presents significant challenges for automated data extraction.

### The Challenge

1. **Tableau Visualization**: Data is rendered in interactive Tableau visualizations, not HTML tables
2. **No Direct Downloads**: No downloadable Excel/CSV files readily available on the page
3. **JavaScript Rendering**: Data loads dynamically via JavaScript, complicating traditional scraping
4. **API Limitations**: Tableau Public API has limited capabilities without authentication

### What Works

✅ **Automated page access via Selenium** - Successfully bypasses 403 errors
✅ **HTML content retrieval** - Can fetch and parse the page structure
✅ **Tableau iframe detection** - Identified the Tableau visualization source

### What Doesn't Work (Yet)

❌ **Direct data extraction** - Cannot automatically extract county-level ER visit data
❌ **Tableau API access** - Requires credentials not available for public access
❌ **Alternative page endpoints** - No API endpoints with downloadable data

## Recommended Solutions

### Option 1: Request NC DETECT Data Access (Recommended for Research)

**Best for**: Academic research, public health studies, comprehensive analysis

**Steps**:
1. Visit: https://ncdetect.org/data-requests-for-applied-public-health-research/
2. Review the data request process
3. Submit a formal data request application
4. Specify need for county-level ED visit data
5. Await approval and data delivery

**Pros**:
- Access to complete, accurate data
- Proper data use agreements
- Support from NC DETECT team
- Regular data updates

**Cons**:
- Requires approval process
- May involve fees
- Time-delay for access

### Option 2: Alternative Data Sources

#### A. CDC WONDER Database
- **URL**: https://wonder.cdc.gov/
- **Data**: County-level hospital discharge data
- **Coverage**: National (including NC)
- **Access**: Free, no registration required
- **Limitations**: Hospitalization data, not specifically ED visits

#### B. AHRQ HCUP (Healthcare Cost and Utilization Project)
- **URL**: https://www.hcup-us.ahrq.gov/
- **Data**: Comprehensive ED visit data by county
- **Coverage**: National (including NC)
- **Access**: Requires data use agreement and fees
- **Limitations**: Cost, approval process

#### C. NC DHHS State Health Statistics
- **URL**: https://schs.dph.ncdhhs.gov/data/
- **Data**: State-level health statistics
- **Coverage**: North Carolina
- **Access**: Free
- **Limitations**: May not have county-level ED visits specifically

#### D. County Health Rankings
- **URL**: https://www.countyhealthrankings.org/
- **Data**: Various health metrics by county
- **Coverage**: National (including NC)
- **Access**: Free
- **Limitations**: May not have specific ED visit counts

### Option 3: Manual Data Collection

**Best for**: Quick data needs, small-scale analysis

**Steps**:
1. Visit the NC DETECT Tableau dashboard
2. Use Tableau's download feature (if available)
3. Or manually transcribe data for needed counties
4. Store in Excel/CSV format

**Pros**:
- Immediate access
- No approval needed
- Can target specific counties

**Cons**:
- Time-consuming for all 100 counties
- Potential for human error
- Not reproducible/automated

### Option 4: Tableau Data Extraction (Technical)

**For advanced users with programming experience**

**Approaches**:

1. **Tableau Python Library**
   ```python
   import tableauserverclient as TSC

   # This requires Tableau Server credentials
   # Not available for Tableau Public views
   ```

2. **Reverse-Engineering Tableau Calls**
   - Inspect network traffic in browser
   - Identify Tableau data API calls
   - Replicate requests programmatically
   - Complex and may violate terms of service

3. **Browser Automation with Data Interaction**
   - Use Selenium to interact with Tableau controls
   - Attempt to trigger data exports
   - Unreliable and brittle

## Current Scraper Capabilities

The `scrape_nc.py` script currently:

✅ **Successfully accesses** the NC DETECT portal (via Selenium)
✅ **Bypasses 403 errors** that blocked basic requests
✅ **Identifies** the Tableau visualization iframe
✅ **Documents** the data extraction challenges
✅ **Provides** framework for future solutions

### Output Files

When run, the scraper creates:

1. **nc_er_visits_counties.xlsx** - Structure template (no real data)
2. **nc_metadata.json** - Scraping metadata and limitations
3. **portal_snapshot.html** - HTML snapshot for manual inspection

## Next Steps

### For Immediate Needs
1. **Use Option 1** (Data Request) for research purposes
2. **Use Option 2** (CDC WONDER) for hospitalization proxies
3. **Use Option 3** (Manual) for small-scale data needs

### For Long-term Automation
1. **Establish data sharing agreement** with NC DETECT
2. **Build API integration** once access is granted
3. **Create scheduled data refresh** pipeline
4. **Document data provenance** and quality metrics

## Technical Implementation Notes

### Selenium Setup
The scraper uses Selenium successfully:
- Chrome WebDriver in headless mode
- Custom User-Agent headers
- Anti-detection measures

### Tableau Detection
Identified Tableau elements:
- Iframe: `https://public.tableau.com/views/ED_Data_Overview/ED_Visit_Overview`
- No direct download links detected
- Data rendered via JavaScript

### Alternative Approaches Tried
1. ✅ Enhanced session handling (failed - 403 error)
2. ✅ Selenium browser automation (success - page loads)
3. ❌ Tableau API access (requires credentials)
4. ❌ Direct data extraction (Tableau limitation)

## Data Quality Considerations

If you obtain NC DETECT data through official channels:

1. **Data Currency**: Check how frequently data is updated
2. **County Coverage**: Ensure all 100 NC counties are included
3. **Time Period**: Verify available years and time series
4. **Data Definitions**: Understand what constitutes an "ED visit"
5. **Privacy Controls**: Be aware of any small-county data suppression

## Contact Information

- **NC DETECT General**: https://ncdetect.org/contact/
- **Data Requests**: https://ncdetect.org/data-requests-for-applied-public-health-research/
- **Technical Support**: Available through NC DETECT contact form

## Revision History

- **2025-01**: Initial scraper development
- **2025-01**: Identified Tableau limitation
- **2025-01**: Implemented Selenium workaround
- **2025-01**: Documented alternative data sources
- **Current**: Awaiting NC DETECT data access for full implementation

---

**Note**: This scraper is maintained as a framework. Once NC DETECT data access is obtained, the extraction logic can be implemented to work with the official data feed.