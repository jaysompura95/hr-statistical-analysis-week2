# HR Statistical Analysis & Trend Identification (Week 2)

Descriptive statistics, correlation, hypothesis testing (t-test, ANOVA, chi-square) and OLS/logistic regression on employee performance and attrition.

**Data note:** uses a synthetic, seeded dataset (1,470 employees) modelled on the IBM HR Attrition structure. To use real data, replace `hr_data.csv` (same columns) and re-run.

## Run
```bash
pip install pandas numpy scipy statsmodels matplotlib seaborn openpyxl
python 01_generate_data.py   # creates hr_data.csv
python 02_analysis.py        # stats, tables, charts
python 03_export_excel.py    # Excel export
```

## Files
- `HR_Statistical_Analysis_Report.docx` - full report
- `HR_Statistical_Analysis_Outputs.xlsx` - raw statistical outputs
- `charts/` - visualisations

## Key findings
Overtime is linked to lower performance and ~2.8x odds of attrition; job satisfaction is the strongest correlate of performance (r = 0.47); department has no significant effect.
