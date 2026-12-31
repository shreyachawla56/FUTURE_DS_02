"""
Build the interactive client-ready Customer Retention & Churn Dashboard (dashboard/index.html)
for FUTURE_DS_02. Embeds all 7,043 cleaned customer records for instant cross-filtering
and real-time contract-migration ARR simulation.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DASH_DIR = ROOT / "dashboard"
DASH_DIR.mkdir(exist_ok=True)


def main() -> None:
    df = pd.read_csv(DATA_DIR / "telco_churn_cleaned.csv")
    with open(DATA_DIR / "analysis_summary.json", "r", encoding="utf-8") as f:
        s = json.load(f)

    contracts = ["Month-to-month", "One year", "Two year"]
    cohorts = ["0–6m", "7–12m", "13–24m", "25–48m", "49–72m"]
    internets = sorted(df["InternetService"].unique().tolist())
    payments = sorted(df["PaymentMethod"].unique().tolist())
    risks = ["Critical Risk", "Elevated Risk", "Low Risk (Contracted)"]

    cm = {v: i for i, v in enumerate(contracts)}
    chm = {v: i for i, v in enumerate(cohorts)}
    im = {v: i for i, v in enumerate(internets)}
    pm = {v: i for i, v in enumerate(payments)}
    rm = {v: i for i, v in enumerate(risks)}

    # Row: [contractIdx, cohortIdx, internetIdx, paymentIdx, riskIdx, tenure, monthlyCharges, totalCharges, addons, churnFlag]
    rows = [
        [
            cm[c],
            chm[co],
            im[inet],
            pm[pay],
            rm[rk],
            int(ten),
            round(float(mc), 2),
            round(float(tc), 2),
            int(ad),
            int(cf),
        ]
        for c, co, inet, pay, rk, ten, mc, tc, ad, cf in zip(
            df["Contract"],
            df["Tenure Cohort"],
            df["InternetService"],
            df["PaymentMethod"],
            df["Risk Tier"],
            df["tenure"],
            df["MonthlyCharges"],
            df["TotalCharges"],
            df["Protection_Addons"],
            df["Churn_Flag"],
        )
    ]

    payload = {
        "contracts": contracts,
        "cohorts": cohorts,
        "internets": internets,
        "payments": payments,
        "risks": risks,
        "rows": rows,
        "drivers": s["drivers"],
        "model_auc": s["kpis"]["model_auc"],
        "model_acc": s["kpis"]["model_accuracy_pct"],
    }
    data_json = json.dumps(payload, separators=(",", ":"))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Customer Retention &amp; Churn Dashboard | FUTURE_DS_02</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<style>
  :root {{
    --bg: #F1F5F9;
    --surface: #FFFFFF;
    --surface-alt: #F8FAFC;
    --border: #E2E8F0;
    --text: #0F172A;
    --muted: #64748B;
    --navy: #1E3A5F;
    --blue: #2563EB;
    --teal: #0D9488;
    --teal-soft: #CCFBF1;
    --amber: #D97706;
    --amber-soft: #FEF3C7;
    --coral: #DC2626;
    --coral-soft: #FEE2E2;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
    --radius: 12px;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }}
  .header {{
    background: linear-gradient(135deg, #0F172A 0%, #1E3A5F 100%);
    color: #FFFFFF;
    padding: 18px 28px;
    position: sticky;
    top: 0;
    z-index: 40;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.18);
  }}
  .header-inner {{
    max-width: 1400px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }}
  .brand-title {{ display: flex; align-items: center; gap: 12px; }}
  .brand-badge {{
    background: var(--teal);
    color: #fff;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    padding: 4px 9px;
    border-radius: 6px;
  }}
  .brand-title h1 {{ font-size: 19px; font-weight: 700; letter-spacing: -0.02em; }}
  .brand-sub {{ font-size: 12.5px; color: #CBD5E1; margin-top: 2px; }}
  .filters {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}
  .filter-group {{ display: flex; flex-direction: column; gap: 2px; }}
  .filter-group label {{
    font-size: 10px; text-transform: uppercase; letter-spacing: 0.06em; color: #94A3B8; font-weight: 600;
  }}
  .filter-group select {{
    background: rgba(255,255,255,0.12);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 7px;
    padding: 6px 10px;
    font-size: 12.5px;
    font-family: inherit;
    cursor: pointer;
    min-width: 132px;
    outline: none;
  }}
  .filter-group select option {{ color: var(--text); background: #FFFFFF; }}
  .btn-reset {{
    margin-top: 14px;
    background: rgba(255,255,255,0.1);
    color: #E2E8F0;
    border: 1px solid rgba(255,255,255,0.24);
    border-radius: 7px;
    padding: 6px 12px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }}
  .btn-reset:hover {{ background: rgba(255,255,255,0.22); color: #fff; }}
  .tabs-wrap {{ background: var(--surface); border-bottom: 1px solid var(--border); }}
  .tabs {{ max-width: 1400px; margin: 0 auto; padding: 0 28px; display: flex; gap: 4px; overflow-x: auto; }}
  .tab-btn {{
    background: transparent; border: none; border-bottom: 3px solid transparent;
    padding: 13px 16px; font-size: 13.5px; font-weight: 600; color: var(--muted);
    cursor: pointer; white-space: nowrap;
  }}
  .tab-btn:hover {{ color: var(--navy); }}
  .tab-btn.active {{ color: var(--navy); border-bottom-color: var(--teal); }}
  .container {{ max-width: 1400px; margin: 22px auto 40px; padding: 0 28px; }}
  .filter-status {{
    font-size: 12.5px; color: var(--muted); margin-bottom: 14px;
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
  }}
  .pill {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 600; }}
  .pill-teal {{ background: var(--teal-soft); color: #0F766E; }}
  .pill-amber {{ background: var(--amber-soft); color: #B45309; }}
  .pill-coral {{ background: var(--coral-soft); color: #B91C1C; }}
  .pill-slate {{ background: #E2E8F0; color: #334155; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 14px; margin-bottom: 20px; }}
  @media (max-width: 1200px) {{ .kpi-grid {{ grid-template-columns: repeat(3, 1fr); }} }}
  @media (max-width: 680px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  .kpi-card {{
    background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 15px 16px; box-shadow: var(--shadow); position: relative; overflow: hidden;
  }}
  .kpi-card::before {{ content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px; background: var(--navy); }}
  .kpi-card.teal::before {{ background: var(--teal); }}
  .kpi-card.amber::before {{ background: var(--amber); }}
  .kpi-card.coral::before {{ background: var(--coral); }}
  .kpi-card.blue::before {{ background: var(--blue); }}
  .kpi-label {{ font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); }}
  .kpi-value {{ font-size: 24px; font-weight: 800; color: var(--text); margin: 5px 0 3px; font-variant-numeric: tabular-nums; }}
  .kpi-sub {{ font-size: 11.5px; color: var(--muted); font-weight: 500; }}
  .grid-equal {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }}
  @media (max-width: 1024px) {{ .grid-equal {{ grid-template-columns: 1fr; }} }}
  .card {{
    background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 18px 20px; box-shadow: var(--shadow);
  }}
  .card-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 14px; }}
  .card-title {{ font-size: 14.5px; font-weight: 700; color: var(--text); }}
  .card-sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .chart-box {{ position: relative; height: 295px; width: 100%; }}
  .table-wrap {{ overflow-x: auto; border: 1px solid var(--border); border-radius: 8px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  th {{
    background: var(--surface-alt); color: var(--muted); font-weight: 700; text-transform: uppercase;
    font-size: 10.5px; letter-spacing: 0.04em; padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--border);
  }}
  th.num, td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  td {{ padding: 9px 12px; border-bottom: 1px solid #F1F5F9; }}
  .pos {{ color: #0F766E; font-weight: 600; }}
  .neg {{ color: #DC2626; font-weight: 700; }}
  .warn {{ color: #B45309; font-weight: 600; }}
  .sim-controls {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 20px; background: var(--surface-alt);
    border: 1px solid var(--border); border-radius: 10px; padding: 16px 20px; margin-bottom: 18px;
  }}
  @media (max-width: 760px) {{ .sim-controls {{ grid-template-columns: 1fr; }} }}
  .slider-label {{ display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; margin-bottom: 6px; }}
  .slider-val {{ color: var(--teal); font-weight: 800; }}
  input[type=range] {{ width: 100%; accent-color: var(--teal); cursor: pointer; }}
  .sim-kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 16px; }}
  @media (max-width: 820px) {{ .sim-kpi-row {{ grid-template-columns: repeat(2, 1fr); }} }}
  .insight-card {{
    background: var(--surface); border: 1px solid var(--border); border-left: 4px solid var(--navy);
    border-radius: 10px; padding: 16px 18px; box-shadow: var(--shadow);
  }}
  .insight-card.coral {{ border-left-color: var(--coral); }}
  .insight-card.teal {{ border-left-color: var(--teal); }}
  .insight-card.amber {{ border-left-color: var(--amber); }}
  .insight-card h3 {{ font-size: 14px; font-weight: 700; margin-bottom: 6px; }}
  .insight-card p {{ font-size: 13px; color: #334155; }}
  .rec-meta {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }}
  .callout-note {{
    background: #EFF6FF; border: 1px solid #BFDBFE; color: #1E3A8A;
    border-radius: 8px; padding: 11px 14px; font-size: 12.5px; margin-bottom: 16px;
  }}
  .tab-panel {{ display: none; }}
  .tab-panel.active {{ display: block; }}
  .footer {{
    text-align: center; padding: 20px 28px 30px; font-size: 12px; color: var(--muted);
    border-top: 1px solid var(--border); background: var(--surface);
  }}
</style>
</head>
<body>

<header class="header">
  <div class="header-inner">
    <div>
      <div class="brand-title">
        <span class="brand-badge">FUTURE_DS_02</span>
        <h1>Customer Retention &amp; Churn Dashboard</h1>
      </div>
      <div class="brand-sub">Subscription &amp; Retention Analytics · Telco Customer Churn Dataset (n = 7,043 customers · $456.1K MRR)</div>
    </div>
    <div class="filters">
      <div class="filter-group">
        <label for="fContract">Contract</label>
        <select id="fContract"><option value="ALL">All Contracts</option></select>
      </div>
      <div class="filter-group">
        <label for="fCohort">Tenure Cohort</label>
        <select id="fCohort"><option value="ALL">All Cohorts</option></select>
      </div>
      <div class="filter-group">
        <label for="fInternet">Internet Service</label>
        <select id="fInternet"><option value="ALL">All Services</option></select>
      </div>
      <div class="filter-group">
        <label for="fPayment">Payment Method</label>
        <select id="fPayment"><option value="ALL">All Methods</option></select>
      </div>
      <button class="btn-reset" id="btnReset">Reset Filters</button>
    </div>
  </div>
</header>

<div class="tabs-wrap">
  <nav class="tabs">
    <button class="tab-btn active" data-tab="overview">Retention Overview</button>
    <button class="tab-btn" data-tab="cohorts">Cohorts &amp; Survival</button>
    <button class="tab-btn" data-tab="drivers">Churn Drivers &amp; Risk</button>
    <button class="tab-btn" data-tab="simulator">ARR Recovery Simulator</button>
    <button class="tab-btn" data-tab="playbook">Retention Playbook</button>
  </nav>
</div>

<main class="container">
  <div class="filter-status">
    <div id="sliceSummary">Showing all <strong>7,043</strong> customers.</div>
    <div><span class="pill pill-teal">Interactive Cross-Filtered · Exact Customer-Level Data</span></div>
  </div>

  <section class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Active / Total</div>
      <div class="kpi-value" id="kCust">0</div>
      <div class="kpi-sub" id="kCustSub">Retained: 0%</div>
    </div>
    <div class="kpi-card coral">
      <div class="kpi-label">Logo Churn Rate</div>
      <div class="kpi-value" id="kChurn">0.0%</div>
      <div class="kpi-sub" id="kChurnSub">0 churned customers</div>
    </div>
    <div class="kpi-card amber">
      <div class="kpi-label">Churned MRR</div>
      <div class="kpi-value" id="kMrrLost">$0</div>
      <div class="kpi-sub" id="kMrrSub">0% of $0 MRR</div>
    </div>
    <div class="kpi-card teal">
      <div class="kpi-label">Avg Tenure</div>
      <div class="kpi-value" id="kTenure">0m</div>
      <div class="kpi-sub" id="kTenSub">Churned vs Retained</div>
    </div>
    <div class="kpi-card blue">
      <div class="kpi-label">Avg Monthly (ARPU)</div>
      <div class="kpi-value" id="kArpu">$0</div>
      <div class="kpi-sub" id="kArpuSub">Churned vs Retained</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Avg Lifetime (CLV)</div>
      <div class="kpi-value" id="kClv">$0</div>
      <div class="kpi-sub" id="kClvSub">Churned vs Retained</div>
    </div>
  </section>

  <!-- TAB 1: OVERVIEW -->
  <section class="tab-panel active" id="tab-overview">
    <div class="grid-equal">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Churn Rate by Contract Type</div>
            <div class="card-sub">Month-to-month contracts drive 88.6% of all customer churn</div>
          </div>
          <span class="pill pill-coral">Contract Cliff</span>
        </div>
        <div class="chart-box"><canvas id="cContract"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Churn Rate by Tenure Cohort</div>
            <div class="card-sub">52.9% of customers in the 0–6m cohort churn — early onboarding is critical</div>
          </div>
          <span class="pill pill-amber">Cohort Risk</span>
        </div>
        <div class="chart-box"><canvas id="cCohort"></canvas></div>
      </div>
    </div>

    <div class="grid-equal">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Churn Rate by Internet Service</div>
            <div class="card-sub">Fiber Optic users churn at 41.9% and represent 82.2% of lost MRR</div>
          </div>
          <span class="pill pill-coral">Product Risk</span>
        </div>
        <div class="chart-box"><canvas id="cInternet"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Churn Rate by Payment Method</div>
            <div class="card-sub">Electronic Check users churn ~3× more than AutoPay customers</div>
          </div>
          <span class="pill pill-teal">Billing Lever</span>
        </div>
        <div class="chart-box"><canvas id="cPayment"></canvas></div>
      </div>
    </div>
  </section>

  <!-- TAB 2: COHORTS & SURVIVAL -->
  <section class="tab-panel" id="tab-cohorts">
    <div class="grid-equal">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Active Retention Curve (Months 1–72)</div>
            <div class="card-sub">Share of customers remaining active past each tenure month</div>
          </div>
        </div>
        <div class="chart-box"><canvas id="cSurvival"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Protection Add-Ons vs. Churn Rate</div>
            <div class="card-sub">Bundling OnlineSecurity, Backup, DeviceProtection &amp; TechSupport locks in retention</div>
          </div>
          <span class="pill pill-teal">Stickiness</span>
        </div>
        <div class="chart-box"><canvas id="cAddons"></canvas></div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <div class="card-title">Tenure Cohort Breakdown Table</div>
          <div class="card-sub">Customer volume, churn rate, lost MRR, and lifetime value across cohorts</div>
        </div>
      </div>
      <div class="table-wrap">
        <table id="tCohorts">
          <thead>
            <tr>
              <th>Tenure Cohort</th>
              <th class="num">Customers</th>
              <th class="num">Churned</th>
              <th class="num">Churn Rate %</th>
              <th class="num">Churned MRR</th>
              <th class="num">Avg Monthly ($)</th>
              <th class="num">Avg CLV ($)</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 3: CHURN DRIVERS & RISK -->
  <section class="tab-panel" id="tab-drivers">
    <div class="grid-equal">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Statistical Churn Drivers (Logistic Regression)</div>
            <div class="card-sub" id="modelMeta">Log-odds impact (ROC-AUC = 0.841, Accuracy = 79.8%)</div>
          </div>
          <span class="pill pill-slate">Full Dataset</span>
        </div>
        <div class="chart-box"><canvas id="cDrivers"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Customer Risk Tier Segmentation</div>
            <div class="card-sub">Critical = Month-to-Month ≤12m | Elevated = Month-to-Month &gt;12m or E-Check</div>
          </div>
          <span class="pill pill-coral">Actionable Tiers</span>
        </div>
        <div class="chart-box"><canvas id="cRisk"></canvas></div>
      </div>
    </div>
  </section>

  <!-- TAB 4: ARR RECOVERY SIMULATOR -->
  <section class="tab-panel" id="tab-simulator">
    <div class="callout-note">
      <strong>Annual Plan &amp; AutoPay Retention Simulator:</strong> Models converting a share of <strong>Month-to-Month</strong> customers in your active filter slice to an Annual Contract (reducing their churn rate toward the 1-Year benchmark of <strong>11.27%</strong>), plus migrating <strong>Electronic Check</strong> users toward AutoPay. <em>Illustrative sensitivity model for SaaS/subscription planning.</em>
    </div>
    <div class="sim-controls">
      <div>
        <div class="slider-label">
          <span>Month-to-Month → Annual Contract Migration</span>
          <span class="slider-val" id="simConvVal">25%</span>
        </div>
        <input type="range" id="simConv" min="0" max="60" step="5" value="25" />
      </div>
      <div>
        <div class="slider-label">
          <span>Electronic Check → AutoPay Migration</span>
          <span class="slider-val" id="simPayVal">30%</span>
        </div>
        <input type="range" id="simPay" min="0" max="70" step="5" value="30" />
      </div>
    </div>

    <div class="sim-kpi-row">
      <div class="kpi-card coral">
        <div class="kpi-label">Baseline Churned ARR</div>
        <div class="kpi-value" id="sBaseArr">$0</div>
        <div class="kpi-sub" id="sBaseCust">0 churned customers</div>
      </div>
      <div class="kpi-card teal">
        <div class="kpi-label">Projected Customers Saved</div>
        <div class="kpi-value" id="sSavedCust">0</div>
        <div class="kpi-sub" id="sNewChurn">New churn rate: 0%</div>
      </div>
      <div class="kpi-card blue">
        <div class="kpi-label">Projected MRR Saved</div>
        <div class="kpi-value" id="sSavedMrr">$0</div>
        <div class="kpi-sub">Monthly recurring revenue</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Projected Annual ARR Saved</div>
        <div class="kpi-value" id="sSavedArr">$0</div>
        <div class="kpi-sub" id="sArrPct">0% of churned ARR recovered</div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <div class="card-title">Baseline vs. Post-Intervention Churned ARR ($K/yr)</div>
          <div class="card-sub">Combined impact of annual-plan incentives + AutoPay migration</div>
        </div>
      </div>
      <div class="chart-box"><canvas id="cSimArr"></canvas></div>
    </div>
  </section>

  <!-- TAB 5: RETENTION PLAYBOOK -->
  <section class="tab-panel" id="tab-playbook">
    <div class="grid-equal">
      <div class="insight-card coral">
        <h3>R1 · Fix the First-90-Day Onboarding Cliff (0–6m = 52.9% Churn)</h3>
        <p><strong>42.0% of all churn</strong> happens in the first 6 months. Launch structured day-7/30/60 check-ins, proactive Fiber speed/installation QA, and early-life value milestones.</p>
        <div class="rec-meta"><span class="pill pill-coral">Target: Cut 0–6m churn 52.9% → &lt;35%</span><span class="pill pill-slate">0–30 Days</span></div>
      </div>
      <div class="insight-card teal">
        <h3>R2 · Annual Plan Migration Campaign (Save $194K–$291K ARR)</h3>
        <p>Offer Month-to-Month Fiber customers a <strong>1-month-free or 10% loyalty discount</strong> to switch to a 1-Year contract (churn drops from <strong>42.7% → 11.3%</strong>).</p>
        <div class="rec-meta"><span class="pill pill-teal">Impact: 244–365 customers saved</span><span class="pill pill-slate">30–60 Days</span></div>
      </div>
      <div class="insight-card amber">
        <h3>R3 · Migrate Electronic Check Users to AutoPay</h3>
        <p>Electronic Check drives <strong>57.3% of all churn (45.3% rate)</strong> vs. 15–17% on AutoPay. Offer a <strong>$5/mo AutoPay credit</strong> for 3 months to eliminate involuntary/friction churn.</p>
        <div class="rec-meta"><span class="pill pill-amber">Target: 30%+ AutoPay adoption</span><span class="pill pill-slate">0–45 Days</span></div>
      </div>
      <div class="insight-card">
        <h3>R4 · Bundle Online Security &amp; Tech Support Into Fiber</h3>
        <p>Customers with <strong>3–4 protection add-ons</strong> churn at just <strong>5.3%–12.4%</strong> (vs 38.9% with 1 add-on). Include OnlineSecurity + TechSupport in Fiber tiers to build product stickiness.</p>
        <div class="rec-meta"><span class="pill pill-teal">OR = 0.65×–0.68× churn odds</span><span class="pill pill-slate">60–90 Days</span></div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <div class="card-title">Data Cleaning &amp; Quality Audit</div>
          <div class="card-sub">Full transparency from raw Telco CSV to analytics-ready dataset</div>
        </div>
        <span class="pill pill-teal">Verified</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Step</th><th>Issue Found</th><th>Remediation</th><th class="num">Rows</th></tr></thead>
          <tbody>
            <tr><td>1. Numeric Cast</td><td><code>TotalCharges</code> stored as string due to whitespace</td><td>Cast to float; imputed <code>0.0</code> for <code>tenure == 0</code> active accounts</td><td class="num">11</td></tr>
            <tr><td>2. Standardization</td><td><code>SeniorCitizen</code> encoded as 0/1 vs Yes/No elsewhere</td><td>Mapped <code>0 → No</code>, <code>1 → Yes</code> for consistent segmentation</td><td class="num">7,043</td></tr>
            <tr><td>3. Feature Prep</td><td>No tenure cohorts, add-on stickiness, or risk tiers</td><td>Engineered <code>Tenure Cohort</code>, <code>Protection_Addons</code>, <code>Risk Tier</code></td><td class="num">7,043</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <strong>FUTURE_DS_02 · Customer Retention &amp; Churn Analysis</strong> — Built for Future Interns (Data Science &amp; Analytics Track) · Dataset: Telco Customer Churn (n = 7,043).
</footer>

<script>
const RAW = {data_json};
const charts = {{}};
const fmtUsd = (v, d=0) => (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US', {{minimumFractionDigits:d, maximumFractionDigits:d}});
const fmtK = (v) => {{ const a=Math.abs(v), s=v<0?'-':''; return a>=1e6 ? s+'$'+(a/1e6).toFixed(2)+'M' : a>=1e3 ? s+'$'+(a/1e3).toFixed(1)+'K' : s+'$'+a.toFixed(0); }};

function initFilters() {{
  const fill = (id, arr) => {{
    const el = document.getElementById(id);
    arr.forEach((v, i) => {{ const o=document.createElement('option'); o.value=i; o.textContent=v; el.appendChild(o); }});
    el.addEventListener('change', renderAll);
  }};
  fill('fContract', RAW.contracts);
  fill('fCohort', RAW.cohorts);
  fill('fInternet', RAW.internets);
  fill('fPayment', RAW.payments);
  document.getElementById('btnReset').addEventListener('click', () => {{
    ['fContract','fCohort','fInternet','fPayment'].forEach(id => document.getElementById(id).value='ALL');
    renderAll();
  }});
}}

document.querySelectorAll('.tab-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
    Object.values(charts).forEach(ch => ch && ch.resize());
  }});
}});

function makeOrUpdate(k, id, cfg) {{
  if (charts[k]) charts[k].destroy();
  charts[k] = new Chart(document.getElementById(id).getContext('2d'), cfg);
}}

Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.color = '#64748B';
let currentRows = [];

function getFiltered() {{
  const fc = document.getElementById('fContract').value;
  const fco = document.getElementById('fCohort').value;
  const fi = document.getElementById('fInternet').value;
  const fp = document.getElementById('fPayment').value;
  return RAW.rows.filter(r =>
    (fc==='ALL' || r[0]==fc) && (fco==='ALL' || r[1]==fco) && (fi==='ALL' || r[2]==fi) && (fp==='ALL' || r[3]==fp)
  );
}}

function renderAll() {{
  const rows = getFiltered();
  currentRows = rows;
  document.getElementById('sliceSummary').innerHTML = `Showing <strong>${{rows.length.toLocaleString()}}</strong> of 7,043 customers.`;

  let ch=0, mrr=0, chMrr=0, tenAll=0, tenCh=0, tenRet=0, mcCh=0, mcRet=0, clvAll=0, clvCh=0, clvRet=0;
  for (const r of rows) {{
    mrr += r[6]; tenAll += r[5]; clvAll += r[7];
    if (r[9]===1) {{ ch++; chMrr += r[6]; tenCh += r[5]; mcCh += r[6]; clvCh += r[7]; }}
    else {{ tenRet += r[5]; mcRet += r[6]; clvRet += r[7]; }}
  }}
  const n = rows.length, ret = n - ch;
  document.getElementById('kCust').textContent = n.toLocaleString();
  document.getElementById('kCustSub').textContent = `Retained: ${{n?(ret/n*100).toFixed(1):0}}% (${{ret.toLocaleString()}})`;
  document.getElementById('kChurn').textContent = (n?(ch/n*100):0).toFixed(1) + '%';
  document.getElementById('kChurnSub').textContent = `${{ch.toLocaleString()}} churned customers`;
  document.getElementById('kMrrLost').textContent = fmtK(chMrr);
  document.getElementById('kMrrSub').textContent = `${{mrr?(chMrr/mrr*100).toFixed(1):0}}% of ${{fmtK(mrr)}} MRR`;
  document.getElementById('kTenure').textContent = (n?(tenAll/n):0).toFixed(1) + 'm';
  document.getElementById('kTenSub').textContent = `Churned: ${{ch?(tenCh/ch).toFixed(1):0}}m · Ret: ${{ret?(tenRet/ret).toFixed(1):0}}m`;
  document.getElementById('kArpu').textContent = fmtUsd(n?mrr/n:0, 2);
  document.getElementById('kArpuSub').textContent = `Churned: $${{ch?(mcCh/ch).toFixed(0):0}} · Ret: $${{ret?(mcRet/ret).toFixed(0):0}}`;
  document.getElementById('kClv').textContent = fmtUsd(n?clvAll/n:0);
  document.getElementById('kClvSub').textContent = `Churned: ${{fmtK(ch?clvCh/ch:0)}} · Ret: ${{fmtK(ret?clvRet/ret:0)}}`;

  renderOverview(rows);
  renderCohorts(rows);
  renderDrivers(rows);
  renderSim(rows);
}}

function aggBy(rows, idx, names) {{
  const res = names.map(name => ({{ name, n:0, ch:0, mrr:0, chMrr:0, clv:0 }}));
  rows.forEach(r => {{
    const x = res[r[idx]];
    x.n++; x.mrr += r[6]; x.clv += r[7];
    if (r[9]===1) {{ x.ch++; x.chMrr += r[6]; }}
  }});
  return res.map(x => ({{ ...x, rate: x.n ? +(x.ch/x.n*100).toFixed(1) : 0 }}));
}}

function renderOverview(rows) {{
  const cData = aggBy(rows, 0, RAW.contracts);
  makeOrUpdate('contract', 'cContract', {{
    type: 'bar',
    data: {{ labels: cData.map(x=>x.name), datasets: [{{ label:'Churn Rate %', data: cData.map(x=>x.rate), backgroundColor:['#DC2626','#2563EB','#0D9488'], borderRadius:5 }}] }},
    options: {{ responsive:true, maintainAspectRatio:false, plugins:{{ legend:{{display:false}} }}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  const coData = aggBy(rows, 1, RAW.cohorts);
  makeOrUpdate('cohort', 'cCohort', {{
    type: 'bar',
    data: {{ labels: coData.map(x=>x.name), datasets: [{{ label:'Churn Rate %', data: coData.map(x=>x.rate), backgroundColor: coData.map(x=>x.rate>=40?'#DC2626':x.rate>=25?'#D97706':x.rate>=15?'#2563EB':'#0D9488'), borderRadius:5 }}] }},
    options: {{ responsive:true, maintainAspectRatio:false, plugins:{{ legend:{{display:false}} }}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  const iData = aggBy(rows, 2, RAW.internets);
  makeOrUpdate('internet', 'cInternet', {{
    type: 'bar',
    data: {{ labels: iData.map(x=>x.name), datasets: [{{ label:'Churn Rate %', data: iData.map(x=>x.rate), backgroundColor: iData.map(x=>x.rate>30?'#DC2626':x.rate>15?'#2563EB':'#0D9488'), borderRadius:5 }}] }},
    options: {{ responsive:true, maintainAspectRatio:false, plugins:{{ legend:{{display:false}} }}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  const pData = aggBy(rows, 3, RAW.payments).sort((a,b)=>b.rate-a.rate);
  makeOrUpdate('payment', 'cPayment', {{
    type: 'bar',
    data: {{ labels: pData.map(x=>x.name), datasets: [{{ label:'Churn Rate %', data: pData.map(x=>x.rate), backgroundColor: pData.map(x=>x.rate>30?'#DC2626':x.rate>18?'#D97706':'#0D9488'), borderRadius:5 }}] }},
    options: {{ indexAxis:'y', responsive:true, maintainAspectRatio:false, plugins:{{ legend:{{display:false}} }}, scales:{{ x:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}}, y:{{grid:{{display:false}}}} }} }}
  }});
}}

function renderCohorts(rows) {{
  const ms = Array.from({{length:72}}, (_,i)=>i+1);
  const surv = ms.map(m => {{
    if (!rows.length) return 0;
    let alive = 0;
    for (const r of rows) if (r[5] > m || (r[5] === m && r[9] === 0)) alive++;
    return +(alive / rows.length * 100).toFixed(1);
  }});
  makeOrUpdate('survival', 'cSurvival', {{
    type: 'line',
    data: {{ labels: ms, datasets: [{{ label:'Active Retention %', data: surv, borderColor:'#1E3A5F', backgroundColor:'rgba(30,58,95,0.08)', fill:true, borderWidth:2.4, pointRadius:0 }}] }},
    options: {{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{title:{{display:true,text:'Tenure (Months)'}}, grid:{{display:false}}, ticks:{{maxTicksLimit:12}}}}, y:{{min:0,max:100,ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  const ad = [0,1,2,3,4].map(a => {{
    const sub = rows.filter(r=>r[8]===a);
    const ch = sub.filter(r=>r[9]===1).length;
    return sub.length ? +(ch/sub.length*100).toFixed(1) : 0;
  }});
  makeOrUpdate('addons', 'cAddons', {{
    type: 'bar',
    data: {{ labels: ['0 Add-ons','1 Add-on','2 Add-ons','3 Add-ons','4 Add-ons'], datasets: [{{ label:'Churn Rate %', data: ad, backgroundColor:['#D97706','#DC2626','#2563EB','#0D9488','#059669'], borderRadius:5 }}] }},
    options: {{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  const co = aggBy(rows, 1, RAW.cohorts);
  document.querySelector('#tCohorts tbody').innerHTML = co.map(x => `
    <tr>
      <td><strong>${{x.name}}</strong></td>
      <td class="num">${{x.n.toLocaleString()}}</td>
      <td class="num">${{x.ch.toLocaleString()}}</td>
      <td class="num ${{x.rate>=40?'neg':x.rate>=20?'warn':'pos'}}">${{x.rate.toFixed(1)}}%</td>
      <td class="num">${{fmtUsd(x.chMrr)}}</td>
      <td class="num">${{fmtUsd(x.n?x.mrr/x.n:0, 2)}}</td>
      <td class="num">${{fmtUsd(x.n?x.clv/x.n:0)}}</td>
    </tr>`).join('');
}}

function renderDrivers(rows) {{
  const drv = [...RAW.drivers].sort((a,b)=>b.coef-a.coef);
  makeOrUpdate('drivers', 'cDrivers', {{
    type: 'bar',
    data: {{
      labels: drv.map(d=>d.feature),
      datasets: [{{ label:'Log-Odds Coef', data: drv.map(d=>d.coef), backgroundColor: drv.map(d=>d.coef>0?'#DC2626':'#0D9488'), borderRadius:4 }}]
    }},
    options: {{ indexAxis:'y', responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{color:'#F1F5F9'}}}}, y:{{grid:{{display:false}}, ticks:{{font:{{size:11}}}}}} }} }}
  }});

  const rk = aggBy(rows, 4, RAW.risks);
  makeOrUpdate('risk', 'cRisk', {{
    type: 'bar',
    data: {{ labels: rk.map(x=>x.name), datasets: [{{ label:'Churn Rate %', data: rk.map(x=>x.rate), backgroundColor:['#DC2626','#D97706','#0D9488'], borderRadius:5 }}] }},
    options: {{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});
}}

function renderSim(rows) {{
  const conv = +document.getElementById('simConv').value / 100.0;
  const payConv = +document.getElementById('simPay').value / 100.0;
  document.getElementById('simConvVal').textContent = Math.round(conv*100) + '%';
  document.getElementById('simPayVal').textContent = Math.round(payConv*100) + '%';

  let baseCh=0, baseChMrr=0, m2mChMrr=0, m2mN=0, m2mCh=0, ecChMrr=0, ecN=0, ecCh=0;
  const ecIdx = RAW.payments.indexOf('Electronic check');
  for (const r of rows) {{
    if (r[9]===1) {{ baseCh++; baseChMrr += r[6]; }}
    if (r[0]===0) {{ m2mN++; if (r[9]===1) {{ m2mCh++; m2mChMrr += r[6]; }} }}
    if (r[3]===ecIdx && r[0]!==0) {{ ecN++; if (r[9]===1) {{ ecCh++; ecChMrr += r[6]; }} }}
  }}
  const m2mRate = m2mN ? m2mCh/m2mN : 0;
  const oneYrRate = 0.1127;
  const savedFromContractCust = Math.max(0, Math.round(m2mN * conv * Math.max(0, m2mRate - oneYrRate)));
  const avgM2mMrr = m2mCh ? m2mChMrr/m2mCh : 0;
  const savedFromContractMrr = savedFromContractCust * avgM2mMrr;

  const ecRate = ecN ? ecCh/ecN : 0;
  const autoPayRate = 0.16;
  const savedFromPayCust = Math.max(0, Math.round(ecN * payConv * Math.max(0, ecRate - autoPayRate)));
  const avgEcMrr = ecCh ? ecChMrr/ecCh : 0;
  const savedFromPayMrr = savedFromPayCust * avgEcMrr;

  const totalSavedCust = Math.min(baseCh, savedFromContractCust + savedFromPayCust);
  const totalSavedMrr = Math.min(baseChMrr, savedFromContractMrr + savedFromPayMrr);
  const baseArr = baseChMrr * 12, savedArr = totalSavedMrr * 12, newArr = Math.max(0, baseArr - savedArr);
  const newChurnRate = rows.length ? ((baseCh - totalSavedCust)/rows.length*100) : 0;

  document.getElementById('sBaseArr').textContent = fmtK(baseArr);
  document.getElementById('sBaseCust').textContent = `${{baseCh.toLocaleString()}} churned customers`;
  document.getElementById('sSavedCust').textContent = totalSavedCust.toLocaleString();
  document.getElementById('sNewChurn').textContent = `New churn rate: ${{newChurnRate.toFixed(1)}}%`;
  document.getElementById('sSavedMrr').textContent = fmtK(totalSavedMrr);
  document.getElementById('sSavedArr').textContent = fmtK(savedArr);
  document.getElementById('sArrPct').textContent = `${{baseArr?(savedArr/baseArr*100).toFixed(1):0}}% of churned ARR recovered`;

  makeOrUpdate('simArr', 'cSimArr', {{
    type: 'bar',
    data: {{
      labels: ['Baseline Churned ARR', 'Post-Intervention Churned ARR', 'Annual ARR Recovered'],
      datasets: [{{ label:'ARR ($)', data:[+baseArr.toFixed(0), +newArr.toFixed(0), +savedArr.toFixed(0)], backgroundColor:['#DC2626','#1E3A5F','#0D9488'], borderRadius:6 }}]
    }},
    options: {{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>fmtK(v)}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});
}}

document.getElementById('simConv').addEventListener('input', () => renderSim(currentRows));
document.getElementById('simPay').addEventListener('input', () => renderSim(currentRows));
initFilters();
renderAll();
</script>
</body>
</html>
"""

    out = DASH_DIR / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Dashboard generated: {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
