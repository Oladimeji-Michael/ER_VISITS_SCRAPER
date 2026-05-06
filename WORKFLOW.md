# Skills Workflow Diagram

## Complete Data Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                    ER VISITS DATA PIPELINE                       │
│                  Built with Claude AI Skills                     │
└─────────────────────────────────────────────────────────────────┘

                              START
                                │
                                ▼
                    ┌───────────────────────┐
                    │   User Types:         │
                    │  /er-visits-scraper   │
                    └───────────┬───────────┘
                                │
                    ┌───────────▼───────────┐
                    │  SKILL 1: SCRAPER     │
                    │  ─────────────────    │
                    │  • Download from      │
                    │    AHRQ HCUP          │
                    │  • Parse Excel        │
                    │  • Detect columns     │
                    │  • Filter states/     │
                    │    dates              │
                    │  • Structure data     │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   OUTPUT:             │
                    │   data/raw/           │
                    │   er_visits_raw.xlsx  │
                    │   + metadata.json     │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   User Types:         │
                    │  /er-visits-validator │
                    └───────────┬───────────┘
                                │
                    ┌───────────▼───────────┐
                    │  SKILL 2: VALIDATOR   │
                    │  ─────────────────    │
                    │  Run 15 Validation    │
                    │  Checks:              │
                    │  ┌─────────────────┐  │
                    │  │ 1. Missing vals │  │
                    │  │ 2. Zero values  │  │
                    │  │ 3. Coverage     │  │
                    │  │ 4. Completeness │  │
                    │  │ 5. Outliers     │  │
                    │  │ 6. Duplicates   │  │
                    │  │ 7. Negatives    │  │
                    │  │ 8-15. More...   │  │
                    │  └─────────────────┘  │
                    └───────────┬───────────┘
                                │
                    ┌───────────▼───────────┐
                    │  Issues Found?        │
                    └─────┬─────────┬───────┘
                      NO  │         │  YES
                          │         │
                          │         ▼
                          │  ┌──────────────────────┐
                          │  │  INTERACTIVE MODE    │
                          │  │  ───────────────────  │
                          │  │  For each issue:     │
                          │  │                      │
                          │  │  ┌────────────────┐  │
                          │  │  │ Show context   │  │
                          │  │  │ & impact       │  │
                          │  │  └────────┬───────┘  │
                          │  │           │          │
                          │  │  ┌────────▼───────┐  │
                          │  │  │ Propose 4      │  │
                          │  │  │ solutions:     │  │
                          │  │  │ [1] Re-scrape  │  │
                          │  │  │ [2] Mark N/A   │  │
                          │  │  │ [3] Skip       │  │
                          │  │  │ [4] Manual     │  │
                          │  │  └────────┬───────┘  │
                          │  │           │          │
                          │  │  ┌────────▼───────┐  │
                          │  │  │ User chooses   │  │
                          │  │  └────────┬───────┘  │
                          │  │           │          │
                          │  │  ┌────────▼───────┐  │
                          │  │  │ Execute action │  │
                          │  │  │ with approval  │  │
                          │  │  └────────┬───────┘  │
                          │  │           │          │
                          │  │  ┌────────▼───────┐  │
                          │  │  │ Log to audit   │  │
                          │  │  │ trail          │  │
                          │  │  └────────┬───────┘  │
                          │  └───────────┘          │
                          │                         │
                          └────────┬────────────────┘
                                   │
                                   ▼
                    ┌───────────────────────────┐
                    │  Calculate Quality Score  │
                    │  (0-100)                  │
                    └───────────┬───────────────┘
                                │
                                ▼
                    ┌───────────────────────────┐
                    │  Generate:                │
                    │  • Cleaned dataset        │
                    │  • Validation report      │
                    │  • Audit trail            │
                    └───────────┬───────────────┘
                                │
                                ▼
                    ┌───────────────────────────┐
                    │   OUTPUTS:                │
                    │   data/cleaned/           │
                    │   • er_visits_cleaned     │
                    │     .xlsx                 │
                    │   data/reports/           │
                    │   • validation_report     │
                    │     .md                   │
                    │   data/logs/              │
                    │   • validation_log.json   │
                    └───────────┬───────────────┘
                                │
                                ▼
                              END
                    ┌───────────────────────────┐
                    │  ✅ CLEAN DATA READY      │
                    │  ✅ QUALITY VERIFIED      │
                    │  ✅ FULLY AUDITED         │
                    │  ✅ ZERO HALLUCINATION    │
                    └───────────────────────────┘
