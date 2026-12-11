"""Step 2 - Descriptive + inferential statistics and charts. Writes results.json,
tables/*.csv and charts/*.png."""
import json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.multicomp import pairwise_tukeyhsd

os.makedirs("charts", exist_ok=True); os.makedirs("tables", exist_ok=True)
df = pd.read_csv("hr_data.csv")
R = {}  # all results land here
ALPHA = 0.05

# ---------- chart style ----------
INK, MUTED, A, B, C = "#1F2937", "#6B7280", "#2563EB", "#F59E0B", "#10B981"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#D1D5DB", "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlecolor": INK, "figure.dpi": 130, "savefig.bbox": "tight"})
def save(name): plt.savefig(f"charts/{name}.png"); plt.close()

# ---------- 1. data quality ----------
R["n_rows"], R["n_cols"] = df.shape
R["missing"] = df.isna().sum()[lambda s: s > 0].to_dict()
R["duplicates"] = int(df.duplicated("EmployeeID").sum())
R["attrition_rate"] = float((df.Attrition == "Yes").mean())

# ---------- 2. descriptive statistics ----------
num = ["Age", "MonthlyIncome", "YearsAtCompany", "TotalWorkingYears", "TrainingHoursLastYear",
       "AbsenceDays", "DistanceFromHome", "PercentSalaryHike", "PerformanceScore"]
rows = []
for c in num:
    s = df[c].dropna()
    q1, q3 = s.quantile([.25, .75])
    rows.append({"Variable": c, "N": len(s), "Mean": s.mean(), "Median": s.median(),
                 "Mode": s.mode().iloc[0], "Std Dev": s.std(), "Variance": s.var(),
                 "Min": s.min(), "Q1": q1, "Q3": q3, "Max": s.max(), "IQR": q3 - q1,
                 "CV %": s.std() / s.mean() * 100, "Skewness": s.skew(), "Kurtosis": s.kurt()})
desc = pd.DataFrame(rows); desc.to_csv("tables/descriptive.csv", index=False)
R["desc"] = desc.set_index("Variable").round(3).to_dict("index")

# categorical frequency tables
cats = {}
for c in ["Department", "Gender", "OverTime", "JobSatisfaction", "WorkLifeBalance", "Attrition", "JobLevel"]:
    vc = df[c].value_counts(dropna=False).sort_index()
    cats[c] = pd.DataFrame({"Category": vc.index.astype(str), "Count": vc.values,
                            "Percent": (vc.values / len(df) * 100).round(1)})
pd.concat({k: v for k, v in cats.items()}).reset_index(level=0).rename(columns={"level_0": "Variable"}) \
    .to_csv("tables/categorical.csv", index=False)
R["cat"] = {k: dict(zip(v.Category, v.Percent)) for k, v in cats.items()}

# ---------- 3. normality ----------
norm = []
for c in ["MonthlyIncome", "Age", "PerformanceScore", "YearsAtCompany", "TrainingHoursLastYear"]:
    s = df[c].dropna()
    k2, p = stats.normaltest(s)
    norm.append({"Variable": c, "Skewness": s.skew(), "Kurtosis": s.kurt(),
                 "DAgostino K2": k2, "p-value": p, "Normal at 5%?": "Yes" if p > ALPHA else "No"})
norm = pd.DataFrame(norm); norm.to_csv("tables/normality.csv", index=False)
R["norm"] = norm.set_index("Variable").round(4).to_dict("index")

# ---------- 4. outliers ----------
out = []
for c in ["MonthlyIncome", "YearsAtCompany", "TrainingHoursLastYear", "AbsenceDays", "PerformanceScore", "Age"]:
    s = df[c]; q1, q3 = s.quantile([.25, .75]); i = q3 - q1
    lo, hi = q1 - 1.5 * i, q3 + 1.5 * i
    z = np.abs(stats.zscore(s))
    out.append({"Variable": c, "Lower fence": lo, "Upper fence": hi,
                "IQR outliers": int(((s < lo) | (s > hi)).sum()),
                "% of rows": ((s < lo) | (s > hi)).mean() * 100, "|z| > 3": int((z > 3).sum())})
out = pd.DataFrame(out); out.to_csv("tables/outliers.csv", index=False)
R["outliers"] = out.set_index("Variable").round(2).to_dict("index")

# ---------- 5. correlation ----------
cn = ["PerformanceScore", "JobSatisfaction", "TrainingHoursLastYear", "YearsInCurrentRole",
      "YearsAtCompany", "WorkLifeBalance", "AbsenceDays", "MonthlyIncome", "Age", "DistanceFromHome"]
