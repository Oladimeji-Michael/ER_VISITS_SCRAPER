# Coding Conventions

**Analysis Date:** 2026-04-27

## Naming Patterns

**Files:**
- Snake case for Python files: `scrape_er_visits.py`
- Descriptive names that clearly indicate purpose
- Separated by underscores: `validate_er_data.py`

**Variables:**
- Constants: UPPER_SNAKE_CASE (e.g., `MAX_RETRIES`, `QUARTERS`)
- Variables: snake_case (e.g., `state_col`, `time_cols`)
- Boolean flags: is_has_can prefixes (e.g., `verbose`, `download_success`)

**Functions:**
- Verbs that describe actions (e.g., `setup_directories()`, `identify_state_column()`)
- Private functions: leading underscore (rare in this codebase)
- Helper functions: descriptive names like `parse_excel_file()`

**Classes:**
- PascalCase for classes (e.g., `DataIssue`)
- Follows naming conventions from validation framework

**Imports:**
- Standard library first (e.g., `import sys`, `from pathlib import Path`)
- Third-party second (e.g., `import pandas as pd`, `import requests`)
- Local modules last (when used)

## Code Style

**Formatting:**
- 4 spaces for indentation
- Maximum line length: 79 characters (enforced by natural code structure)
- Trailing commas in multi-line structures
- Empty lines between logical sections

**Linting:**
- Not explicitly configured (no .pylintrc or .flake8 found)
- Follows PEP 8 implicitly
- Type hints used where appropriate (e.g., `def main() -> int: {}`)

**Comments:**
- Triple-quoted docstrings for public functions and classes
- Inline comments for complex logic
- Comments prefixed with emoji for visual organization:
  - `# ========== SECTION NAME ==========` for major sections
  - `# ========== CONFIGURATION ==========` for constants

## Import Organization

**Order:**
1. Standard library imports
2. Third-party imports (with aliases)
3. Relative imports (when used)

**Path Aliases:**
- Not using import aliases (all imports are absolute)

## Error Handling

**Patterns:**
```python
# Try-catch with specific exceptions
try:
    response.raise_for_status()
except requests.exceptions.RequestException as e:
    print(f"✗ Download failed: {e}")
    return False

# Custom exception classes
class DataIssue:
    """Represents a data quality issue"""
    def __init__(self, issue_id, severity, category, ...):
```

**Error Information:**
- Clear, descriptive error messages
- User-friendly console output with emoji indicators (✗, ⚠️, ✓)
- Detailed error context including row numbers, states, quarters

## Logging

**Framework:** Standard print statements with structured output

**Patterns:**
- Progress indicators with emojis (📥, 📊, ✓, ✗)
- Section headers with equals signs
- Consistent formatting for metadata
- Error details with location context

**Output Examples:**
```python
print("✓ Downloaded {file_size:,} bytes to {output_path}")
print(f"✗ Failed to download after {max_retries} attempts")
print(f"📊 Found {len(df)} rows and {len(df.columns)} columns")
```

## Comments

**When to Comment:**
- For complex algorithms (e.g., state column identification)
- For configuration constants
- For edge case handling
- For data processing steps

**Docstring Style:**
```python
"""
Function description

Args:
    param1: Description
    param2: Description

Returns:
    Description of return value
"""
```

## Function Design

**Size:** Functions are focused on single responsibilities
- Large functions are broken into logical sections
- Main function orchestrates steps without implementation details

**Parameters:**
- Keyword arguments for optional parameters
- Type hints where helpful
- Default values for configuration

**Return Values:**
- Functions return concrete values (bool, DataFrame, dict)
- Main function returns exit codes (0 for success, non-zero for failure)
- Functions that might fail return None or False

## Module Design

**Exports:**
- No explicit __all__ declarations
- Functions designed for direct use
- Classes have clear interfaces

**Barrel Files:**
- Not used; each script is standalone

## Special Patterns

**Constants Organization:**
```python
# ========== CONFIGURATION ==========
STATES = ['GA', 'NC', 'AR', 'MS']
START_YEAR = 2017
END_YEAR = 2025
QUARTERS = ['Q1', 'Q2', 'Q3', 'Q4']
```

**Progress Tracking:**
```python
print("=" * 60)
print("ER VISITS DATA SCRAPER")
print("=" * 60)
```

**Error Context:**
```python
# Include location information
location = {
    'row': int(idx),
    'state': row_data.get('State', 'Unknown'),
    'quarter': row_data.get('Quarter', 'Unknown'),
    'year': int(row_data.get('Year', 0)),
    'variable': col
}
```

---

*Convention analysis: 2026-04-27*
```