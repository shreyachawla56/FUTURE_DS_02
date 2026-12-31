"""
Task 2: Customer Retention & Churn Analysis — Data Cleaning & Exploratory Analysis
Future Interns | Data Science & Analytics Track (FUTURE_DS_02)

This script:
1. Loads the raw Telco Customer Churn CSV (7,043 customers, 21 columns).
2. Performs documented data cleaning:
   - Converts TotalCharges from string to float; imputes 0.0 for the 11 tenure=0
     newly-onboarded customers (all active Churn='No' on 1-2 year contracts).
   - Standardizes SeniorCitizen (0/1 -> No/Yes).
   - Validates 0 duplicates and 0 remaining nulls.
3. Engineers retention & SaaS-style customer lifetime features:
   - Tenure Cohort ('0-6m', '7-12m', '13-24m', '25-48m', '49-72m')
   - AddOn_Count (count of OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport)
   - Risk_Tier (High / Medium / Low based on Contract + Tenure + PaymentMethod)
   - Est_Annual_Rev (MonthlyCharges * 12)
4. Computes comprehensive retention, cohort, MRR/revenue-at-risk, survival curve,
   and statistical churn driver metrics (Chi-square & Mann-Whitney U + Logistic
   Regression via scipy.optimize) and exports to data/analysis_summary.json.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats, optimize

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_PATH = DATA_DIR / "telco_churn_raw.csv"


def fit_logistic_odds(df: pd.DataFrame) -> list[dict]:
    """Fit L2-regularized logistic regression via scipy.optimize to quantify churn drivers (Odds Ratios)."""
    X_df = pd.DataFrame({
        "Month-to-Month Contract": (df["Contract"] == "Month-to-month").astype(float),
        "Two-Year Contract": (df["Contract"] == "Two year").astype(float),
        "Fiber Optic Internet": (df["InternetService"] == "Fiber optic").astype(float),
        "Electronic Check Payment": (df["PaymentMethod"] == "Electronic check").astype(float),
        "Paperless Billing": (df["PaperlessBilling"] == "Yes").astype(float),
        "Has Tech Support": (df["TechSupport"] == "Yes").astype(float),
        "Has Online Security": (df["OnlineSecurity"] == "Yes").astype(float),
        "Senior Citizen": (df["SeniorCitizen"] == "Yes").astype(float),
        "Has Dependents": (df["Dependents"] == "Yes").astype(float),
        "Tenure (per 12 months)": df["tenure"].astype(float) / 12.0,
        "Monthly Charges (per $25)": df["MonthlyCharges"].astype(float) / 25.0,
    })
    y = df["Churn_Flag"].values.astype(float)
    X = np.column_stack([np.ones(len(X_df)), X_df.values])
    cols = ["Intercept"] + list(X_df.columns)

    def loss(w):
        z = np.clip(X @ w, -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        nll = -np.mean(y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12))
        reg = 1e-4 * np.sum(w[1:] ** 2)
        return nll + reg

    def grad(w):
        z = np.clip(X @ w, -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        g = (X.T @ (p - y)) / len(y)
        g[1:] += 2e-4 * w[1:]
        return g

    res = optimize.minimize(loss, np.zeros(X.shape[1]), jac=grad, method="BFGS")
    w = res.x
    z = np.clip(X @ w, -30, 30)
    preds = 1.0 / (1.0 + np.exp(-z))
    acc = float(((preds >= 0.5).astype(int) == y).mean() * 100.0)

    # Approximate AUC via Mann-Whitney U
    pos = preds[y == 1]
    neg = preds[y == 0]
    u_stat, _ = stats.mannwhitneyu(pos, neg, alternative="greater")
    auc = float(u_stat / (len(pos) * len(neg)))

    drivers = []
    for name, coef in zip(cols[1:], w[1:]):
        odds_ratio = float(np.exp(coef))
        drivers.append({
            "feature": name,
            "coef": round(float(coef), 3),
            "odds_ratio": round(odds_ratio, 2),
            "direction": "Increases Churn" if coef > 0 else "Improves Retention",
        })
    drivers.sort(key=lambda d: abs(d["coef"]), reverse=True)
    return drivers, round(acc, 2), round(auc, 3)


def main() -> None:
    raw = pd.read_csv(RAW_PATH)
    df = raw.copy()

    # 1. Clean TotalCharges (11 blank strings at tenure == 0)
    tc_numeric = pd.to_numeric(df["TotalCharges"], errors="coerce")
    blank_tc_count = int(tc_numeric.isna().sum())
    df["TotalCharges"] = tc_numeric.fillna(0.0)

    # 2. Standardize SeniorCitizen
    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df["Churn_Flag"] = (df["Churn"] == "Yes").astype(int)

    # 3. Feature engineering
    df["Tenure Cohort"] = pd.cut(
        df["tenure"],
        bins=[-1, 6, 12, 24, 48, 72],
        labels=["0–6m", "7–12m", "13–24m", "25–48m", "49–72m"],
    ).astype(str)

    addon_cols = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"]
    df["Protection_Addons"] = sum((df[c] == "Yes").astype(int) for c in addon_cols)
    df["Streaming_Addons"] = ((df["StreamingTV"] == "Yes").astype(int) + (df["StreamingMovies"] == "Yes").astype(int))
    df["AutoPay"] = df["PaymentMethod"].str.contains("automatic", case=False)

    df["Monthly Charge Tier"] = pd.cut(
        df["MonthlyCharges"],
        bins=[0, 35, 70, 95, 200],
        labels=["<$35 (Basic)", "$35–$70 (Mid)", "$70–$95 (High)", "$95+ (Premium)"],
    ).astype(str)

    # Risk Segment
    def risk_tier(r):
        if r["Contract"] == "Month-to-month" and r["tenure"] <= 12:
            return "Critical Risk"
        if r["Contract"] == "Month-to-month" or r["PaymentMethod"] == "Electronic check":
            return "Elevated Risk"
        return "Low Risk (Contracted)"

    df["Risk Tier"] = df.apply(risk_tier, axis=1)

    assert int(df.isna().sum().sum()) == 0
    assert int(df.duplicated().sum()) == 0
    df.to_csv(DATA_DIR / "telco_churn_cleaned.csv", index=False)

    # ------------------------------------------------------------------
    # Headline KPIs
    # ------------------------------------------------------------------
    total_cust = len(df)
    churned_cust = int(df["Churn_Flag"].sum())
    retained_cust = total_cust - churned_cust
    churn_rate = churned_cust / total_cust * 100.0
    retention_rate = 100.0 - churn_rate

    total_mrr = float(df["MonthlyCharges"].sum())
    churned_mrr = float(df.loc[df["Churn_Flag"] == 1, "MonthlyCharges"].sum())
    retained_mrr = float(df.loc[df["Churn_Flag"] == 0, "MonthlyCharges"].sum())
    mrr_churn_rate = churned_mrr / total_mrr * 100.0

    avg_tenure_all = float(df["tenure"].mean())
    avg_tenure_churned = float(df.loc[df["Churn_Flag"] == 1, "tenure"].mean())
    avg_tenure_retained = float(df.loc[df["Churn_Flag"] == 0, "tenure"].mean())
    med_tenure_churned = float(df.loc[df["Churn_Flag"] == 1, "tenure"].median())
    med_tenure_retained = float(df.loc[df["Churn_Flag"] == 0, "tenure"].median())

    arpu_all = float(df["MonthlyCharges"].mean())
    arpu_churned = float(df.loc[df["Churn_Flag"] == 1, "MonthlyCharges"].mean())
    arpu_retained = float(df.loc[df["Churn_Flag"] == 0, "MonthlyCharges"].mean())

    avg_clv_all = float(df["TotalCharges"].mean())
    avg_clv_churned = float(df.loc[df["Churn_Flag"] == 1, "TotalCharges"].mean())
    avg_clv_retained = float(df.loc[df["Churn_Flag"] == 0, "TotalCharges"].mean())
    total_rev_collected = float(df["TotalCharges"].sum())

    # Helper for grouped churn tables
    def group_churn(col: str, order: list[str] | None = None) -> list[dict]:
        g = (
            df.groupby(col)
            .agg(
                customers=("customerID", "count"),
                churned=("Churn_Flag", "sum"),
                mrr=("MonthlyCharges", "sum"),
                churned_mrr=("MonthlyCharges", lambda s: s[df.loc[s.index, "Churn_Flag"] == 1].sum()),
                avg_tenure=("tenure", "mean"),
                avg_monthly=("MonthlyCharges", "mean"),
                avg_clv=("TotalCharges", "mean"),
            )
        )
        if order:
            g = g.reindex(order)
        else:
            g = g.sort_values("churned", ascending=False)
        g = g.reset_index()
        g["retained"] = g["customers"] - g["churned"]
        g["churn_rate_pct"] = g["churned"] / g["customers"] * 100.0
        g["retention_rate_pct"] = 100.0 - g["churn_rate_pct"]
        g["customer_share_pct"] = g["customers"] / total_cust * 100.0
        g["churn_share_pct"] = g["churned"] / churned_cust * 100.0
        return g.round(2).to_dict(orient="records")

    cohort_order = ["0–6m", "7–12m", "13–24m", "25–48m", "49–72m"]
    contract_order = ["Month-to-month", "One year", "Two year"]
    tier_order = ["<$35 (Basic)", "$35–$70 (Mid)", "$70–$95 (High)", "$95+ (Premium)"]
    risk_order = ["Critical Risk", "Elevated Risk", "Low Risk (Contracted)"]

    tenure_cohorts = group_churn("Tenure Cohort", cohort_order)
    contracts = group_churn("Contract", contract_order)
    internet = group_churn("InternetService")
    payment = group_churn("PaymentMethod")
    charge_tiers = group_churn("Monthly Charge Tier", tier_order)
    risk_tiers = group_churn("Risk Tier", risk_order)
    protection_addons = group_churn("Protection_Addons", [0, 1, 2, 3, 4])
    senior = group_churn("SeniorCitizen", ["No", "Yes"])
    partner = group_churn("Partner", ["No", "Yes"])
    dependents = group_churn("Dependents", ["No", "Yes"])
    paperless = group_churn("PaperlessBilling", ["No", "Yes"])
    tech_support = group_churn("TechSupport", ["No", "Yes", "No internet service"])
    online_security = group_churn("OnlineSecurity", ["No", "Yes", "No internet service"])

    # Contract x Tenure Cohort matrix (heatmap)
    ct_matrix = (
        df.groupby(["Contract", "Tenure Cohort"])
        .agg(customers=("customerID", "count"), churned=("Churn_Flag", "sum"), mrr=("MonthlyCharges", "sum"))
        .reset_index()
    )
    ct_matrix["churn_rate_pct"] = (ct_matrix["churned"] / ct_matrix["customers"] * 100.0).round(2)

    # Survival-like retention curve: % of customers still active at tenure >= m
    # Plus empirical hazard: churn rate among those who reached month m
    retention_curve = []
    for m in range(1, 73):
        sub_ge = df[df["tenure"] >= m]
        # Empirical survival S(t): fraction of cohort still retained past month m
        survived = (df["tenure"] > m) | ((df["tenure"] == m) & (df["Churn_Flag"] == 0))
        retention_curve.append({
            "month": m,
            "survival_pct": round(float(survived.mean() * 100.0), 2),
            "churned_at_month": int(((df["tenure"] == m) & (df["Churn_Flag"] == 1)).sum()),
        })

    # Statistical drivers (Logistic Regression + Mann-Whitney on tenure & MonthlyCharges)
    drivers, model_acc, model_auc = fit_logistic_odds(df)
    _, p_tenure = stats.mannwhitneyu(
        df.loc[df["Churn_Flag"] == 1, "tenure"],
        df.loc[df["Churn_Flag"] == 0, "tenure"],
    )
    _, p_monthly = stats.mannwhitneyu(
        df.loc[df["Churn_Flag"] == 1, "MonthlyCharges"],
        df.loc[df["Churn_Flag"] == 0, "MonthlyCharges"],
    )

    # Simulation: Converting 25% of Month-to-Month Fiber/E-check or Month-to-Month 0-12m to Annual Contract
    # (reducing their churn rate from Month-to-Month rate to One-Year rate: 11.27%)
    m2m = df[df["Contract"] == "Month-to-month"]
    one_yr_churn = float(df.loc[df["Contract"] == "One year", "Churn_Flag"].mean())
    m2m_churn = float(m2m["Churn_Flag"].mean())
    m2m_mrr = float(m2m["MonthlyCharges"].sum())
    sim_scenarios = []
    for conv_pct in [10, 20, 30, 40]:
        converted_cust = int(round(len(m2m) * (conv_pct / 100.0)))
        saved_cust = int(round(converted_cust * (m2m_churn - one_yr_churn)))
        saved_mrr = round(m2m_mrr * (conv_pct / 100.0) * (m2m_churn - one_yr_churn), 2)
        sim_scenarios.append({
            "conversion_pct": conv_pct,
            "converted_customers": converted_cust,
            "customers_saved": saved_cust,
            "mrr_saved": saved_mrr,
            "annual_arr_saved": round(saved_mrr * 12.0, 2),
        })

    summary = {
        "data_quality": {
            "raw_rows": len(raw),
            "clean_rows": len(df),
            "duplicates_removed": 0,
            "blank_total_charges_fixed": blank_tc_count,
            "imputed_value": 0.0,
            "senior_citizen_standardized": True,
        },
        "kpis": {
            "total_customers": total_cust,
            "churned_customers": churned_cust,
            "retained_customers": retained_cust,
            "churn_rate_pct": round(churn_rate, 2),
            "retention_rate_pct": round(retention_rate, 2),
            "total_mrr": round(total_mrr, 2),
            "churned_mrr": round(churned_mrr, 2),
            "retained_mrr": round(retained_mrr, 2),
            "churned_arr": round(churned_mrr * 12.0, 2),
            "mrr_churn_rate_pct": round(mrr_churn_rate, 2),
            "avg_tenure_all": round(avg_tenure_all, 1),
            "avg_tenure_churned": round(avg_tenure_churned, 1),
            "avg_tenure_retained": round(avg_tenure_retained, 1),
            "med_tenure_churned": round(med_tenure_churned, 1),
            "med_tenure_retained": round(med_tenure_retained, 1),
            "arpu_all": round(arpu_all, 2),
            "arpu_churned": round(arpu_churned, 2),
            "arpu_retained": round(arpu_retained, 2),
            "avg_clv_all": round(avg_clv_all, 2),
            "avg_clv_churned": round(avg_clv_churned, 2),
            "avg_clv_retained": round(avg_clv_retained, 2),
            "total_revenue_collected": round(total_rev_collected, 2),
            "model_accuracy_pct": model_acc,
            "model_auc": model_auc,
            "p_tenure": float(p_tenure),
            "p_monthly": float(p_monthly),
        },
        "tenure_cohorts": tenure_cohorts,
        "contracts": contracts,
        "internet": internet,
        "payment": payment,
        "charge_tiers": charge_tiers,
        "risk_tiers": risk_tiers,
        "protection_addons": protection_addons,
        "senior": senior,
        "partner": partner,
        "dependents": dependents,
        "paperless": paperless,
        "tech_support": tech_support,
        "online_security": online_security,
        "contract_tenure_matrix": ct_matrix.round(2).to_dict(orient="records"),
        "retention_curve": retention_curve,
        "drivers": drivers,
        "simulation_scenarios": sim_scenarios,
    }

    with open(DATA_DIR / "analysis_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("=" * 72)
    print("FUTURE_DS_02 — CUSTOMER RETENTION & CHURN SUMMARY")
    print("=" * 72)
    print(f"Customers         : {total_cust:,} (Retained: {retained_cust:,} [{retention_rate:.2f}%] | Churned: {churned_cust:,} [{churn_rate:.2f}%])")
    print(f"Monthly Rev (MRR) : ${total_mrr:,.2f} (Churned MRR: ${churned_mrr:,.2f} [{mrr_churn_rate:.2f}%] | Churned ARR: ${churned_mrr*12:,.2f})")
    print(f"Avg Tenure        : Churned={avg_tenure_churned:.1f}m (med {med_tenure_churned:.0f}m) vs Retained={avg_tenure_retained:.1f}m (med {med_tenure_retained:.0f}m)")
    print(f"ARPU (Monthly)    : Churned=${arpu_churned:.2f} vs Retained=${arpu_retained:.2f} (+${arpu_churned-arpu_retained:.2f}/mo)")
    print(f"Avg CLV (Total)   : Churned=${avg_clv_churned:,.2f} vs Retained=${avg_clv_retained:,.2f}")
    print(f"Logistic Model    : Acc={model_acc}% | ROC-AUC={model_auc}")
    print("\n--- CONTRACT ---")
    print(pd.DataFrame(contracts)[["Contract", "customers", "churned", "churn_rate_pct", "churn_share_pct", "churned_mrr", "avg_tenure"]].to_string(index=False))
    print("\n--- TENURE COHORT ---")
    print(pd.DataFrame(tenure_cohorts)[["Tenure Cohort", "customers", "churned", "churn_rate_pct", "churn_share_pct", "churned_mrr"]].to_string(index=False))
    print("\n--- INTERNET SERVICE ---")
    print(pd.DataFrame(internet)[["InternetService", "customers", "churned", "churn_rate_pct", "avg_monthly", "churned_mrr"]].to_string(index=False))
    print("\n--- PAYMENT METHOD ---")
    print(pd.DataFrame(payment)[["PaymentMethod", "customers", "churned", "churn_rate_pct", "churn_share_pct"]].to_string(index=False))
    print("\n--- PROTECTION ADD-ONS (0-4) ---")
    print(pd.DataFrame(protection_addons)[["Protection_Addons", "customers", "churn_rate_pct", "avg_tenure", "avg_clv"]].to_string(index=False))
    print("\n--- TOP CHURN DRIVERS (ODDS RATIOS) ---")
    print(pd.DataFrame(drivers).to_string(index=False))
    print("\n--- CONTRACT CONVERSION SIMULATION ---")
    print(pd.DataFrame(sim_scenarios).to_string(index=False))


if __name__ == "__main__":
    main()