pear = df[cn].corr(method="pearson"); spear = df[cn].corr(method="spearman")
pear.to_csv("tables/corr_pearson.csv"); spear.to_csv("tables/corr_spearman.csv")
pr = []
for c in cn[1:]:
    d = df[["PerformanceScore", c]].dropna()
    r, p = stats.pearsonr(d.PerformanceScore, d[c])
    rho, p2 = stats.spearmanr(d.PerformanceScore, d[c])
    z = np.arctanh(r); se = 1 / np.sqrt(len(d) - 3)
    lo, hi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
    strength = "negligible" if abs(r) < .1 else "weak" if abs(r) < .3 else "moderate" if abs(r) < .5 else "strong"
    pr.append({"Variable vs PerformanceScore": c, "N": len(d), "Pearson r": r, "95% CI low": lo,
               "95% CI high": hi, "p-value": p, "Spearman rho": rho, "Spearman p": p2,
               "Strength": strength, "Significant (5%)": "Yes" if p < ALPHA else "No"})
pr = pd.DataFrame(pr).sort_values("Pearson r", key=abs, ascending=False)
pr.to_csv("tables/perf_correlations.csv", index=False)
R["perf_corr"] = pr.set_index("Variable vs PerformanceScore").round(4).to_dict("index")

# ---------- 6. hypothesis tests ----------
H = {}
# H1: overtime vs performance (Welch t + Mann-Whitney + Cohen d)
a = df.loc[df.OverTime == "Yes", "PerformanceScore"]; b = df.loc[df.OverTime == "No", "PerformanceScore"]
t, p = stats.ttest_ind(a, b, equal_var=False); u, pu = stats.mannwhitneyu(a, b)
sp = np.sqrt(((len(a) - 1) * a.var() + (len(b) - 1) * b.var()) / (len(a) + len(b) - 2))
lev = stats.levene(a, b)
H["H1_overtime_perf"] = dict(mean_yes=a.mean(), mean_no=b.mean(), n_yes=len(a), n_no=len(b), t=t, p=p,
                             U_p=pu, d=(a.mean() - b.mean()) / sp, levene_p=lev.pvalue)
# H2: ANOVA of performance across departments
groups = [g.PerformanceScore.values for _, g in df.groupby("Department")]
F, pF = stats.f_oneway(*groups); Hk, pH = stats.kruskal(*groups)
ss_b = sum(len(g) * (g.mean() - df.PerformanceScore.mean()) ** 2 for g in groups)
eta2 = ss_b / ((df.PerformanceScore - df.PerformanceScore.mean()) ** 2).sum()
H["H2_dept_anova"] = dict(F=F, p=pF, kruskal_p=pH, eta2=eta2,
                          means=df.groupby("Department").PerformanceScore.mean().round(2).to_dict())
tk = pairwise_tukeyhsd(df.PerformanceScore, df.Department)
tuk = pd.DataFrame(tk._results_table.data[1:], columns=tk._results_table.data[0]); tuk.to_csv("tables/tukey.csv", index=False)
# H3: attrition vs overtime (chi-square) + Cramer's V
def chi(col):
    ct = pd.crosstab(df[col], df.Attrition); c2, p, dof, _ = stats.chi2_contingency(ct)
    v = np.sqrt(c2 / (ct.values.sum() * (min(ct.shape) - 1)))
    rate = (pd.crosstab(df[col], df.Attrition, normalize="index")["Yes"] * 100).round(1).to_dict()
    return dict(chi2=c2, dof=int(dof), p=p, V=v, rates=rate), ct
H["H3_attr_overtime"], ct1 = chi("OverTime"); ct1.to_csv("tables/ct_overtime_attrition.csv")
H["H4_attr_dept"], ct2 = chi("Department"); ct2.to_csv("tables/ct_dept_attrition.csv")
# H5: income leavers vs stayers
a = df.loc[df.Attrition == "Yes", "MonthlyIncome"]; b = df.loc[df.Attrition == "No", "MonthlyIncome"]
t, p = stats.ttest_ind(a, b, equal_var=False); u, pu = stats.mannwhitneyu(a, b)
H["H5_income_attr"] = dict(mean_left=a.mean(), mean_stay=b.mean(), median_left=a.median(), median_stay=b.median(),
                           t=t, p=p, U_p=pu, d=(a.mean() - b.mean()) / np.sqrt((a.var() + b.var()) / 2))
