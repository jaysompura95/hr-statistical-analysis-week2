"""Step 1 - Build the HR dataset (synthetic, seeded, reproducible).

The Week 1 dataset was not available, so this script produces a 1,470-row
employee table with the same shape as the well-known IBM HR Attrition data.
To use your own Week 1 file instead, save it as hr_data.csv with the same
column names (or edit the column list in 02_analysis.py).
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 1470

dept = rng.choice(["Sales", "R&D", "HR", "Finance", "IT"], N, p=[0.28, 0.38, 0.07, 0.12, 0.15])
roles = {"Sales": ["Sales Executive", "Sales Rep", "Sales Manager"],
         "R&D": ["Research Scientist", "Lab Technician", "R&D Manager"],
         "HR": ["HR Executive", "HR Manager"],
         "Finance": ["Analyst", "Finance Manager"],
         "IT": ["Developer", "Data Analyst", "IT Manager"]}
role = np.array([rng.choice(roles[d]) for d in dept])

age = np.clip(rng.normal(37, 9, N), 20, 60).round().astype(int)
gender = rng.choice(["Male", "Female"], N, p=[0.58, 0.42])
education = rng.choice([1, 2, 3, 4, 5], N, p=[0.11, 0.19, 0.39, 0.27, 0.04])
total_years = np.clip(age - 20 - rng.integers(0, 6, N) + rng.normal(0, 2, N), 0, 40).round().astype(int)
years_company = np.minimum(np.clip(rng.gamma(2.0, 3.2, N), 0, 38).round().astype(int), total_years)
years_role = np.minimum(np.clip(years_company * rng.uniform(0.3, 1, N), 0, 18).round().astype(int), years_company)
since_promo = np.minimum(np.clip(rng.gamma(1.5, 1.8, N), 0, 15).round().astype(int), years_company)

level = np.clip(1 + (total_years / 9).round() + rng.integers(-1, 2, N), 1, 5).astype(int)
income = (2200 + level * 2300 + total_years * 85 + (gender == "Male") * 0
          + rng.normal(0, 900, N))
income = np.where(rng.random(N) < 0.012, income * rng.uniform(1.8, 2.6, N), income)  # a few extreme earners
income = np.clip(income, 1500, None).round(-1).astype(int)

overtime = rng.choice(["Yes", "No"], N, p=[0.28, 0.72])
distance = np.clip(rng.gamma(1.6, 5.5, N), 1, 29).round().astype(int)
job_sat = rng.choice([1, 2, 3, 4], N, p=[0.20, 0.19, 0.31, 0.30])
wlb = np.clip(np.round(3.0 - 0.45 * (overtime == "Yes") + rng.normal(0, 0.85, N)), 1, 4).astype(int)
training = np.clip(rng.normal(28, 11, N) + 2.0 * (level - 3), 0, 80).round().astype(int)
hike = np.clip(rng.normal(15, 3.6, N), 11, 25).round().astype(int)
absence = np.clip(rng.poisson(5 + 2.2 * (overtime == "Yes") + 0.5 * (job_sat <= 2)), 0, 30)

# Performance score (0-100): driven by satisfaction, training, tenure, overtime strain
perf = (58 + 3.2 * job_sat + 0.12 * training + 0.35 * years_role
        - 2.5 * (overtime == "Yes") + 1.0 * (wlb - 2.5) + rng.normal(0, 6.5, N))
perf = np.clip(perf, 20, 100).round(1)
rating = pd.cut(perf, [0, 55, 70, 82, 92, 101], labels=[1, 2, 3, 4, 5]).astype(int)

# Attrition (logistic): overtime, low satisfaction, low income, short tenure raise risk
logit = (-2.0 + 1.1 * (overtime == "Yes") - 0.45 * (job_sat - 2.5)
         - 0.00018 * (income - 6500) - 0.10 * years_company + 0.03 * distance)
attr = rng.random(N) < 1 / (1 + np.exp(-logit))

hire_year = 2025 - years_company
hire_year = np.clip(hire_year + rng.integers(-0, 1, N), 1988, 2025)

df = pd.DataFrame({
    "EmployeeID": np.arange(1001, 1001 + N), "Age": age, "Gender": gender, "Department": dept,
    "JobRole": role, "JobLevel": level, "Education": education, "TotalWorkingYears": total_years,
    "YearsAtCompany": years_company, "YearsInCurrentRole": years_role,
    "YearsSinceLastPromotion": since_promo, "HireYear": hire_year, "MonthlyIncome": income,
    "PercentSalaryHike": hike, "OverTime": overtime, "DistanceFromHome": distance,
    "JobSatisfaction": job_sat, "WorkLifeBalance": wlb, "TrainingHoursLastYear": training,
    "AbsenceDays": absence, "PerformanceScore": perf, "PerformanceRating": rating,
    "Attrition": np.where(attr, "Yes", "No"),
}).astype({"WorkLifeBalance": "Int64"})

# ~1.5% of work-life-balance answers missing (realistic survey non-response)
df.loc[rng.random(N) < 0.015, "WorkLifeBalance"] = pd.NA
df.to_csv("hr_data.csv", index=False)
print(df.shape, "attrition rate:", round((df.Attrition == "Yes").mean() * 100, 1), "%")