```

## Key Principles Enforced Throughout

```
┌────────────────────────────────────────────────────────────┐
│  🚫 ZERO HALLUCINATION GUARANTEE                           │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ✓ Never estimate missing values                          │
│  ✓ Never interpolate data                                 │
│  ✓ Never fabricate information                            │
│  ✓ Only real data from source OR explicit user input      │
│  ✓ User confirmation required for all corrections         │
│  ✓ Complete audit trail maintained                        │
│  ✓ Original raw data preserved immutably                  │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

## Data Flow

```
Source Data                    
(AHRQ HCUP)                   
     │                        
     ├──────► Download ────► Parse ────► Filter ────┐
     │                                               │
     │                                               ▼
     │                                    data/raw/er_visits_raw.xlsx
     │                                    (IMMUTABLE)
     │                                               │
     │                                               │
     │                                               ▼
     │                                         Validate (15 checks)
     │                                               │
     │                                               ▼
     │                                         Issues Found?
     │                                               │
     │                                     ┌─────────┴─────────┐
     │                                     │                   │
     │                                    YES                  NO
     │                                     │                   │
     │                                     ▼                   │
     ├──────► Re-scrape specific ────► Interactive       Skip to
     │         data points                Resolution      Output
     │                                     │                   │
     │                                     ▼                   │
     │                              User Approves              │
     │                                     │                   │
     │                                     ▼                   │
     │                              Apply Corrections          │
     │                                     │                   │
     └─────────────────────────────────────┴───────────────────┘
                                           │
                                           ▼
                              data/cleaned/er_visits_cleaned.xlsx
                              + validation_report.md
                              + validation_log.json
                                           │
                                           ▼
                                    READY FOR ANALYSIS
```

## Validation Check Flow

```
Raw Data
   │
   ├─► Check 1: Missing Values ────────┐
   ├─► Check 2: Suspicious Zeros ──────┤
   ├─► Check 3: State Coverage ────────┤
   ├─► Check 4: Quarter Completeness ──┤
   ├─► Check 5: Year Range ────────────┤
   ├─► Check 6: Statistical Outliers ──┼─► Aggregate Issues
   ├─► Check 7: Negative Values ───────┤
   ├─► Check 8: Duplicates ────────────┤
   ├─► Check 9: Data Types ────────────┤
   ├─► Check 10: String Consistency ───┤
   ├─► Check 11: Temporal Patterns ────┤
   ├─► Check 12: Cross-State Comp. ────┤
   ├─► Check 13: Seasonal Patterns ────┤
   ├─► Check 14: Payer Completeness ───┤
   └─► Check 15: Metadata Alignment ───┘
                                        │
                                        ▼
                            ┌───────────────────────┐
                            │  Issue Prioritization │
                            │  • CRITICAL           │
                            │  • WARNING            │
                            │  • INFO               │
                            └───────────┬───────────┘
                                        │
                                        ▼
                            Interactive Resolution
                            (User guided)
```

## Issue Resolution Decision Tree

```
Issue Detected
      │
      ▼
┌─────────────────┐
│ Is it CRITICAL? │
└────┬────────┬───┘
     │        │
    YES       NO ──► Log as WARNING ──► Continue
     │
     ▼
Display to User:
┌────────────────────────────────────┐
│ ISSUE: Missing value               │
│ Location: GA Q2 2019, ER_Visits    │
│ Current: NULL                      │
│                                    │
│ Choose resolution:                 │
│ [1] Re-scrape from source          │
│ [2] Mark as DATA_NOT_AVAILABLE     │
│ [3] Skip for later                 │
│ [4] Manual entry (with source)     │
└────────────────────────────────────┘
      │
      ▼
User Choice?
      │
      ├─► [1] Re-scrape ──► Fetch from source ──► Validate ──► Apply
      │
      ├─► [2] Mark N/A ──► Flag as missing ──► Document ──► Continue
      │
      ├─► [3] Skip ──► Add to pending ──► Continue
      │
      └─► [4] Manual ──► Request value ──► Request source ──► 
                         Confirm ──► Log source ──► Apply
```

## Quality Score Calculation

```
Base Score = 100

Subtract penalties:
  - Missing Values      × 5  = ____
  - Suspicious Zeros    × 3  = ____
  - Outliers            × 1  = ____
  - Duplicates          × 10 = ____
  - Type Errors         × 7  = ____
                        Total = ____

Final Score = 100 - Total Penalty

┌────────────────────────────┐
│ Score Interpretation:      │
├────────────────────────────┤
│ 90-100: EXCELLENT ✅       │
│ 75-89:  GOOD ✅            │
│ 50-74:  FAIR ⚠️            │
│ <50:    POOR ❌            │
└────────────────────────────┘
```

---

**This workflow ensures 100% data integrity with zero tolerance for hallucination.**