# H6: satisfaction vs attrition (point-biserial)
yb = (df.Attrition == "Yes").astype(int); rpb, ppb = stats.pointbiserialr(yb, df.JobSatisfaction)
H["H6_sat_attr"] = dict(r=rpb, p=ppb)
R["tests"] = {k: {kk: (vv if isinstance(vv, dict) else float(vv)) for kk, vv in v.items()} for k, v in H.items()}

# ---------- 7. regression ----------
d = df.dropna(subset=["WorkLifeBalance"]).copy(); d["OT"] = (d.OverTime == "Yes").astype(int)
m = smf.ols("PerformanceScore ~ JobSatisfaction + TrainingHoursLastYear + YearsInCurrentRole + OT + WorkLifeBalance", d).fit()
coef = pd.DataFrame({"Coefficient": m.params, "Std Err": m.bse, "t": m.tvalues, "p-value": m.pvalues,
                     "CI low": m.conf_int()[0], "CI high": m.conf_int()[1]}).reset_index().rename(columns={"index": "Term"})
coef.to_csv("tables/regression.csv", index=False)
R["reg"] = dict(r2=m.rsquared, adj_r2=m.rsquared_adj, F=m.fvalue, F_p=m.f_pvalue, n=int(m.nobs),
                coef=coef.set_index("Term").round(4).to_dict("index"))
# logistic: attrition
dl = df.copy(); dl["Left"] = (dl.Attrition == "Yes").astype(int); dl["OT"] = (dl.OverTime == "Yes").astype(int)
lg = smf.logit("Left ~ OT + JobSatisfaction + MonthlyIncome + YearsAtCompany + DistanceFromHome", dl).fit(disp=0)
lgt = pd.DataFrame({"Coefficient": lg.params, "Odds ratio": np.exp(lg.params), "p-value": lg.pvalues,
                    "OR CI low": np.exp(lg.conf_int()[0]), "OR CI high": np.exp(lg.conf_int()[1])}).reset_index().rename(columns={"index": "Term"})
lgt.to_csv("tables/logistic.csv", index=False)
R["logit"] = dict(pseudo_r2=lg.prsquared, n=int(lg.nobs), coef=lgt.set_index("Term").round(5).to_dict("index"))

# ---------- 8. trends ----------
hires = df.groupby("HireYear").size()
rec = hires[hires.index >= 2010]
sl = stats.linregress(rec.index, rec.values)
R["trend_hires"] = dict(slope=sl.slope, p=sl.pvalue, r2=sl.rvalue ** 2, first=int(rec.index.min()), last=int(rec.index.max()))
df["TenureBand"] = pd.cut(df.YearsAtCompany, [-1, 1, 3, 5, 10, 50], labels=["0-1", "2-3", "4-5", "6-10", "10+"])
tb = df.groupby("TenureBand", observed=True).agg(Headcount=("EmployeeID", "count"),
        AttritionRate=("Attrition", lambda s: (s == "Yes").mean() * 100), AvgPerformance=("PerformanceScore", "mean"),
        AvgIncome=("MonthlyIncome", "mean"), AvgSatisfaction=("JobSatisfaction", "mean")).round(2)
tb.to_csv("tables/tenure_band.csv"); R["tenure"] = tb.to_dict("index")
dp = df.groupby("Department").agg(Headcount=("EmployeeID", "count"), AttritionRate=("Attrition", lambda s: (s == "Yes").mean() * 100),
        AvgPerformance=("PerformanceScore", "mean"), AvgIncome=("MonthlyIncome", "mean"),
        AvgSatisfaction=("JobSatisfaction", "mean"), AvgAbsence=("AbsenceDays", "mean")).round(2)
dp.to_csv("tables/department_summary.csv"); R["dept"] = dp.to_dict("index")
sat_perf = df.groupby("JobSatisfaction").PerformanceScore.mean().round(2); R["sat_perf"] = sat_perf.to_dict()
ot_sum = df.groupby("OverTime").agg(Perf=("PerformanceScore", "mean"), Absence=("AbsenceDays", "mean"),
                                    WLB=("WorkLifeBalance", "mean"), Attr=("Attrition", lambda s: (s == "Yes").mean() * 100)).round(2)
R["overtime"] = ot_sum.to_dict("index")

# ---------- charts ----------
# 1 distributions
fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
for a_, c, col, ttl in zip(ax, ["MonthlyIncome", "Age", "PerformanceScore"], [A, B, C],
                           ["Monthly income", "Age", "Performance score"]):
    a_.hist(df[c], bins=30, color=col, alpha=.85, edgecolor="white")
    a_.axvline(df[c].mean(), color=INK, ls="--", lw=1.2, label=f"mean {df[c].mean():,.0f}")
    a_.axvline(df[c].median(), color=MUTED, ls=":", lw=1.4, label=f"median {df[c].median():,.0f}")
    a_.set_title(ttl); a_.legend(frameon=False, fontsize=8)
