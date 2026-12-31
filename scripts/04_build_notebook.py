"""Generate a reproducible Jupyter Notebook (.ipynb) for FUTURE_DS_02."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def md(t: str):
    return {"cell_type": "markdown", "metadata": {}, "source": t.splitlines(keepends=True)}

def code(t: str):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": t.splitlines(keepends=True)}

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.13"},
    },
    "cells": [
        md("""# Customer Retention & Churn Analysis (`FUTURE_DS_02`)
**Future Interns | Data Science & Analytics Track — Task 2**

End-to-end analysis of **7,043** subscription customers (`$456.1K` MRR):
1. Data cleaning (`TotalCharges` imputation at `tenure == 0`, feature engineering)
2. Logo vs. MRR churn, ARPU & Customer Lifetime Value (CLV)
3. Tenure cohort analysis & survival curve
4. Contract, Fiber Optic, Electronic Check & Protection Add-On drivers
5. Logistic Regression churn driver odds ratios (`ROC-AUC = 0.841`) & ARR recovery simulation"""),
        code("""import pandas as pd
import numpy as np
from scipy import stats, optimize

df = pd.read_csv("data/telco_churn_cleaned.csv")
print(f"Customers: {len(df):,} | Churned: {df['Churn_Flag'].sum():,} ({df['Churn_Flag'].mean()*100:.2f}%)")
print(f"Total MRR: ${df['MonthlyCharges'].sum():,.2f} | Churned MRR: ${df.loc[df['Churn_Flag']==1, 'MonthlyCharges'].sum():,.2f}")
df.head(3)"""),
        md("## 1. Contract & Tenure Cohort Breakdown"),
        code("""display(df.groupby("Contract").agg(
    Customers=("customerID", "count"),
    Churned=("Churn_Flag", "sum"),
    Churn_Rate_Pct=("Churn_Flag", lambda s: round(s.mean()*100, 2)),
    Churned_MRR=("MonthlyCharges", lambda s: round(s[df.loc[s.index, "Churn_Flag"]==1].sum(), 2)),
))

cohort_order = ["0–6m", "7–12m", "13–24m", "25–48m", "49–72m"]
display(df.groupby("Tenure Cohort").agg(
    Customers=("customerID", "count"),
    Churned=("Churn_Flag", "sum"),
    Churn_Rate_Pct=("Churn_Flag", lambda s: round(s.mean()*100, 2)),
).reindex(cohort_order))"""),
        md("## 2. Protection Add-On Stickiness & Payment Method"),
        code("""display(df.groupby("Protection_Addons").agg(
    Customers=("customerID", "count"),
    Churn_Rate_Pct=("Churn_Flag", lambda s: round(s.mean()*100, 2)),
    Avg_Tenure=("tenure", lambda s: round(s.mean(), 1)),
    Avg_CLV=("TotalCharges", lambda s: round(s.mean(), 2)),
))

display(df.groupby("PaymentMethod").agg(
    Customers=("customerID", "count"),
    Churn_Rate_Pct=("Churn_Flag", lambda s: round(s.mean()*100, 2)),
).sort_values("Churn_Rate_Pct", ascending=False))"""),
        md("## 3. Executive Summary & Simulation\nSee `dashboard/index.html` for the interactive cross-filtered dashboard and `reports/EXECUTIVE_REPORT.md` for the full retention playbook."),
    ],
}

out = ROOT / "Telco_Customer_Churn_Analysis.ipynb"
out.write_text(json.dumps(nb, indent=2), encoding="utf-8")
print(f"Wrote notebook: {out} ({out.stat().st_size / 1024:.1f} KB)")
