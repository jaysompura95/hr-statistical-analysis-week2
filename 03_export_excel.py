"""Step 3 - Export all statistical outputs to Excel. The Descriptive sheet uses live
Excel formulas pointing at the Data sheet so it recalculates if data changes."""
import json, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

df = pd.read_csv("hr_data.csv"); R = json.load(open("results.json"))
wb = Workbook(); F = "Arial"
HDR = PatternFill("solid", fgColor="1F2937"); ALT = PatternFill("solid", fgColor="F3F4F6")
thin = Side(style="thin", color="D1D5DB")

def style_header(ws, row, ncol):
    for c in range(1, ncol + 1):
        x = ws.cell(row, c); x.font = Font(name=F, bold=True, color="FFFFFF", size=10); x.fill = HDR
        x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def dump(name, frame, title=None, note=None, pcols=(), widths=None):
    ws = wb.create_sheet(name); r = 1
    if title:
        ws.cell(1, 1, title).font = Font(name=F, bold=True, size=13); r = 2
    if note:
        ws.cell(r, 1, note).font = Font(name=F, italic=True, size=9, color="6B7280"); r += 1
    r += 1; h = r
    for j, c in enumerate(frame.columns, 1): ws.cell(h, j, c)
    style_header(ws, h, len(frame.columns))
    for i, row in enumerate(frame.itertuples(index=False), h + 1):
        for j, v in enumerate(row, 1):
            if hasattr(v, "item"): v = v.item()
            c = ws.cell(i, j, v); c.font = Font(name=F, size=10)
            if isinstance(v, float):
                c.number_format = "0.00E+00" if frame.columns[j - 1] in pcols or "p-value" in str(frame.columns[j - 1]) else "#,##0.000"
            if (i - h) % 2 == 0: c.fill = ALT
    for j, c in enumerate(frame.columns, 1):
        ws.column_dimensions[L(j)].width = (widths or {}).get(c, max(12, min(30, len(str(c)) + 4)))
    ws.freeze_panes = ws.cell(h + 1, 1)
    return ws

# README
ws = wb.active; ws.title = "README"
lines = [("HR Statistical Analysis - exported outputs", True),
 ("Week 2: Statistical Analysis & Trend Identification", False), ("", False),
 ("DATA NOTE: the Week 1 file was not available, so this workbook uses a SYNTHETIC, seeded HR dataset (n=1,470) with the same structure as the IBM HR Attrition data. Replace hr_data.csv and re-run the scripts to reproduce with real data.", False), ("", False),
 ("Sheets", True),
 ("Data - the analysed employee table (23 columns)", False),
 ("Descriptive - LIVE Excel formulas on the Data sheet (mean, median, mode, SD, quartiles, skew, kurtosis)", False),
 ("Categorical - frequency tables", False), ("Normality - D'Agostino K2 test per variable", False),
 ("Outliers - IQR fences and z-score counts", False), ("Corr_Pearson / Corr_Spearman - full matrices", False),
 ("Perf_Correlations - performance vs each HR metric with 95% CI and p-values", False),
 ("Hypothesis_Tests - t-tests, ANOVA, chi-square, point-biserial summary", False),
 ("Tukey - post-hoc department comparisons", False), ("Regression - OLS for performance; Logistic for attrition", False),
 ("Trends - tenure band, department and hire-year summaries", False), ("", False),
 ("Significance level used throughout: alpha = 0.05. p-values shown in scientific notation.", False)]
for i, (t, b) in enumerate(lines, 1):
    c = ws.cell(i, 1, t); c.font = Font(name=F, bold=b, size=13 if i == 1 else 10); c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 110
ws.row_dimensions[4].height = 42

# Data
wd = wb.create_sheet("Data")
for j, c in enumerate(df.columns, 1): wd.cell(1, j, c)
style_header(wd, 1, len(df.columns))
for i, row in enumerate(df.itertuples(index=False), 2):
    for j, v in enumerate(row, 1):
        if pd.isna(v): continue
        if hasattr(v, "item"): v = v.item()
        wd.cell(i, j, v).font = Font(name=F, size=10)
