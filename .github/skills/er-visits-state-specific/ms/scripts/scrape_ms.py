"""
Mississippi ER Visits County-Level Scraper
PENDING USER SPECIFICATION

This scraper will extract ALL emergency department visit data for ALL Mississippi counties
from the Mississippi state-specific data portal.

STATUS: Waiting for user to provide:
  1. Portal URL
  2. Available variables/sections
  3. Primary organizing variable (if any)
  4. Time range
  5. Output structure preference

Once specifications are provided, this script will be implemented following
the same standards as NC and GA scrapers.

TEMPLATE STRUCTURE:
- Auto-detect all 82 Mississippi counties
- Extract data for user-specified time range
- Save multi-sheet Excel workbook
- Include metadata and data dictionary
- Validate completeness and quality
- ZERO HALLUCINATION: Only actual portal data

See SKILL.md for full details and implementation guidance.
"""

import sys

def main():
    """Placeholder - awaiting user specifications"""
    print("=" * 70)
    print("MISSISSIPPI ER VISITS SCRAPER")
    print("=" * 70)
    print()
    print("⚠️  This scraper is pending user specification.")
    print()
    print("Required information:")
    print("  1. Mississippi portal URL")
    print("  2. Available variables/sections")
    print("  3. Primary organizing variable")
    print("  4. Time range")
    print("  5. Output structure preference")
    print()
    print("See .github/skills/er-visits-state-specific/ms/SKILL.md for details")
    print("=" * 70)
    return 1

if __name__ == '__main__':
    sys.exit(main())
