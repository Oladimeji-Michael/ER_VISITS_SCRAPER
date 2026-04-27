# Testing Patterns

**Analysis Date:** 2026-04-27

## Test Framework

**Runner:**
- Not detected - No formal test framework configured
- Manual execution through script runs

**Assertion Library:**
- Uses built-in assertions and manual verification
- pandas DataFrame methods for data validation
- Custom validation logic in validation script

**Run Commands:**
```bash
python .github/skills/er-visits-scraper/scripts/scrape_er_visits.py    # Run scraper
python .github/skills/er-visits-validator/scripts/validate_er_data.py  # Run validator
```

## Test File Organization

**Location:**
- No separate test directory structure
- Scripts are self-contained and executable
- Configuration and logic in same files

**Naming:**
- Scripts are named by function: `scrape_er_visits.py`
- Validation script: `validate_er_data.py`
- Configuration: `config.json`

**Structure:**
```
.github/skills/
├── er-visits-scraper/
│   └── scripts/
│       └── scrape_er_visits.py
└── er-visits-validator/
    ├── scripts/
    │   ├── validate_er_data.py
    │   └── config.json
```

## Test Structure

**Suite Organization:**
```python
def check_missing_values(df):
    """Check 1/15: Missing Values Detection"""
    issues = []
    
    # Check for explicit nulls
    null_mask = df.isnull()
    for col in df.columns:
        null_indices = df[null_mask[col]].index
        for idx in null_indices:
            # Create issue record
            issues.append(DataIssue(...))
    
    return issues

def check_duplicate_rows(df):
    """Check 6/15: Duplicate Detection"""
    # Implementation
```

**Patterns:**
- Each validation check is a separate function
- Functions return lists of issue objects
- Validation checks numbered sequentially (1-15)
- Interactive resolution for critical issues
- Manual verification through console output

## Mocking

**Framework:** Not used

**Patterns:**
- No external mocking framework
- Real API calls to AHRQ datatools
- File system operations with actual Path objects
- No dependency injection

**What to Mock:**
- Not applicable - script designed for real execution

## Fixtures and Factories

**Test Data:**
```python
# Constants serve as test data specifications
STATES = ['GA', 'NC', 'AR', 'MS']
EXPECTED_QUARTERS = ['Q1', 'Q2', 'Q3', 'Q4']
EXPECTED_YEARS = list(range(2017, 2026))
TOTAL_EXPECTED_ROWS = len(STATES) * len(EXPECTED_QUARTERS) * len(EXPECTED_YEARS)
```

**Location:**
- Data specifications defined in constants at module level
- No separate fixture files
- Configuration in JSON files

## Coverage

**Requirements:** Not enforced programmatically
- Manual execution required
- Data quality scores calculated but not enforced
- Critical blocking issues prevent progression

**View Coverage:**
```bash
# Manual inspection required
# Output shows:
# - Number of issues found
# - Quality score calculation
# - Interactive resolution prompts
```

## Test Types

**Unit Tests:**
- Individual validation functions can be tested independently
- Each check operates on DataFrame inputs
- Returns structured issue objects

**Integration Tests:**
- Real-world API calls to external source
- File system operations for download and storage
- Excel parsing with multiple engines

**E2E Tests:**
- Full scrape-validate workflow
- Manual end-to-end testing through script execution
- Output verification through console messages and saved files

## Common Patterns

**Async Testing:**
```python
# Not used - synchronous operations only
# Download uses time.sleep() for retries
```

**Error Testing:**
```python
# Each validation function has error handling:
def check_function(df):
    issues = []
    try:
        # Validation logic
        pass
    except Exception as e:
        # Log error
        print(f"✗ Check failed: {e}")
        # Continue or handle gracefully
    return issues
```

**Issue Tracking:**
```python
class DataIssue:
    """Structured issue representation"""
    def __init__(self, issue_id, severity, category, location, description, current_value):
        self.issue_id = issue_id
        self.severity = severity
        self.category = category
        self.location = location
        self.description = description
        self.current_value = current_value
```

## Validation Approach

**Multi-Layer Validation:**
1. Data quality checks (15 different validation functions)
2. Statistical outlier detection
3. Business rule validation (expected ranges)
4. Completeness checks (all states/quarters)
5. Interactive user resolution for critical issues

**Output:**
- Console progress indicators
- Markdown validation reports
- Excel output with metadata
- Quality score (0-100 scale)

**Configuration-Driven:**
```json
{
  "validation_checks": {
    "missing_values": true,
    "zero_values": true,
    "outliers": true
  },
  "expected_ranges": {
    "GA": {"min": 150000, "max": 300000}
  }
}
```

---

*Testing analysis: 2026-04-27*
```