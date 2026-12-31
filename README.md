# 📊 Customer Retention & Churn Analysis — `FUTURE_DS_02`

![Track](https://img.shields.io/badge/Track-Data%20Science%20%26%20Analytics-1E3A5F?style=flat-square)
![Future Interns](https://img.shields.io/badge/Future%20Interns-Task%202-0D9488?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.13%20%7C%20Pandas%20%7C%20SciPy-2563EB?style=flat-square)
![Model](https://img.shields.io/badge/Churn%20Model-ROC--AUC%200.841-059669?style=flat-square)
![Dashboard](https://img.shields.io/badge/Dashboard-Interactive%20HTML%20%2B%20Chart.js-D97706?style=flat-square)

An end-to-end **SaaS & subscription retention analytics** project analyzing **7,043 customers ($456.1K MRR)** from the **Telco Customer Churn** dataset. Built for **Future Interns — Data Science & Analytics Track (Task 2)** to uncover why customers leave, quantify revenue at risk, and model actionable retention levers.

---

## 💡 Headline Insights

| Finding | Metric | Business Impact |
|---|---|---|
| **1. Revenue Churn > Logo Churn** | `26.5%` logo vs. **`30.5%` MRR churn** | Lost **`$139.1K/mo` (`$1.67M ARR`)** — churned users pay `+$13.18/mo` more |
| **2. Month-to-Month Cliff** | **`88.6%`** of all churn | Month-to-month churns at **`42.7%`** vs. `11.3%` (1-yr) and `2.8%` (2-yr) |
| **3. First-6-Months Danger Zone** | **`52.9%`** churn in `0–6m` | **`42.0%` of all churn** happens in the first 6 months (median churn tenure: `10m`) |
| **4. Fiber & E-Check Leaks** | `41.9%` Fiber / `45.3%` E-Check | Fiber drives `82.2%` of lost MRR; E-Check users churn `~3×` AutoPay (`15–17%`) |
| **5. Protection Add-On Moat** | `4` add-ons → **`5.3%` churn** | Customers with 4 add-ons average **`61.5m` tenure & `$5,666` CLV** |
| **6. Annual Migration Upside** | `20–30%` migration | Modeled to save **`244–365` customers** and **`$194K–$291K/yr` ARR** |

---

## 🖥️ Interactive Retention & Churn Dashboard

👉 **Live Dashboard:** **https://shreyachawla56.github.io/FUTURE_DS_02/dashboard/** *(or open `dashboard/index.html` locally)*

- **6 live KPI cards** cross-filtered by **Contract · Tenure Cohort · Internet Service · Payment Method** across all `7,043` customers
- **5 interactive tabs**: *Retention Overview · Cohorts & Survival · Churn Drivers & Risk · ARR Recovery Simulator · Retention Playbook*
- **Real-time ARR Recovery Simulator**: adjust Month-to-Month → Annual migration (`0–60%`) and E-Check → AutoPay migration (`0–70%`) to model customers saved & ARR recovered

---

## 📈 Visual Analysis Previews

### 1. Logo vs. MRR Churn, ARPU & Lifetime Value (CLV)
![Churn Overview and MRR](charts/01_churn_overview_and_mrr.png)

### 2. First-6-Months Cliff & 72-Month Retention Curve
![Tenure Cohort and Survival](charts/02_tenure_cohort_and_survival.png)

### 3. Contract Churn & Cohort Heatmap
![Contract and Cohort Heatmap](charts/03_contract_and_cohort_heatmap.png)

### 4. Internet Service & Payment Method Churn Leaks
![Service and Payment Drivers](charts/04_service_and_payment_drivers.png)

### 5. Protection Add-On Stickiness & Price Tiers
![Protection Addons Stickiness](charts/05_protection_addons_stickiness.png)

### 6. Logistic Regression Churn Drivers (`AUC = 0.841`) & ARR Recovery
![Logistic Drivers and Simulation](charts/06_logistic_drivers_and_sim.png)

---

## 📁 Repository Structure

```text
FUTURE_DS_02/
├── data/
│   ├── telco_churn_raw.csv            # Raw Telco Customer Churn dataset (7,043 rows)
│   ├── telco_churn_cleaned.csv        # Cleaned & enriched customer table
│   └── analysis_summary.json          # Exact KPIs, cohorts, survival, odds ratios & simulation
├── scripts/
│   ├── 01_clean_and_analyze.py        # Cleaning, cohorting, CLV & logistic regression (SciPy)
│   ├── 02_generate_charts.py          # Generates 6 publication-grade 260 DPI PNG charts
│   ├── 03_build_dashboard.py          # Builds self-contained interactive HTML dashboard
│   └── 04_build_notebook.py           # Generates reproducible Jupyter Notebook
├── charts/                            # 6 executive PNG charts
├── dashboard/
│   └── index.html                     # Zero-server interactive retention dashboard
├── reports/
│   └── EXECUTIVE_REPORT.md            # Full consulting report & retention playbook
├── Telco_Customer_Churn_Analysis.ipynb # Reproducible walkthrough notebook
├── LINKEDIN_POST.md                   # Ready-to-publish LinkedIn post
└── README.md
```

---

## ▶️ How to Reproduce

```bash
pip install pandas numpy matplotlib scipy
python scripts/01_clean_and_analyze.py
python scripts/02_generate_charts.py
python scripts/03_build_dashboard.py
```

---

## 📚 Credits
- 📄 Full Report: **[`reports/EXECUTIVE_REPORT.md`](reports/EXECUTIVE_REPORT.md)**
- 🌐 Dataset: [Telco Customer Churn (Kaggle)](https://www.kaggle.com/datasets/blastchar/telco-customer-churn)
- 🏢 Internship: [Future Interns](https://www.linkedin.com/company/future-interns/) — Data Science & Analytics Track (`FUTURE_DS_02`)
