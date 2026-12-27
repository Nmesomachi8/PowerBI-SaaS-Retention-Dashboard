"""
Build the 4 dashboard page previews + model diagram from data/model/*.csv.
These are the target design for the Power BI report pages (same numbers,
same layout); recreate them in Power BI Desktop per powerbi/build-guide.md.
Run from repo root:  python scripts/build_dashboard_previews.py
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
M, IMG = ROOT / "data" / "model", ROOT / "images"
IMG.mkdir(exist_ok=True)
NAVY, PURPLE, VIOLET, LILAC, TEAL, AMBER, GREY, BG = (
    "#1B1035", "#6D28B8", "#9D4EDD", "#E4D5F5", "#0E9594", "#E8A13A", "#6B7280", "#F7F5FB")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#D9D3E8",
                     "axes.labelcolor": NAVY, "text.color": NAVY,
                     "xtick.color": GREY, "ytick.color": GREY, "axes.titlesize": 13,
                     "axes.titleweight": "bold", "figure.facecolor": BG, "axes.facecolor": "white"})
kpi = json.loads((ROOT / "validation" / "kpi-summary.json").read_text())
fact = pd.read_csv(M / "fact_mrr_snapshot.csv", parse_dates=["month_date"])
cust = pd.read_csv(M / "dim_customer.csv"); plan = pd.read_csv(M / "dim_plan.csv")
chan = pd.read_csv(M / "dim_channel.csv"); churn = pd.read_csv(M / "fact_churn_events.csv")
fact["ym"] = fact.month_date.dt.strftime("%Y-%m")
active = fact[fact.is_active == 1]
monthly_mrr = active.groupby("month_date").mrr_usd.sum()
monthly_cust = active.groupby("month_date").customer_key.nunique()

def page(title, subtitle):
    fig = plt.figure(figsize=(16, 9), dpi=100)
    fig.patches.append(plt.Rectangle((0, 0.905), 1, 0.095, transform=fig.transFigure,
                                     facecolor=NAVY, zorder=0))
    fig.text(0.025, 0.945, title, color="white", fontsize=21, weight="bold", va="center")
    fig.text(0.975, 0.945, subtitle, color=LILAC, fontsize=11, va="center", ha="right")
    fig.text(0.025, 0.018, "SaaS Revenue & Customer Retention  •  Synthetic portfolio data  •  Jan 2025 – Dec 2026",
             fontsize=9, color=GREY)
    return fig

def cards(fig, items, y=0.795):
    n = len(items); w = 0.95 / n
    for i, (label, value, note) in enumerate(items):
        x = 0.025 + i * w
        fig.patches.append(FancyBboxPatch((x, y), w - 0.012, 0.085,
            boxstyle="round,pad=0.004,rounding_size=0.012", transform=fig.transFigure,
            facecolor="white", edgecolor="#D9D3E8"))
        fig.text(x + 0.014, y + 0.062, label.upper(), fontsize=9.5, color=PURPLE, weight="bold")
        fig.text(x + 0.014, y + 0.033, value, fontsize=19, weight="bold", color=NAVY)
        fig.text(x + 0.014, y + 0.011, note, fontsize=9, color=GREY)

def clean(ax, ygrid=True):
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    if ygrid:
        ax.grid(axis="y", color="#EDE9F6"); ax.set_axisbelow(True)
    ax.tick_params(labelsize=9.5)

usd = mticker.FuncFormatter(lambda v, _: f"${v/1000:,.0f}k")

# ---------- 1. Executive Overview ----------
fig = page("Executive Overview", "Dec 2026  •  All plans  •  All channels")
cards(fig, [("MRR", f"${kpi['mrr_latest']:,.0f}", f"+{kpi['mrr_mom_growth_pct']:.1f}% vs Nov 2026"),
            ("ARR", f"${kpi['arr_latest']/1e6:.2f}M", "MRR × 12"),
            ("Active customers", f"{kpi['active_customers_latest']:,}", f"of {kpi['total_customers_ever']} ever acquired"),
            ("Logo churn / mo", f"{kpi['avg_monthly_logo_churn_pct_12m']:.2f}%", "12-month average"),
            ("Net revenue retention", f"{kpi['nrr_pct']:.1f}%", f"GRR {kpi['grr_pct']:.1f}%")])
ax = fig.add_axes([0.045, 0.36, 0.575, 0.38])
ax.plot(monthly_mrr.index, monthly_mrr.values, color=PURPLE, lw=2.6)
ax.fill_between(monthly_mrr.index, monthly_mrr.values, color=VIOLET, alpha=0.18)
ax.yaxis.set_major_formatter(usd); ax.set_title("Monthly recurring revenue (MRR)", loc="left")
ax.annotate(f"${kpi['mrr_latest']:,.0f}", (monthly_mrr.index[-1], monthly_mrr.values[-1]),
            textcoords="offset points", xytext=(-72, 8), fontsize=11, weight="bold", color=PURPLE)
clean(ax)
ax2 = fig.add_axes([0.685, 0.36, 0.29, 0.38])
mv = kpi["ttm_movements_usd"]
labels = ["New", "Expansion", "Contraction", "Churned"]
vals = [mv["new"], mv["expansion"], mv["contraction"], mv["churned"]]
cols = [TEAL, PURPLE, AMBER, "#C0392B"]
ax2.barh(labels[::-1], vals[::-1], color=cols[::-1], height=0.58)
ax2.xaxis.set_major_formatter(usd); ax2.set_title("MRR movements — last 12 months", loc="left")
for i, v in enumerate(vals[::-1]):
    ax2.text(v + (2500 if v >= 0 else -2500), i, f"${v:,.0f}", va="center",
             ha="left" if v >= 0 else "right", fontsize=9.5, weight="bold")
ax2.set_xlim(-72000, 158000); clean(ax2)
ax3 = fig.add_axes([0.045, 0.085, 0.93, 0.19])
ax3.bar(monthly_cust.index, monthly_cust.values, width=24, color=LILAC, edgecolor=PURPLE, lw=0.6)
ax3.plot(monthly_cust.index, monthly_cust.values, color=NAVY, lw=1.6)
ax3.set_title("Active customers by month", loc="left"); clean(ax3)
fig.savefig(IMG / "01-executive-overview.png"); plt.close(fig)

# ---------- 2. Churn Analysis ----------
fig = page("Churn Analysis", "277 churned customers  •  Jan 2025 – Dec 2026")
cards(fig, [("Churned customers", "277", "29.5% of all acquired"),
            ("Median tenure at churn", "3 months", "57.4% churn within 3 months"),
            ("MRR lost to churn", f"${kpi['total_mrr_lost_to_churn_usd']:,.0f}", "cumulative, at churn date"),
            ("Top churn reason", "Low usage", "43.7% of churn events"),
            ("Revenue churn / mo", f"{kpi['avg_monthly_revenue_churn_pct_12m']:.2f}%", "12-month average")])
ax = fig.add_axes([0.045, 0.42, 0.28, 0.32])
p = kpi["churn_by_plan"]; order = ["Starter", "Growth", "Enterprise"]
ax.bar(order, [p[o]["avg_monthly_logo_churn_pct"] for o in order],
       color=["#C0392B", AMBER, TEAL], width=0.58)
ax.set_title("Avg monthly logo churn by plan (%)", loc="left"); ax.set_ylabel("% / month")
for i, o in enumerate(order):
    ax.text(i, p[o]["avg_monthly_logo_churn_pct"] + 0.15, f"{p[o]['avg_monthly_logo_churn_pct']:.2f}%",
            ha="center", weight="bold", fontsize=10.5)
clean(ax)
ax = fig.add_axes([0.385, 0.42, 0.265, 0.32])
c = kpi["churn_by_channel"]
items = sorted(c.items(), key=lambda kv: kv[1]["avg_monthly_logo_churn_pct"])
ax.barh([k for k, _ in items], [v["avg_monthly_logo_churn_pct"] for _, v in items],
        color=[("#C0392B" if v["avg_monthly_logo_churn_pct"] > 4 else PURPLE) for _, v in items], height=0.58)
ax.set_title("Avg monthly logo churn by acquisition channel (%)", loc="left")
for i, (_, v) in enumerate(items):
    ax.text(v["avg_monthly_logo_churn_pct"] + 0.12, i, f"{v['avg_monthly_logo_churn_pct']:.2f}%",
            va="center", weight="bold", fontsize=10)
ax.set_xlim(0, 10.4); clean(ax)
ax = fig.add_axes([0.735, 0.42, 0.24, 0.32])
r = kpi["churn_reason_share_pct"]
short = {"Low usage / did not see value":"Low usage / no value","Too expensive":"Too expensive",
"Missing features":"Missing features","Switched to competitor":"Switched competitor",
"Business closed / budget cut":"Business closed","Poor support experience":"Poor support"}
ax.barh([short[k] for k in r][::-1], list(r.values())[::-1], color=VIOLET, height=0.58)
ax.set_title("Churn reasons (% of churned)", loc="left"); ax.tick_params(labelsize=8.5)
for i, v in enumerate(list(r.values())[::-1]):
    ax.text(v + 0.6, i, f"{v:.1f}%", va="center", weight="bold", fontsize=9.5)
ax.set_xlim(0, 52); clean(ax)
ax = fig.add_axes([0.045, 0.09, 0.45, 0.24])
t = kpi["churn_tenure_share_pct"]
ax.bar(list(t.keys()), list(t.values()), color=[ "#C0392B", AMBER, VIOLET, TEAL], width=0.58)
ax.set_title("Share of churn by tenure band (%) — early churn dominates", loc="left")
for i, v in enumerate(t.values()):
    ax.text(i, v + 1, f"{v:.1f}%", ha="center", weight="bold")
clean(ax)
ax = fig.add_axes([0.56, 0.09, 0.415, 0.24])
merged = churn.merge(cust[["customer_key", "billing_cycle"]], on="customer_key")
ever = cust.billing_cycle.value_counts(); ch_n = merged.billing_cycle.value_counts()
rate = (ch_n / ever * 100).reindex(["Monthly", "Annual"])
ax.bar(rate.index, rate.values, color=[AMBER, TEAL], width=0.45)
ax.set_title("Cumulative churn by billing cycle (%)", loc="left")
for i, v in enumerate(rate.values):
    ax.text(i, v + 0.7, f"{v:.1f}%", ha="center", weight="bold")
clean(ax)
fig.savefig(IMG / "02-churn-analysis.png"); plt.close(fig)

# ---------- 3. Cohort & Retention ----------
fig = page("Cohort & Retention", "Signup cohort × months since signup")
cards(fig, [("Monthly retention", f"{kpi['retention_rate_pct_12m']:.2f}%", "1 − logo churn, 12-mo avg"),
            ("NRR (12 months)", f"{kpi['nrr_pct']:.1f}%", "expansion beats churn + contraction"),
            ("GRR (12 months)", f"{kpi['grr_pct']:.1f}%", "before expansion"),
            ("Starter churn", "6.41% / mo", "vs Enterprise 1.13% / mo"),
            ("Best channel", "Partner", "0.45% monthly logo churn")])
# Quarterly cohort heatmap
cust["cohort_q"] = pd.PeriodIndex(cust.signup_month, freq="M").asfreq("Q")
offsets = [0, 3, 6, 9, 12, 15, 18]
rows, labels_q = [], []
for q, g in cust.groupby("cohort_q"):
    row = []
    for k in offsets:
        eligible = set(g[pd.PeriodIndex(g.signup_month, freq="M") + k <= pd.Period("2026-12", "M")].customer_key)
        if eligible:
            alive = active[(active.tenure_months == k) & active.customer_key.isin(eligible)].customer_key.nunique()
            row.append(100 * alive / len(eligible))
        else:
            row.append(np.nan)
    rows.append(row); labels_q.append(f"{q}  (n={len(g)})")
heat = np.array(rows, dtype=float)
ax = fig.add_axes([0.09, 0.14, 0.52, 0.58])
im = ax.imshow(heat, cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
    "purp", ["#C0392B", "#F2C572", "#B388E0", "#3B1470"]), vmin=35, vmax=100, aspect="auto")
ax.set_xticks(range(len(offsets)), [f"+{k} mo" for k in offsets])
ax.set_yticks(range(len(labels_q)), labels_q, fontsize=9.5)
ax.set_title("Cohort retention — % of signup cohort still active", loc="left", pad=12)
for i in range(heat.shape[0]):
    for j in range(heat.shape[1]):
        if not np.isnan(heat[i, j]):
            ax.text(j, i, f"{heat[i, j]:.0f}", ha="center", va="center", fontsize=9,
                    color="white" if heat[i, j] > 78 or heat[i, j] < 48 else NAVY, weight="bold")
fig.colorbar(im, ax=ax, shrink=0.85, label="% retained")
# Retention by initial plan over tenure
ax = fig.add_axes([0.70, 0.42, 0.275, 0.30])
f2 = active.merge(cust[["customer_key", "initial_plan_key", "signup_month"]], on="customer_key")
for pk, name, col in [(1, "Starter", "#C0392B"), (2, "Growth", AMBER), (3, "Enterprise", TEAL)]:
    ids = set(cust[cust.initial_plan_key == pk].customer_key)
    # only cohorts old enough to observe each tenure
    ys = []
    for k in range(0, 19):
        eligible = set(cust[(cust.initial_plan_key == pk) &
                            (pd.PeriodIndex(cust.signup_month, freq="M") + k <= pd.Period("2026-12", "M"))].customer_key)
        alive = f2[(f2.tenure_months == k) & f2.customer_key.isin(eligible)].customer_key.nunique()
        ys.append(100 * alive / len(eligible) if eligible else np.nan)
    ax.plot(range(19), ys, label=name, color=col, lw=2.4)
ax.set_title("Retention by starting plan", loc="left"); ax.set_xlabel("Months since signup")
ax.set_ylabel("% still active"); ax.legend(frameon=False, fontsize=9.5); clean(ax)
ax = fig.add_axes([0.70, 0.14, 0.275, 0.20]); ax.axis("off")
ax.text(0, 1, "Reading the heatmap", fontsize=12.5, weight="bold", color=NAVY, va="top")
ax.text(0, 0.82, "Each row is a signup quarter. The steepest drop is in the\n"
                 "first 3 months — onboarding and time-to-value are the\n"
                 "retention lever, especially for Starter customers\n"
                 "acquired through Social Ads (8.85% monthly churn).",
        fontsize=10.5, color=GREY, va="top", linespacing=1.55)
fig.savefig(IMG / "03-cohort-retention.png"); plt.close(fig)

# ---------- 4. Customer Risk & LTV ----------
fig = page("Customer Risk & LTV", "At-risk = usage < 40, no login 21+ days, or 3+ tickets")
cards(fig, [("At-risk customers", f"{kpi['at_risk_customers']}", "15.7% of active base"),
            ("At-risk MRR", f"${kpi['at_risk_mrr_usd']:,.0f}", f"{kpi['at_risk_mrr_pct']:.1f}% of MRR"),
            ("ARPU", f"${kpi['arpu_usd']:,.0f} / mo", "Dec 2026"),
            ("LTV (margin-adj.)", f"${kpi['ltv_usd']:,.0f}", "80% gross margin"),
            ("LTV : CAC", f"{kpi['ltv_cac_ratio']:.1f} : 1", f"avg CAC ${kpi['avg_cac_usd']:,.0f}")])
latest = active[active.ym == "2026-12"].merge(
    cust[["customer_key", "customer_id", "industry", "country", "cac_usd"]], on="customer_key")
latest = latest.merge(plan[["plan_key", "plan_name"]], on="plan_key")
risk = latest[latest.is_at_risk == 1].sort_values("mrr_usd", ascending=False).head(8)
ax = fig.add_axes([0.025, 0.36, 0.44, 0.38]); ax.axis("off")
ax.set_title("Highest-value at-risk customers (save-play list)", loc="left", pad=10)
table_data = [[r.customer_id, r.plan_name, f"${r.mrr_usd:,.0f}", f"{r.usage_score:.0f}",
               f"{int(r.days_since_last_login)}d", r.industry.replace('Retail & E-commerce','Retail').replace('Professional Services','Prof. Services')] for r in risk.itertuples()]
tbl = ax.table(cellText=table_data,
               colLabels=["Customer", "Plan", "MRR", "Usage", "Last login", "Industry"],
               loc="center", cellLoc="center")
tbl.auto_set_font_size(False); tbl.set_fontsize(9.5); tbl.scale(1, 1.75)
for (r, c), cell in tbl.get_celld().items():
    cell.set_edgecolor("#D9D3E8")
    if r == 0:
        cell.set_facecolor(NAVY); cell.set_text_props(color="white", weight="bold")
    elif r % 2 == 0:
        cell.set_facecolor("#F1EAF9")
# LTV:CAC by channel: channel ARPU / channel revenue churn proxy via logo churn
ax = fig.add_axes([0.565, 0.42, 0.185, 0.32])
ch_stats = latest.merge(chan, on="channel_key").groupby("channel_name").agg(
    arpu=("mrr_usd", "mean"), cac=("cac_usd", "mean"))
churn_ch = pd.Series({k: v["avg_monthly_logo_churn_pct"] / 100 for k, v in kpi["churn_by_channel"].items()})
ltv_cac = (ch_stats.arpu * 0.8 / churn_ch) / ch_stats.cac
ltv_cac = ltv_cac.sort_values()
ax.barh(ltv_cac.index, ltv_cac.values, color=PURPLE, height=0.58)
ax.set_title("LTV : CAC by channel", loc="left"); ax.tick_params(labelsize=8.5)
for i, v in enumerate(ltv_cac.values):
    ax.text(v + 0.15, i, f"{v:.1f}", va="center", weight="bold", fontsize=9)
ax.set_xlim(0, ltv_cac.max() * 1.18); clean(ax)
# Usage vs churn: churn rate by usage band (all snapshots)
ax = fig.add_axes([0.80, 0.42, 0.175, 0.32])
snap = fact.copy()
snap["usage_band"] = pd.cut(snap.usage_score, [0, 30, 45, 60, 75, 101],
                             labels=["<30", "30–45", "45–60", "60–75", "75+"])
band = snap.groupby("usage_band", observed=True).movement_type.apply(
    lambda s: 100 * (s == "Churned").mean())
ax.bar(band.index.astype(str), band.values, color=["#C0392B", AMBER, VIOLET, PURPLE, TEAL], width=0.62)
ax.set_title("Churn % by usage score", loc="left"); ax.set_xlabel("Usage score band")
for i, v in enumerate(band.values):
    ax.text(i, v + 0.15, f"{v:.1f}%", ha="center", weight="bold", fontsize=9)
clean(ax)
ax = fig.add_axes([0.045, 0.09, 0.45, 0.20])
risk_plan = latest[latest.is_at_risk == 1].groupby("plan_name").mrr_usd.sum().reindex(
    ["Starter", "Growth", "Enterprise"]).fillna(0)
ax.bar(risk_plan.index, risk_plan.values, color=["#C0392B", AMBER, TEAL], width=0.52)
ax.yaxis.set_major_formatter(usd); ax.set_title("At-risk MRR by plan (Dec 2026)", loc="left")
for i, v in enumerate(risk_plan.values):
    ax.text(i, v + 350, f"${v:,.0f}", ha="center", weight="bold", fontsize=10)
clean(ax)
ax = fig.add_axes([0.56, 0.09, 0.415, 0.20]); ax.axis("off")
ax.text(0, 1, "Recommended save play", fontsize=12.5, weight="bold", va="top")
ax.text(0, 0.80, "Contact the 104 at-risk accounts before renewal, starting with the\n"
                 "highest-MRR names above. Low usage is the strongest churn signal\n"
                 "in this data — a 30-minute value review beats a discount.",
        fontsize=10.5, color=GREY, va="top", linespacing=1.55)
fig.savefig(IMG / "04-customer-risk-ltv.png"); plt.close(fig)

# ---------- 5. Model diagram ----------
fig = plt.figure(figsize=(16, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.5, 0.94, "Star schema — SaaS Revenue & Customer Retention", ha="center",
         fontsize=20, weight="bold", color=NAVY)
fig.text(0.5, 0.905, "FactMRR (monthly snapshot grain)  •  DimDate marked as date table  •  single-direction filters",
         ha="center", fontsize=11.5, color=GREY)
ax = fig.add_axes([0, 0, 1, 0.88]); ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")
def box(x, y, w, h, title, fields, face, title_col="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.16",
                                facecolor="white", edgecolor=face, lw=2))
    ax.add_patch(FancyBboxPatch((x, y + h - 0.62), w, 0.62,
                                boxstyle="round,pad=0.02,rounding_size=0.14", facecolor=face, edgecolor=face))
    ax.text(x + w / 2, y + h - 0.31, title, ha="center", va="center", color=title_col,
            fontsize=12.5, weight="bold")
    ax.text(x + 0.22, y + h - 0.95, fields, va="top", fontsize=10, color=NAVY, linespacing=1.5)
box(6.0, 3.1, 4.0, 3.6, "FactMRR  (fact_mrr_snapshot)",
    "month_date  → DimDate\ncustomer_key  → DimCustomer\nplan_key  → DimPlan\nchannel_key  → DimChannel\nmrr_usd · seats · is_active\nnew / expansion / contraction /\nchurned MRR · movement_type\nusage_score · support_tickets\ndays_since_last_login · is_at_risk", NAVY)
box(0.6, 5.6, 3.6, 2.2, "DimCustomer",
    "customer_key (PK)\ncustomer_id · industry · country\nsignup_month / cohort_month\nbilling_cycle · cac_usd", PURPLE)
box(0.6, 2.2, 3.6, 2.2, "DimDate  ★ date table",
    "date (PK) · year · quarter\nyear_month · month_name\nmonth_number", TEAL)
box(11.8, 5.6, 3.6, 2.2, "DimPlan",
    "plan_key (PK)\nplan_name\nlist_price_per_seat_usd", PURPLE)
box(11.8, 2.2, 3.6, 2.2, "DimChannel",
    "channel_key (PK)\nchannel_name\ntypical_cac_usd", PURPLE)
box(6.0, 0.55, 4.0, 1.7, "FactChurnEvents",
    "customer_key · churn_date\nchurn_reason · tenure at churn\nmrr_lost_usd", "#C0392B")
for (x1, y1, x2, y2, lab) in [(4.2, 6.4, 6.0, 5.9, "1 → *"), (4.2, 3.3, 6.0, 4.0, "1 → *"),
                             (11.8, 6.4, 10.0, 5.9, "* ← 1"), (11.8, 3.3, 10.0, 4.0, "* ← 1"),
                             (8.0, 2.25, 8.0, 3.1, "customer")]:
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-", color=GREY, lw=1.6))
    ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.16, lab, ha="center", fontsize=9.5, color=GREY)
fig.savefig(IMG / "05-model-diagram.png"); plt.close(fig)
print("images written:", sorted(p.name for p in IMG.glob("*.png")))