for j in range(1, len(df.columns) + 1): wd.column_dimensions[L(j)].width = 16
wd.freeze_panes = "B2"; n = len(df) + 1
col = {c: L(i + 1) for i, c in enumerate(df.columns)}

# Descriptive with live formulas
ws = wb.create_sheet("Descriptive")
ws["A1"] = "Descriptive statistics (live formulas on Data sheet)"; ws["A1"].font = Font(name=F, bold=True, size=13)
heads = ["Variable", "N", "Mean", "Median", "Mode", "Std Dev", "Variance", "Min", "Q1", "Q3", "Max", "IQR", "CV %", "Skewness", "Kurtosis"]
for j, h in enumerate(heads, 1): ws.cell(3, j, h)
style_header(ws, 3, len(heads))
vars_ = ["Age", "MonthlyIncome", "YearsAtCompany", "TotalWorkingYears", "TrainingHoursLastYear", "AbsenceDays", "DistanceFromHome", "PercentSalaryHike", "PerformanceScore"]
for i, v in enumerate(vars_, 4):
    rg = f"Data!${col[v]}$2:${col[v]}${n}"
    fm = [v, f"=COUNT({rg})", f"=AVERAGE({rg})", f"=MEDIAN({rg})", f"=MODE({rg})", f"=STDEV({rg})", f"=VAR({rg})",
          f"=MIN({rg})", f"=QUARTILE({rg},1)", f"=QUARTILE({rg},3)", f"=MAX({rg})", f"=J{i}-I{i}", f"=F{i}/C{i}*100",
          f"=SKEW({rg})", f"=KURT({rg})"]
    for j, x in enumerate(fm, 1):
        c = ws.cell(i, j, x); c.font = Font(name=F, size=10); c.number_format = "#,##0.00" if j > 1 else "General"
        if j == 2: c.number_format = "#,##0"
ws.column_dimensions["A"].width = 24
for j in range(2, 16): ws.column_dimensions[L(j)].width = 12
ws.cell(14, 1, "Quartiles use Excel QUARTILE (inclusive method), identical to pandas default. CV % = SD / Mean x 100.").font = Font(name=F, italic=True, size=9, color="6B7280")
ws.freeze_panes = "B4"

cat = pd.read_csv("tables/categorical.csv"); dump("Categorical", cat, "Categorical frequency tables")
dump("Normality", pd.read_csv("tables/normality.csv"), "Normality tests (D'Agostino-Pearson)", "H0: data are normally distributed. p <= 0.05 rejects normality.")
dump("Outliers", pd.read_csv("tables/outliers.csv"), "Outlier detection", "Fences = Q1 - 1.5*IQR and Q3 + 1.5*IQR.")
for nm, f in [("Corr_Pearson", "corr_pearson"), ("Corr_Spearman", "corr_spearman")]:
    m = pd.read_csv(f"tables/{f}.csv").rename(columns={"Unnamed: 0": "Variable"})
    w = dump(nm, m, nm.replace("_", " ") + " correlation matrix")
    for row in w.iter_rows(min_row=4, min_col=2):
        for c in row: c.number_format = "0.00"
dump("Perf_Correlations", pd.read_csv("tables/perf_correlations.csv"), "Correlation of PerformanceScore with other HR metrics",
     "Pearson CI via Fisher z-transform. Strength: |r|<0.1 negligible, <0.3 weak, <0.5 moderate, else strong.",
     pcols=("p-value", "Spearman p"), widths={"Variable vs PerformanceScore": 30})

