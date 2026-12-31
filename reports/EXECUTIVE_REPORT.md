# Executive Customer Retention & Churn Report
**Project:** `FUTURE_DS_02` — Customer Retention & Churn Analysis  
**Dataset:** Telco Customer Churn (`n = 7,043` customers · `$456.1K` MRR)  
**Prepared for:** Product, Growth, Finance & Retention Leadership  
**Track:** Data Science & Analytics — Future Interns

---

## 1. Executive Summary

Out of **7,043** subscription customers, **1,869 churned (26.54% logo churn)**, representing **$139,130.85/month in lost Monthly Recurring Revenue (30.50% MRR churn)** — or **$1,669,570.20 in annualized recurring revenue (ARR) at risk**. Revenue churn exceeds logo churn because higher-paying customers leave faster (**$74.44/mo** average monthly charge for churned users vs. **$61.27/mo** for retained users).

Three structural drivers explain the vast majority of customer loss:
1. **Month-to-Month Contract Concentration:** **88.55% of all churn (1,655 / 1,869)** occurs on Month-to-Month plans (**42.71% churn** vs. **11.27%** on 1-Year and **2.83%** on 2-Year plans).
2. **The First-6-Months Onboarding Cliff:** **52.94%** of customers in the **0–6 month** cohort churn — accounting for **41.95% of all company churn**. Median tenure of churned users is just **10 months** vs. **38 months** for retained users.
3. **Fiber Optic & Electronic Check Friction:** Fiber Optic users churn at **41.89%** (**$114.3K/mo** — **82.2%** of all lost MRR), and Electronic Check users churn at **45.29%** (**57.3%** of all churn, ~3× higher than AutoPay's **15.2%–16.7%**).

> **Headline Opportunity:** Converting **20%–30% of Month-to-Month customers** to an Annual Plan (lowering their churn toward the 1-Year benchmark of 11.27%) is modeled to save **244–365 customers** and protect **$194K–$291K in Annual Recurring Revenue (ARR)**.

---

## 2. Headline Retention & Lifetime Scorecard

| Metric | Value | Business Context |
|---|---|---|
| **Total Customers** | `7,043` | Retained: `5,174` (`73.46%`) · Churned: `1,869` (`26.54%`) |
| **Monthly Recurring Revenue (MRR)** | `$456,116.60` | Churned MRR: **`$139,130.85`** (**`30.50%`** of MRR) |
| **Annualized Churned ARR** | `$1,669,570.20` | Disproportionately driven by Fiber Optic (`82.2%` of lost MRR) |
| **Average Tenure** | `32.4 months` | Churned: **`18.0m`** (median `10m`) vs. Retained: **`37.6m`** (median `38m`) |
| **Average Monthly Charge (ARPU)** | `$64.76` | Churned: **`$74.44`** vs. Retained: **`$61.27`** (`+$13.18/mo` higher) |
| **Average Lifetime Value (CLV)** | `$2,279.73` | Churned: **`$1,531.80`** vs. Retained: **`$2,549.91`** (`1.66×` higher) |
| **Logistic Regression Model** | `ROC-AUC = 0.841` | `79.77%` classification accuracy across 11 behavioral & plan features |

---

## 3. Cohort, Contract & Driver Analysis

### 3.1 Tenure Cohort Churn (`charts/02_tenure_cohort_and_survival.png`)
| Tenure Cohort | Customers | Churned | Churn Rate % | Share of Total Churn | Churned MRR |
|---|---:|---:|---:|---:|---:|
| **0–6m** | `1,481` | `784` | **`52.94%`** | **`41.95%`** | `$49,896` |
| **7–12m** | `705` | `253` | `35.89%` | `13.54%` | `$19,058` |
| **13–24m** | `1,024` | `294` | `28.71%` | `15.73%` | `$23,082` |
| **25–48m** | `1,594` | `325` | `20.39%` | `17.39%` | `$27,463` |
| **49–72m** | `2,239` | `213` | **`9.51%`** | `11.40%` | `$19,632` |

### 3.2 Contract Type & Heatmap (`charts/03_contract_and_cohort_heatmap.png`)
| Contract | Customers | Churned | Churn Rate % | Share of Total Churn | Churned MRR | Avg Tenure |
|---|---:|---:|---:|---:|---:|---:|
| **Month-to-month** | `3,875` | `1,655` | **`42.71%`** | **`88.55%`** | `$120,847` | `18.0m` |
| **One year** | `1,473` | `166` | `11.27%` | `8.88%` | `$14,118` | `42.0m` |
| **Two year** | `1,695` | `48` | **`2.83%`** | `2.57%` | `$4,165` | `56.7m` |

### 3.3 Internet Service & Payment Method (`charts/04_service_and_payment_drivers.png`)
- **Fiber Optic:** `3,096` users (`$91.50/mo` avg) → **`41.89%` churn** (`$114.3K/mo` lost MRR), vs. **DSL (`18.96%`)** and **No Internet (`7.40%`)**.
- **Electronic Check:** `2,365` users → **`45.29%` churn** (`1,071` lost = `57.3%` of all churn), vs. **Mailed Check (`19.11%`)**, **Bank Transfer AutoPay (`16.71%`)**, and **Credit Card AutoPay (`15.24%`)**.

### 3.4 Protection Add-On Stickiness (`charts/05_protection_addons_stickiness.png`)
| Protection Add-Ons (Security, Backup, Device Prot, Tech Support) | Customers | Churn Rate % | Avg Tenure | Avg CLV |
|---|---:|---:|---:|---:|
| **0 Add-ons** | `2,793` | `29.75%` | `22.5m` | `$783` |
| **1 Add-on** | `1,467` | **`38.85%`** | `24.8m` | `$1,930` |
| **2 Add-ons** | `1,372` | `23.76%` | `38.5m` | `$3,184` |
| **3 Add-ons** | `941` | `12.43%` | `50.1m` | `$4,260` |
| **4 Add-ons** | `470` | **`5.32%`** | `61.5m` | **`$5,666`** |

### 3.5 Statistical Churn Drivers (`charts/06_logistic_drivers_and_sim.png`)
Logistic regression (`ROC-AUC = 0.841`, `79.77%` accuracy) confirms:
- **Top Churn Accelerators:** Month-to-Month Contract (`OR = 2.08×`), Higher Monthly Charges (`OR = 1.68×` per `$25`), Electronic Check (`OR = 1.53×`), Paperless Billing (`OR = 1.48×`), Senior Citizen (`OR = 1.31×`), Fiber Optic (`OR = 1.30×`).
- **Top Retention Anchors:** Two-Year Contract (`OR = 0.49×`), Online Security (`OR = 0.65×`), Longer Tenure (`OR = 0.67×` per 12m), Tech Support (`OR = 0.68×`), Has Dependents (`OR = 0.83×`).

---

## 4. Prioritized Retention Action Plan

| Priority | Action | Target Segment | Timeline | Expected Impact |
|---|---|---|---|---|
| **P1 · Immediate** | **Fix 0–6 Month Onboarding** (Day-7/30/60 check-ins + Fiber install QA) | Month-to-Month `0–6m` (`55.2%` churn) | `0–30 days` | Cut early churn `52.9% → <35%` |
| **P2 · High ROI** | **Annual Plan Migration Offer** (1 month free or 10% loyalty credit) | Month-to-Month Fiber (`>6m` tenure) | `30–60 days` | **`+$194K–$291K/yr` ARR saved** (20–30% conversion) |
| **P3 · Quick Win** | **AutoPay Migration Incentive** (`$5/mo` credit for 3 months) | Electronic Check users (`45.3%` churn) | `0–45 days` | Cut payment-linked churn toward `15–17%` |
| **P4 · Product** | **Bundle Security + Tech Support** into Fiber tiers | 0–1 Add-on Fiber customers | `60–90 days` | Lower churn odds by `~32–35%`; lift CLV |

---

## 5. Data Cleaning & Limitations
- **Cleaning:** Imputed `0.0` for `11` newly-onboarded customers (`tenure = 0`) with blank `TotalCharges` strings; standardized `SeniorCitizen` (`0/1 → No/Yes`); verified `0` duplicates across `7,043` customers.
- **Limitations:** Dataset is a cross-sectional snapshot without explicit cancellation reason surveys, customer support ticket counts, or competitor pricing context; simulation figures represent illustrative sensitivity scenarios rather than causal guarantees.
