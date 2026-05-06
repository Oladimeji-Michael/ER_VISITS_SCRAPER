# Sample Output - NC ER Visits

This shows what you'll get after running the manual download + processing workflow.

## File: nc_er_visits_counties.xlsx

### Sheet 1: County_Data

| County      | Year | ED_Visits | Population | Rate_Per_100k |
|-------------|------|-----------|------------|---------------|
| Alamance    | 2023 | 45120     | 171049     | 26377         |
| Alexander   | 2023 | 8945      | 37711      | 23719         |
| Alleghany   | 2023 | 2103      | 11009      | 19103         |
| ...         | ...  | ...       | ...        | ...           |
| Wake        | 2023 | 312450    | 1150000    | 27169         |
| Wilson      | 2023 | 28901     | 81295      | 35547         |
| Yadkin      | 2023 | 6234      | 37354      | 16687         |

**Clean, standardized, validated data ready for analysis.**

### Sheet 2: Metadata

| Key                | Value                                           |
|--------------------|-----------------------------------------------|
| Source_URL         | https://ncdetect.org/annual-ed-visit-trends/  |
| Portal             | NC DETECT Annual ED Visit Trends              |
| Extraction_Method  | Manual Download + Automated Processing        |
| Processing_Date    | 2026-04-28T10:30:00                           |
| Total_Records      | 400                                           |
| Counties_Count     | 100                                           |
| Years_Covered      | 2020, 2021, 2022, 2023                        |

**Transparency** - you know exactly where data came from and how it was processed.

### Sheet 3: Data_Dictionary

| Variable       | Type    | Description                           |
|----------------|---------|---------------------------------------|
| County         | Text    | North Carolina county name            |
| Year           | Integer | Calendar year                         |
| ED_Visits      | Integer | Emergency department visit count      |
| Population     | Integer | County population estimate            |
| Rate_Per_100k  | Float   | ED visits per 100,000 population      |

**Documentation** - no guessing about what variables mean.

---

## What This Gives You

✅ **Analysis-Ready**: Open in Excel, Python, R, Stata, SAS  
✅ **Standardized**: Consistent column names across datasets  
✅ **Validated**: No duplicates, no invalid values  
✅ **Documented**: Metadata tracks data provenance  
✅ **Complete**: All 100 NC counties included  

---

## Use Cases

### Excel Analysis
1. Open `nc_er_visits_counties.xlsx`
2. Go to County_Data sheet
3. Create pivot tables, charts, etc.

### Python Analysis
```python
import pandas as pd

# Load data
df = pd.read_excel('nc_er_visits_counties.xlsx', sheet_name='County_Data')

# Analyze
most_visits = df.groupby('County')['ED_Visits'].sum().sort_values(ascending=False)
print(most_visits.head(10))

# Plot trends
import matplotlib.pyplot as plt
wake_data = df[df['County'] == 'Wake']
plt.plot(wake_data['Year'], wake_data['ED_Visits'])
plt.title('Wake County ED Visits Over Time')
plt.show()
```

### R Analysis
```r
library(readxl)
library(dplyr)

# Load data
nc_data <- read_excel("nc_er_visits_counties.xlsx", sheet = "County_Data")

# Analyze
top_counties <- nc_data %>%
  group_by(County) %>%
  summarize(Total_Visits = sum(ED_Visits)) %>%
  arrange(desc(Total_Visits)) %>%
  head(10)

print(top_counties)
```

---

## Data Quality

The processed file will have:
- ✅ No duplicate County-Year combinations
- ✅ ED_Visits ≥ 0 (no negatives)
- ✅ Years in valid range (2010-2030)
- ✅ Only valid NC county names
- ✅ Proper data types (integers for counts, text for counties)

**You get clean data without manual cleaning work.**

---

## Typical Data Ranges

Based on NC DETECT data:

**Large Counties** (top 5):
- Wake: ~300,000 visits/year
- Mecklenburg: ~350,000 visits/year  
- Guilford: ~150,000 visits/year
- Forsyth: ~130,000 visits/year
- Cumberland: ~125,000 visits/year

**Medium Counties**:
- 20,000 - 80,000 visits/year

**Small Counties**:
- 1,000 - 20,000 visits/year

**Very Small Counties** (rural):
- May be < 1,000 visits/year
- Some data may be suppressed for privacy (< 11 visits)

---

## Next Steps After Getting Data

1. **Exploratory Analysis**: Trends, outliers, patterns
2. **Visualization**: Maps, time series, comparisons
3. **Statistical Analysis**: Correlations, regressions, forecasting
4. **Reporting**: Tables, figures, summaries
5. **Integration**: Combine with other datasets (demographics, health outcomes)

**The hard part (getting clean data) is done. Now you can focus on analysis.**