T = R["tests"]; ht = pd.DataFrame([
 ["H1 Overtime vs performance", "Welch t-test", "Mean performance equal for overtime / no overtime", T["H1_overtime_perf"]["t"], T["H1_overtime_perf"]["p"], f"Cohen d = {T['H1_overtime_perf']['d']:.2f}"],
 ["H2 Department vs performance", "One-way ANOVA", "Mean performance equal across 5 departments", T["H2_dept_anova"]["F"], T["H2_dept_anova"]["p"], f"eta-squared = {T['H2_dept_anova']['eta2']:.4f}"],
 ["H3 Overtime vs attrition", "Chi-square independence", "Attrition independent of overtime", T["H3_attr_overtime"]["chi2"], T["H3_attr_overtime"]["p"], f"Cramer's V = {T['H3_attr_overtime']['V']:.3f}"],
 ["H4 Department vs attrition", "Chi-square independence", "Attrition independent of department", T["H4_attr_dept"]["chi2"], T["H4_attr_dept"]["p"], f"Cramer's V = {T['H4_attr_dept']['V']:.3f}"],
 ["H5 Income: leavers vs stayers", "Welch t-test", "Mean income equal for leavers / stayers", T["H5_income_attr"]["t"], T["H5_income_attr"]["p"], f"Cohen d = {T['H5_income_attr']['d']:.2f}"],
 ["H6 Satisfaction vs attrition", "Point-biserial r", "No correlation between satisfaction and attrition", T["H6_sat_attr"]["r"], T["H6_sat_attr"]["p"], f"r = {T['H6_sat_attr']['r']:.3f}"]],
 columns=["Hypothesis", "Test", "Null hypothesis (H0)", "Statistic", "p-value", "Effect size"])
ht["Decision (alpha 0.05)"] = ["Reject H0" if p < .05 else "Fail to reject H0" for p in ht["p-value"]]
dump("Hypothesis_Tests", ht, "Inferential tests summary", widths={"Hypothesis": 30, "Test": 24, "Null hypothesis (H0)": 48, "Effect size": 22, "Decision (alpha 0.05)": 20})
dump("Tukey", pd.read_csv("tables/tukey.csv"), "Tukey HSD post-hoc: performance by department")
ws = dump("Regression", pd.read_csv("tables/regression.csv"), "OLS: PerformanceScore ~ JobSatisfaction + Training + YearsInRole + Overtime + WorkLifeBalance",
          f"R2 = {R['reg']['r2']:.3f}, adjusted R2 = {R['reg']['adj_r2']:.3f}, F = {R['reg']['F']:.1f}, n = {R['reg']['n']}")
lg = pd.read_csv("tables/logistic.csv")
start = ws.max_row + 3
ws.cell(start, 1, f"Logistic regression: Attrition (pseudo R2 = {R['logit']['pseudo_r2']:.3f}, n = {R['logit']['n']})").font = Font(name=F, bold=True, size=11)
for j, c in enumerate(lg.columns, 1): ws.cell(start + 1, j, c)
style_header(ws, start + 1, len(lg.columns))
for i, row in enumerate(lg.itertuples(index=False), start + 2):
    for j, v in enumerate(row, 1):
        c = ws.cell(i, j, v.item() if hasattr(v, "item") else v); c.font = Font(name=F, size=10)
        if isinstance(v, float): c.number_format = "0.00E+00" if lg.columns[j - 1] == "p-value" else "#,##0.0000"
ws.column_dimensions["A"].width = 26
# trends
tb = pd.read_csv("tables/tenure_band.csv"); dp = pd.read_csv("tables/department_summary.csv")
ws = dump("Trends", tb, "Tenure band summary")
s = ws.max_row + 3; ws.cell(s, 1, "Department summary").font = Font(name=F, bold=True, size=11)
for j, c in enumerate(dp.columns, 1): ws.cell(s + 1, j, c)
style_header(ws, s + 1, len(dp.columns))
for i, row in enumerate(dp.itertuples(index=False), s + 2):
    for j, v in enumerate(row, 1):
        c = ws.cell(i, j, v.item() if hasattr(v, "item") else v); c.font = Font(name=F, size=10)
        if isinstance(v, float): c.number_format = "#,##0.00"
hy = df.groupby("HireYear").size().reset_index(name="Current employees"); hy = hy[hy.HireYear >= 2010]
s2 = ws.max_row + 3; ws.cell(s2, 1, "Current employees by hire year (2010+), survivorship caveat applies").font = Font(name=F, bold=True, size=11)
for j, c in enumerate(hy.columns, 1): ws.cell(s2 + 1, j, c)
style_header(ws, s2 + 1, 2)
for i, row in enumerate(hy.itertuples(index=False), s2 + 2):
    for j, v in enumerate(row, 1): ws.cell(i, j, int(v)).font = Font(name=F, size=10)
ws.column_dimensions["A"].width = 18
wb.save("HR_Statistical_Analysis_Outputs.xlsx"); print("saved")