save("01_distributions")
# 2 box plots perf by dept + income by level
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
order = dp.sort_values("AvgPerformance", ascending=False).index
sns.boxplot(data=df, x="Department", y="PerformanceScore", order=order, color=A, width=.55, fliersize=3, ax=ax[0])
ax[0].set_title("Performance score by department"); ax[0].set_xlabel("")
sns.boxplot(data=df, x="JobLevel", y="MonthlyIncome", color=B, width=.55, fliersize=3, ax=ax[1])
ax[1].set_title("Monthly income by job level (outliers visible)")
save("02_boxplots")
# 3 scatter + trend
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
sns.regplot(data=df, x="TrainingHoursLastYear", y="PerformanceScore", scatter_kws=dict(s=10, alpha=.35, color=A),
            line_kws=dict(color=INK, lw=1.8), ax=ax[0]); ax[0].set_title("Training hours vs performance")
sns.regplot(data=df, x="YearsInCurrentRole", y="PerformanceScore", scatter_kws=dict(s=10, alpha=.35, color=C),
            line_kws=dict(color=INK, lw=1.8), ax=ax[1]); ax[1].set_title("Years in role vs performance")
save("03_scatter")
# 4 satisfaction means
fig, ax = plt.subplots(figsize=(5.5, 3.6))
sns.barplot(data=df, x="JobSatisfaction", y="PerformanceScore", color=A, errorbar=("ci", 95), ax=ax)
ax.set_ylim(df.PerformanceScore.mean() - 12, df.PerformanceScore.mean() + 12)
ax.set_title("Mean performance by satisfaction (95% CI)"); save("04_satisfaction")
# 5 heatmap
fig, ax = plt.subplots(figsize=(8.2, 6.4))
sns.heatmap(pear, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, linewidths=.5,
            cbar_kws=dict(shrink=.8), annot_kws=dict(size=7), ax=ax)
ax.set_title("Pearson correlation matrix"); save("05_heatmap")
# 6 attrition overtime + dept
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
r = H["H3_attr_overtime"]["rates"]; ax[0].bar(["No overtime", "Overtime"], [r["No"], r["Yes"]], color=[A, B], width=.5)
for i, v in enumerate([r["No"], r["Yes"]]): ax[0].text(i, v + .6, f"{v:.1f}%", ha="center", color=INK, fontsize=10)
ax[0].set_title("Attrition rate by overtime"); ax[0].set_ylabel("%")
ax[1].bar(dp.index, dp.AttritionRate, color=A, width=.55)
for i, v in enumerate(dp.AttritionRate): ax[1].text(i, v + .5, f"{v:.1f}%", ha="center", color=INK, fontsize=9)
ax[1].set_title("Attrition rate by department")
save("06_attrition")
# 7 trends
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
ax[0].plot(rec.index, rec.values, marker="o", color=A, lw=2)
ax[0].plot(rec.index, sl.intercept + sl.slope * rec.index, color=B, ls="--", label=f"trend {sl.slope:+.1f}/yr (p<0.001)" if sl.pvalue<0.001 else f"trend {sl.slope:+.1f}/yr (p={sl.pvalue:.3f})")
ax[0].set_title("Current employees by hire year"); ax[0].legend(frameon=False)
ax[1].plot(tb.index.astype(str), tb.AttritionRate, marker="o", color=B, lw=2)
for i, v in enumerate(tb.AttritionRate): ax[1].text(i, v + .8, f"{v:.0f}%", ha="center", fontsize=9, color=INK)
ax[1].set_title("Attrition rate by tenure (years)"); ax[1].set_ylim(0, tb.AttritionRate.max() + 8)
save("07_trends")
# 8 regression coef plot
fig, ax = plt.subplots(figsize=(6.5, 3.4))
cf = coef[coef.Term != "Intercept"].copy()
ax.errorbar(cf.Coefficient, range(len(cf)), xerr=[cf.Coefficient - cf["CI low"], cf["CI high"] - cf.Coefficient],
            fmt="o", color=A, ecolor=MUTED, capsize=3)
ax.axvline(0, color=INK, lw=1); ax.set_yticks(range(len(cf))); ax.set_yticklabels(cf.Term); ax.invert_yaxis()
ax.set_title("OLS coefficients with 95% CI"); save("08_regression")

json.dump(R, open("results.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
df.drop(columns="TenureBand").to_csv("hr_data.csv", index=False)
print("done")
