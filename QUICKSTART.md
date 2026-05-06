# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies (2 minutes)

```bash
pip install -r requirements.txt
```

### Step 2: Scrape Data (1 minute)

In your Claude conversation, type:
```
/er-visits-scraper
```

Or run directly:
```bash
python .github/skills/er-visits-scraper/scripts/scrape_er_visits.py
```

**Output**: `data/raw/er_visits_raw.xlsx`

### Step 3: Validate & Clean (5-10 minutes)

In your Claude conversation, type:
```
/er-visits-validator
```

Or run directly:
```bash
python .github/skills/er-visits-validator/scripts/validate_er_data.py
```

**Output**: 
- `data/cleaned/er_visits_cleaned.xlsx` (cleaned data)
- `data/reports/validation_report_*.md` (quality report)

---

## 📋 What You Get

After completing these 3 steps:

✅ **Raw Data**: Original scraped data preserved in `data/raw/`
✅ **Clean Data**: Validated dataset in `data/cleaned/`
✅ **Quality Report**: Detailed validation summary in `data/reports/`
✅ **Audit Trail**: Complete change log in `data/logs/`

---

## 🎯 Expected Results

### Data Coverage

- **States**: 4 (GA, NC, AR, MS)
- **Years**: 9 (2017-2025)
- **Quarters**: 4 per year (Q1-Q4)
- **Total Records**: ~144 minimum (more if payer breakdown exists)

### Example Data

| State | Year | Quarter | ER_Visits |
|-------|------|---------|-----------|
| GA    | 2017 | Q1      | 185,723   |
| GA    | 2017 | Q2      | 192,456   |
| NC    | 2017 | Q1      | 221,389   |
| AR    | 2017 | Q1      | 52,145    |
| MS    | 2017 | Q1      | 48,976    |

---

## ⚙️ Common Options

### Scrape Specific States

Edit `.github/skills/er-visits-scraper/scripts/scrape_er_visits.py`:
```python
STATES = ['GA', 'NC']  # Just Georgia and North Carolina
```

### Adjust Validation Thresholds

Edit `.github/skills/er-visits-validator/scripts/config.json`:
```json
{
  "outlier_threshold": 3.5,
  "min_quality_score": 70
}
```

### Skip Interactive Mode

For automated pipelines, use batch mode (future feature):
```bash
python .github/skills/er-visits-validator/scripts/validate_er_data.py --auto
```

---

## 🔍 Verify Installation

Test if everything is installed correctly:

```python
python -c "import pandas, openpyxl, requests; print('✓ All dependencies installed')"
```

---

## 📞 Need Help?

1. **Installation issues**: See [INSTALL.md](INSTALL.md)
2. **Usage questions**: See [README.md](README.md)
3. **Data definitions**: See [DATA_DICTIONARY.md](DATA_DICTIONARY.md)
4. **Skill details**: See `.github/skills/*/SKILL.md`

---

## 🎉 You're All Set!

The skills are now active and ready to use. Just type:
- `/er-visits-scraper` to scrape data
- `/er-visits-validator` to validate data

**Happy data scraping! 📊**
