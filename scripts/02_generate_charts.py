"""
Generate 6 publication-grade 260 DPI executive charts for FUTURE_DS_02
(Customer Retention & Churn Analysis).
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"
CHART_DIR.mkdir(exist_ok=True)

NAVY = "#1E3A5F"
BLUE = "#2563EB"
TEAL = "#0D9488"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE = "#64748B"
DARK = "#0F172A"
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.9,
    "axes.facecolor": "#FFFFFF",
    "figure.facecolor": LIGHT_BG,
    "grid.color": GRID,
    "grid.linestyle": "-",
    "grid.linewidth": 0.7,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "text.color": DARK,
    "axes.titleweight": "bold",
    "axes.titlesize": 12.5,
    "axes.labelsize": 10,
    "text.parse_math": False,
    "legend.frameon": True,
    "legend.facecolor": "#FFFFFF",
    "legend.edgecolor": GRID,
})


def add_footer(fig, text="Source: Telco Customer Churn Dataset (n = 7,043 customers, $456.1K MRR)  |  Future Interns — FUTURE_DS_02"):
    fig.text(0.02, 0.012, text, fontsize=8, color=SLATE, style="italic")


def style_axes(ax, axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=axis, alpha=0.85, zorder=0)
    ax.set_axisbelow(True)


def main() -> None:
    df = pd.read_csv(DATA_DIR / "telco_churn_cleaned.csv")
    with open(DATA_DIR / "analysis_summary.json", "r", encoding="utf-8") as f:
        s = json.load(f)
    k = s["kpis"]

    # ==================================================================
    # CHART 1: Customer Churn vs. MRR Churn + ARPU & CLV Comparison
    # ==================================================================
    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.8), gridspec_kw={"width_ratios": [1.05, 1.0, 1.1]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.05, right=0.97, wspace=0.30)

    # Panel 1: Customer vs MRR Churn Rate
    cats1 = ["Customer\nChurn Rate", "Monthly Rev (MRR)\nChurn Rate"]
    vals1 = [k["churn_rate_pct"], k["mrr_churn_rate_pct"]]
    b = axes[0].bar(cats1, vals1, color=[NAVY, CORAL], width=0.52, zorder=3)
    for bar, v, sub in zip(b, vals1, [f"{k['churned_customers']:,} / {k['total_customers']:,}", f"${k['churned_mrr']/1e3:.1f}K / ${k['total_mrr']/1e3:.1f}K"]):
        axes[0].text(bar.get_x() + bar.get_width()/2, v + 0.8, f"{v:.1f}%\n({sub})", ha="center", va="bottom", fontsize=8.6, fontweight="bold", color=DARK)
    axes[0].set_ylim(0, 39)
    axes[0].yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    axes[0].set_title("Logo Churn vs. Revenue (MRR) Churn", loc="left", pad=10)
    style_axes(axes[0], "y")

    # Panel 2: ARPU (Monthly Charges) Churned vs Retained
    grp = ["Retained\n(n = 5,174)", "Churned\n(n = 1,869)"]
    arpus = [k["arpu_retained"], k["arpu_churned"]]
    b2 = axes[1].bar(grp, arpus, color=[TEAL, CORAL], width=0.52, zorder=3)
    for bar, v in zip(b2, arpus):
        axes[1].text(bar.get_x() + bar.get_width()/2, v + 1.8, f"${v:.2f}/mo", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=DARK)
    axes[1].set_ylim(0, 92)
    axes[1].yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.0f"))
    axes[1].set_title("Avg Monthly Charge (ARPU)", loc="left", pad=10)
    style_axes(axes[1], "y")

    # Panel 3: Avg Tenure & Avg Lifetime Value (CLV)
    clvs = [k["avg_clv_retained"], k["avg_clv_churned"]]
    tens = [k["avg_tenure_retained"], k["avg_tenure_churned"]]
    b3 = axes[2].bar(grp, clvs, color=[TEAL, CORAL], width=0.52, zorder=3)
    for bar, v, t in zip(b3, clvs, tens):
        axes[2].text(bar.get_x() + bar.get_width()/2, v + 70, f"${v:,.0f} CLV\n({t:.1f} mo avg tenure)", ha="center", va="bottom", fontsize=8.6, fontweight="bold", color=DARK)
    axes[2].set_ylim(0, 3200)
    axes[2].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    axes[2].set_title("Avg Customer Lifetime Value (CLV)", loc="left", pad=10)
    style_axes(axes[2], "y")

    fig.suptitle(
        "Higher-Paying Customers Leave Faster: 26.5% Logo Churn Costs 30.5% of MRR ($1.67M ARR)",
        fontsize=15.0, fontweight="bold", x=0.05, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.05, 0.900,
        f"Churned users pay +${k['arpu_churned']-k['arpu_retained']:.2f}/mo more than retained users (${k['arpu_churned']:.2f} vs ${k['arpu_retained']:.2f}), but leave at 18.0 mo vs 37.6 mo.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "01_churn_overview_and_mrr.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 2: Tenure Cohort Churn & 72-Month Retention Curve
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.0), gridspec_kw={"width_ratios": [1.1, 1.2]})
    fig.subplots_adjust(top=0.80, bottom=0.14, left=0.06, right=0.96, wspace=0.25)

    tc = pd.DataFrame(s["tenure_cohorts"])
    cols2 = [CORAL if r >= 45 else (AMBER if r >= 25 else (BLUE if r >= 15 else TEAL)) for r in tc["churn_rate_pct"]]
    bars = ax1.bar(tc["Tenure Cohort"], tc["churn_rate_pct"], color=cols2, width=0.58, zorder=3)
    for bar, (_, row) in zip(bars, tc.iterrows()):
        ax1.text(bar.get_x() + bar.get_width()/2, row["churn_rate_pct"] + 1.2,
                 f"{row['churn_rate_pct']:.1f}%\n({int(row['churned'])} lost)", ha="center", va="bottom",
                 fontsize=8.3, fontweight="bold", color=DARK)
    ax1.set_ylim(0, 64)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.set_xlabel("Customer Tenure Cohort")
    ax1.set_title("Churn Rate by Tenure Cohort", loc="left", pad=10)
    style_axes(ax1, "y")

    # Right: Retention curve by Contract Type across tenure
    for c_name, col, lw in [("Two year", TEAL, 2.5), ("One year", BLUE, 2.3), ("Month-to-month", CORAL, 2.6)]:
        sub_c = df[df["Contract"] == c_name]
        ms = range(1, 73)
        surv = [((sub_c["tenure"] > m) | ((sub_c["tenure"] == m) & (sub_c["Churn_Flag"] == 0))).mean() * 100.0 for m in ms]
        ax2.plot(list(ms), surv, color=col, lw=lw, label=c_name, zorder=3)

    ax2.axvline(6, color=AMBER, lw=1.4, linestyle=":", zorder=2)
    ax2.text(8.5, 58, "First 6 Months:\n42.0% of all churn\noccurs here", fontsize=8.4, fontweight="bold", color=AMBER, va="top",
             bbox=dict(boxstyle="round,pad=0.25", fc="#FFFBEB", ec=AMBER, lw=0.7))
    ax2.set_xlim(1, 72)
    ax2.set_ylim(0, 104)
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_xlabel("Tenure (Months)")
    ax2.set_ylabel("Active Retention Share (%)")
    ax2.set_title("Customer Retention Curve by Contract Type", loc="left", pad=10)
    ax2.legend(loc="lower left", fontsize=9)
    style_axes(ax2, "both")

    fig.suptitle(
        "The First-6-Months Cliff: 52.9% of New Customers Churn Within 6 Months",
        fontsize=15.0, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "Churn drops 5.6× from 52.9% (0–6m) to 9.5% (49–72m); median tenure of churned users is just 10 months vs 38 months for retained.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "02_tenure_cohort_and_survival.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 3: Contract Type Impact & Contract × Tenure Heatmap
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.0), gridspec_kw={"width_ratios": [1.0, 1.35]})
    fig.subplots_adjust(top=0.80, bottom=0.14, left=0.06, right=0.96, wspace=0.28)

    ct = pd.DataFrame(s["contracts"])
    b1 = ax1.bar(ct["Contract"], ct["churn_rate_pct"], color=[CORAL, BLUE, TEAL], width=0.52, zorder=3)
    for bar, (_, row) in zip(b1, ct.iterrows()):
        ax1.text(bar.get_x() + bar.get_width()/2, row["churn_rate_pct"] + 1.1,
                 f"{row['churn_rate_pct']:.1f}%\n(${row['churned_mrr']/1e3:.1f}K/mo lost)",
                 ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=DARK)
    ax1.set_ylim(0, 52)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.set_title("Churn Rate & Lost MRR by Contract", loc="left", pad=10)
    style_axes(ax1, "y")

    # Heatmap: Contract x Tenure Cohort
    mat = pd.DataFrame(s["contract_tenure_matrix"])
    cohort_order = ["0–6m", "7–12m", "13–24m", "25–48m", "49–72m"]
    contract_order = ["Month-to-month", "One year", "Two year"]
    piv = mat.pivot(index="Contract", columns="Tenure Cohort", values="churn_rate_pct").reindex(index=contract_order, columns=cohort_order)
    cnt = mat.pivot(index="Contract", columns="Tenure Cohort", values="customers").reindex(index=contract_order, columns=cohort_order)

    im = ax2.imshow(piv.values, cmap="RdYlGn_r", vmin=0, vmax=60, aspect="auto")
    ax2.set_xticks(np.arange(len(cohort_order)))
    ax2.set_xticklabels(cohort_order, fontsize=9.5, fontweight="bold")
    ax2.set_yticks(np.arange(len(contract_order)))
    ax2.set_yticklabels(contract_order, fontsize=9.5, fontweight="bold")
    for i in range(len(contract_order)):
        for j in range(len(cohort_order)):
            val = piv.values[i, j]
            n_val = int(cnt.values[i, j])
            txt_col = "#FFFFFF" if (val > 42 or val < 6) else DARK
            ax2.text(j, i, f"{val:.1f}%\n(n={n_val})", ha="center", va="center", fontsize=8.8, fontweight="bold", color=txt_col)
    cbar = fig.colorbar(im, ax=ax2, fraction=0.04, pad=0.03)
    cbar.set_label("Churn Rate (%)", fontsize=9)
    ax2.set_title("Cohort Heatmap: Contract × Tenure Churn Rate", loc="left", pad=10)

    fig.suptitle(
        "88.6% of All Churn Is on Month-to-Month Contracts (15× Higher Than Two-Year)",
        fontsize=15.0, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "Month-to-month accounts for 1,655 of 1,869 churned customers ($120.8K/mo lost MRR); Two-year contracts churn at just 2.8%.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "03_contract_and_cohort_heatmap.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 4: Internet Service & Payment Method Drivers
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.8), gridspec_kw={"width_ratios": [1.0, 1.2]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.06, right=0.96, wspace=0.32)

    inet = pd.DataFrame(s["internet"])
    b_in = ax1.bar(inet["InternetService"], inet["churn_rate_pct"], color=[CORAL, BLUE, TEAL], width=0.52, zorder=3)
    for bar, (_, row) in zip(b_in, inet.iterrows()):
        ax1.text(bar.get_x() + bar.get_width()/2, row["churn_rate_pct"] + 1.0,
                 f"{row['churn_rate_pct']:.1f}%\n(${row['churned_mrr']/1e3:.1f}K/mo lost)",
                 ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=DARK)
    ax1.set_ylim(0, 52)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.set_title("Churn Rate by Internet Service", loc="left", pad=10)
    style_axes(ax1, "y")

    pm = pd.DataFrame(s["payment"]).sort_values("churn_rate_pct", ascending=True)
    pcols = [CORAL if r > 35 else (AMBER if r > 18 else TEAL) for r in pm["churn_rate_pct"]]
    b_pm = ax2.barh(pm["PaymentMethod"], pm["churn_rate_pct"], color=pcols, height=0.58, zorder=3)
    for bar, (_, row) in zip(b_pm, pm.iterrows()):
        ax2.text(row["churn_rate_pct"] + 0.9, bar.get_y() + bar.get_height()/2,
                 f"{row['churn_rate_pct']:.1f}%  ({int(row['churned']):,} lost)",
                 va="center", ha="left", fontsize=8.6, fontweight="bold", color=DARK)
    ax2.set_xlim(0, 62)
    ax2.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Churn Rate by Payment Method", loc="left", pad=10)
    style_axes(ax2, "x")

    fig.suptitle(
        "Fiber Optic (41.9%) & Electronic Check (45.3%) Are the Top Operational Churn Leaks",
        fontsize=15.0, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "Fiber Optic generates 82.2% of lost MRR ($114.3K/mo), while Electronic Check users churn ~3× more often than AutoPay users (15–17%).",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "04_service_and_payment_drivers.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 5: Protection Add-On Stickiness & Monthly Charge Tiers
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.9), gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.06, right=0.95, wspace=0.28)

    pa = pd.DataFrame(s["protection_addons"])
    x_pa = np.arange(len(pa))
    b_pa = ax1.bar(x_pa, pa["churn_rate_pct"], color=[AMBER, CORAL, BLUE, TEAL, "#059669"], width=0.56, zorder=3)
    for i, row in pa.iterrows():
        ax1.text(i, row["churn_rate_pct"] + 1.0, f"{row['churn_rate_pct']:.1f}%", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=DARK)

    ax1_t = ax1.twinx()
    ax1_t.plot(x_pa, pa["avg_clv"], color=NAVY, marker="o", lw=2.3, markersize=7, label="Avg CLV ($)", zorder=5)
    for i, v in enumerate(pa["avg_clv"]):
        offset, va = (-320, "top") if i == 2 else (240, "bottom")
        ax1_t.text(i, v + offset, f"${v:,.0f}", ha="center", va=va, fontsize=8.0, fontweight="bold", color=NAVY,
                   bbox=dict(boxstyle="round,pad=0.16", fc="#FFFFFF", ec=NAVY, lw=0.6))
    ax1_t.set_ylim(0, 6800)
    ax1_t.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1e3:.0f}K"))
    ax1_t.spines["top"].set_visible(False)
    ax1_t.spines["left"].set_visible(False)
    ax1_t.tick_params(axis="y", colors=NAVY)

    ax1.set_xticks(x_pa)
    ax1.set_xticklabels([f"{int(n)} Add-ons" for n in pa["Protection_Addons"]], fontsize=9.2, fontweight="bold")
    ax1.set_ylim(0, 48)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.set_ylabel("Churn Rate (%)")
    ax1.set_title("Protection Add-Ons vs. Churn & CLV", loc="left", pad=10)
    style_axes(ax1, "y")

    # Right: Monthly Charge Tiers
    ctier = pd.DataFrame(s["charge_tiers"])
    b_ct = ax2.bar(ctier["Monthly Charge Tier"], ctier["churn_rate_pct"], color=[TEAL, AMBER, CORAL, CORAL], width=0.56, zorder=3)
    for bar, (_, row) in zip(b_ct, ctier.iterrows()):
        ax2.text(bar.get_x() + bar.get_width()/2, row["churn_rate_pct"] + 0.9,
                 f"{row['churn_rate_pct']:.1f}%\n(n={int(row['customers']):,})", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=DARK)
    ax2.set_ylim(0, 45)
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Churn Rate by Monthly Price Tier", loc="left", pad=10)
    style_axes(ax2, "y")

    fig.suptitle(
        "Value Stickiness: Bundling 3–4 Protection Add-Ons Cuts Churn to 5–12% & Triples CLV",
        fontsize=15.0, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "Customers with 4 protection services (Security, Backup, Device Protection, Tech Support) average 61.5 months tenure and $5,666 CLV.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "05_protection_addons_stickiness.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 6: Logistic Regression Churn Drivers & ARR Recovery Simulation
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.2), gridspec_kw={"width_ratios": [1.3, 1.0]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.18, right=0.96, wspace=0.25)

    drv = pd.DataFrame(s["drivers"]).sort_values("coef", ascending=True)
    dcols = [CORAL if c > 0 else TEAL for c in drv["coef"]]
    bars = ax1.barh(drv["feature"], drv["coef"], color=dcols, height=0.68, zorder=3)
    ax1.axvline(0, color=DARK, lw=1.0, zorder=4)
    for bar, (_, row) in zip(bars, drv.iterrows()):
        v = row["coef"]
        if v >= 0:
            ax1.text(v + 0.02, bar.get_y() + bar.get_height()/2, f"+{v:.2f} (OR {row['odds_ratio']:.2f}×)", va="center", ha="left", fontsize=8.0, fontweight="bold", color=CORAL)
        else:
            ax1.text(v - 0.02, bar.get_y() + bar.get_height()/2, f"{v:.2f} (OR {row['odds_ratio']:.2f}×)", va="center", ha="right", fontsize=8.0, fontweight="bold", color=TEAL)
    ax1.set_xlim(-1.12, 1.15)
    ax1.set_xlabel("Log-Odds Coefficient (Logistic Regression)")
    ax1.set_title(f"Churn Drivers (ROC-AUC = {k['model_auc']}, Acc = {k['model_accuracy_pct']}%)", loc="left", pad=10)
    ax1.legend(handles=[
        Patch(facecolor=CORAL, label="Increases Churn Risk"),
        Patch(facecolor=TEAL, label="Improves Retention"),
    ], loc="lower right", fontsize=8.2)
    style_axes(ax1, "x")

    # Right: ARR Saved Simulation
    sim = pd.DataFrame(s["simulation_scenarios"])
    b_sim = ax2.bar([f"{int(p)}%\nConverted" for p in sim["conversion_pct"]], sim["annual_arr_saved"]/1e3, color=NAVY, width=0.55, zorder=3)
    for bar, (_, row) in zip(b_sim, sim.iterrows()):
        ax2.text(bar.get_x() + bar.get_width()/2, row["annual_arr_saved"]/1e3 + 8,
                 f"+${row['annual_arr_saved']/1e3:.0f}K/yr\n({int(row['customers_saved'])} saved)",
                 ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=TEAL)
    ax2.set_ylim(0, 465)
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.0fK"))
    ax2.set_title("Modeled ARR Saved: Annual Plan Migration", loc="left", pad=10)
    style_axes(ax2, "y")

    fig.suptitle(
        "Actionable Retention Levers: Converting 20–30% of Month-to-Month Saves $194K–$291K ARR",
        fontsize=15.0, fontweight="bold", x=0.05, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.05, 0.900,
        "Month-to-Month (OR 2.08×) & Electronic Check (OR 1.53×) drive churn; Two-Year Contract (OR 0.49×) & Online Security (OR 0.65×) anchor retention.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "06_logistic_drivers_and_sim.png", dpi=260)
    plt.close(fig)

    print("Generated all 6 retention charts in:", CHART_DIR)
    for p in sorted(CHART_DIR.glob("*.png")):
        print(f"  - {p.name} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
