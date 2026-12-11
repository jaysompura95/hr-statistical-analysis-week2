<div align="center">

# 📊 HR Statistical Analysis & Trend Identification

**What drives employee performance and attrition? A statistics-first look at 1,470 employees.**

![Python](https://img.shields.io/badge/Python-3.10+-2563EB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data-1F2937?style=for-the-badge&logo=pandas&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-Stats-F59E0B?style=for-the-badge&logo=scipy&logoColor=white)
![Statsmodels](https://img.shields.io/badge/Statsmodels-Regression-10B981?style=for-the-badge)
![Status](https://img.shields.io/badge/Week%202-Complete-10B981?style=for-the-badge)

</div>

---

## ✨ At a glance

| | |
|---|---|
| **Goal** | Turn raw HR data into statistically sound, actionable insights |
| **Data** | 1,470 employees · 23 variables · 5 departments |
| **Methods** | Descriptive stats · Normality · Outliers · Correlation · t-test · ANOVA · Chi-square · OLS · Logistic |
| **Deliverables** | Word report · Excel outputs · Reproducible Python scripts |

> **Data note:** this project uses a **synthetic, seeded** dataset modelled on the public IBM HR Attrition structure. Results demonstrate the methods and are not facts about a real company. Swap in real data by replacing `hr_data.csv` (same columns) and re-running.

---

## 🔑 Key findings

| # | Insight | Evidence |
|:-:|---|---|
| 1 | **Overtime hurts performance and retention** | Performance −3.1 pts (p < 0.001) · attrition 13.8% vs 5.5% · odds of leaving ≈ 2.8× |
| 2 | **Job satisfaction is the top performance correlate** | Pearson r = 0.47 · +3.4 pts per satisfaction level |
| 3 | **Pay and tenure protect against attrition** | Leavers earn ≈ 2,520 less/month (Cohen's d = −0.68) · attrition falls from 10.8% (year 0–1) to 3.2% (10+ yrs) |
| 4 | **Department is not the lever** | ANOVA p = 0.87 · chi-square p = 0.82 |
| 5 | **Five drivers explain 32% of performance** | OLS R² = 0.323, all predictors significant |

---

## 📈 Visual highlights

<table>
<tr>
<td width="50%"><img src="charts/01_distributions.png" alt="Distributions"/><br/><sub><b>Distributions</b> · income and tenure are right-skewed</sub></td>
<td width="50%"><img src="charts/05_heatmap.png" alt="Correlation heatmap"/><br/><sub><b>Correlation matrix</b> · satisfaction leads</sub></td>
</tr>
<tr>
<td width="50%"><img src="charts/06_attrition.png" alt="Attrition"/><br/><sub><b>Attrition</b> · driven by overtime, not department</sub></td>
<td width="50%"><img src="charts/07_trends.png" alt="Trends"/><br/><sub><b>Trends</b> · attrition drops with tenure</sub></td>
</tr>
</table>

---

## 🧪 Methodology

| Question | Method | Why |
|---|---|---|
| Typical value & spread | Mean, median, SD, IQR, skewness | Median/IQR are robust to skew |
| Normality | D'Agostino-Pearson | Chooses parametric vs non-parametric |
| Outliers | IQR fences + \|z\| > 3 | Robust rule plus cross-check |
| Linear association | Pearson r (+ Spearman) with Fisher-z CI | Spearman confirms robustness |
| Two-group means | Welch t-test + Mann-Whitney | No equal-variance assumption |
| 3+ group means | ANOVA + Kruskal-Wallis + Tukey | Omnibus, non-parametric check, post-hoc |
| Categorical association | Chi-square + Cramér's V | Significance and strength |
| Joint drivers | OLS & logistic regression | Isolate each factor |

Every test reports an **effect size** alongside the p-value (α = 0.05).

---

## 🗂️ Project structure

```
.
├── 01_generate_data.py                  # builds the seeded HR dataset
├── 02_analysis.py                       # statistics, tables, charts
├── 03_export_excel.py                   # Excel export (live formulas on Descriptive sheet)
├── hr_data.csv                          # analysed dataset
├── HR_Statistical_Analysis_Report.docx  # full 11-page report
├── HR_Statistical_Analysis_Outputs.xlsx # raw statistical outputs
└── charts/                              # 8 visualisations
```

---

## 🚀 Quick start

```bash
git clone https://github.com/jaysompura95/hr-statistical-analysis-week2.git
cd hr-statistical-analysis-week2
pip install pandas numpy scipy statsmodels matplotlib seaborn openpyxl

python 01_generate_data.py   # skip if you use your own hr_data.csv
python 02_analysis.py
python 03_export_excel.py
```

---

## ⚠️ Limitations

- Synthetic data: built-in relationships mean real-world effect sizes will differ.
- Observational design: associations are not causal.
- Attrition is a snapshot, so trends carry survivorship bias; monthly headcount data would allow proper time-series work.

---

<div align="center">

**Built by [Jay Sompura](https://github.com/jaysompura95)** · B.Sc. Data Science · Dehradun

</div>
