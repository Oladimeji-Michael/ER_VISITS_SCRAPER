# Codebase Concerns

**Analysis Date:** 2026-04-27

## Tech Debt

**Hardcoded URLs and Configuration:**
- Issue: URLs are hardcoded in scraper with potential for breakage
- Files: `./.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Impact: URLs may change, requiring code updates
- Fix approach: Move to external configuration file with environment variables

**Magic Numbers and Thresholds:**
- Issue: Several hardcoded thresholds (e.g., `OUTLIER_STD_THRESHOLD = 3.0`, `MIN_QUALITY_SCORE = 50`)
- Files: `./.github/skills/er-visits-validator/scripts/validate_er_data.py`
- Impact: Difficult to tune without code changes
- Fix approach: Centralize all thresholds in configuration file

**Limited Error Recovery:**
- Issue: No graceful degradation when data is incomplete
- Files: `./.github/skills/er-visits-validator/scripts/validate_er_data.py`
- Impact: Processing halts on first error
- Fix approach: Implement partial data recovery and logging

## Known Bugs

**State Column Detection Logic:**
- Symptoms: May fail with unexpected column naming patterns
- Files: `./.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Trigger: Variations in Excel file structure
- Workaround: Manual column mapping needed

**Quarter Standardization:**
- Symptoms: Inconsistent quarter format handling
- Files: `./.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Trigger: Different quarter formats in source data
- Workaround: Limited preprocessing

## Security Considerations

**HTTP Requests Without Verification:**
- Risk: Insecure connections to external API
- Files: `./.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Current mitigation: Basic User-Agent header
- Recommendations: Add SSL verification, implement secure connection handling

**Input Validation:**
- Risk: Excel file could contain malicious content
- Files: Both scripts
- Current mitigation: Minimal input sanitization
- Recommendations: Implement Excel content validation before processing

## Performance Bottlenecks

**Large Excel File Processing:**
- Problem: Loading entire Excel file into memory
- Files: `./.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Cause: Pandas reads entire file at once
- Improvement path: Implement chunked processing for large files

**Multiple Engine Attempts:**
- Problem: Tries multiple parsers sequentially, causing delays
- Files: `./.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Cause: No way to detect optimal parser upfront
- Improvement path: Add engine detection or allow user specification

## Fragile Areas

**Column Name Dependencies:**
- Files: Both scripts
- Why fragile: Relies on pattern matching for column identification
- Safe modification: Add more flexible pattern matching and fallback strategies
- Test coverage: Limited testing with varied Excel structures

**External URL Dependencies:**
- Files: `./.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`
- Why fragile: Single point of failure for data source
- Safe modification: Implement multiple data source support
- Test coverage: No mock testing for download failures

## Scaling Limits

**Single Source Limitation:**
- Current capacity: Only AHRQ HCUP data
- Limit: No support for additional data sources
- Scaling path: Implement data source abstraction layer

**Memory Usage:**
- Current capacity: Limited by available RAM
- Limit: Large Excel files cause memory issues
- Scaling path: Implement streaming/processing

## Dependencies at Risk

**Pandas Version Locking:**
- Risk: Old version requirement conflicts
- Impact: Upstream dependency updates may break
- Migration plan: Update to latest stable versions with testing

**xlrd Dependency:**
- Risk: Limited support for newer Excel formats
- Impact: May fail with .xlsx files
- Migration plan: Use openpyxl exclusively, xlrd legacy only

## Missing Critical Features

**Automated Data Freshness Checks:**
- Problem: No automatic updates when new data is available
- Blocks: Requires manual intervention for updates
- Recommendation: Add timestamp checking and automated re-download

**Data Pipeline Monitoring:**
- Problem: No monitoring of pipeline health
- Blocks: Silent failures go unnoticed
- Recommendation: Add logging and alerting system

## Test Coverage Gaps

**Unit Testing Missing:**
- What's not tested: Individual validation functions
- Files: `./.github/skills/er-visits-validator/scripts/validate_er_data.py`
- Risk: Logic errors may go undetected
- Priority: High - validation is critical

**Edge Cases Not Tested:**
- What's not tested: Boundary conditions, malformed data
- Files: Both scripts
- Risk: May fail with unexpected data formats
- Priority: Medium - need robustness

**Integration Testing Missing:**
- What's not tested: End-to-end pipeline from download to validation
- Files: Pipeline between scraper and validator
- Risk: Handoff failures may occur
- Priority: High - critical for data integrity

---

*Concerns audit: 2026-04-27*