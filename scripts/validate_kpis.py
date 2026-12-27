"""
Recompute every headline KPI in the README directly from data/model/*.csv.
Writes validation/kpi-summary.json and docs/validation-summary.md.
Run from repo root:  python scripts/validate_kpis.py
Exits non-zero if a reconciliation check fails.
"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "data" / "model"
fact = pd.read_csv(M / "fact_mrr_snapshot.csv", parse_dates=["month_date"])
cust = pd.read_csv(M / "dim_customer.csv")
plan = pd.read_csv(M / "dim_plan.csv")
chan = pd.read_csv(M / "dim_channel.csv")
churn = pd.read_csv(M / "fact_churn_events.csv")

fact["ym"] = fact.month_date.dt.strftime("%Y-%m")
months = sorted(fact.ym.unique())
latest, prior, year_ago = months[-1], months[-2], months[-13]
active = fact[fact.is_active == 1]

def snap(ym): return active[active.ym == ym]
def mrr(ym): return float(snap(ym).mrr_usd.sum())
def n_active(ym): return int(snap(ym).customer_key.nunique())

# Monthly logo / revenue churn (churned in month / active at end of prior month)
rows = []
for i in range(1, len(months)):
    ym, prev = months[i], months[i - 1]
    ch = fact[(fact.ym == ym) & (fact.movement_type == "Churned")]
    rows.append(dict(ym=ym, churned_customers=ch.customer_key.nunique(),
                     churned_mrr=float(-ch.churned_mrr_usd.sum()),
                     logo_churn_rate=ch.customer_key.nunique() / n_active(prev),
                     revenue_churn_rate=float(-ch.churned_mrr_usd.sum()) / mrr(prev)))
monthly = pd.DataFrame(rows)
last6 = monthly.tail(6); last12 = monthly.tail(12)

# NRR / GRR: cohort active 12 months ago, tracked to latest month
base = snap(year_ago).set_index("customer_key").mrr_usd
now = snap(latest).set_index("customer_key").mrr_usd
now_aligned = now.reindex(base.index).fillna(0)
grr = float(now_aligned.clip(upper=base).sum() / base.sum())
nrr = float(now_aligned.sum() / base.sum())

# TTM MRR movements
ttm = fact[fact.ym.isin(months[-12:])]
movements = {k: float(ttm[c].sum()) for k, c in
             [("new", "new_mrr_usd"), ("expansion", "expansion_mrr_usd"),
              ("contraction", "contraction_mrr_usd"), ("churned", "churned_mrr_usd")]}

arpu = mrr(latest) / n_active(latest)
rev_churn_6m = float(last6.revenue_churn_rate.mean())
GROSS_MARGIN = 0.80
ltv = arpu * GROSS_MARGIN / rev_churn_6m  # margin-adjusted LTV
avg_cac = float(cust.cac_usd.mean())

# Segment monthly logo churn (churn events / avg active base in segment)
def segment_churn(dim, key, name):
    f = fact.merge(dim, on=key, how="left")
    out = {}
    for label, g in f.groupby(name):
        ch_n = g[g.movement_type == "Churned"].customer_key.nunique()
        ever = g.customer_key.nunique()
        # avg monthly churn: churn events / sum of prior-month active counts
        act = g[g.is_active == 1].groupby("ym").customer_key.nunique()
        denom = act.iloc[:-1].sum()
        out[str(label)] = dict(customers_ever=int(ever), churned=int(ch_n),
                               cumulative_churn_pct=round(100 * ch_n / ever, 1),
                               avg_monthly_logo_churn_pct=round(100 * ch_n / denom, 2) if denom else None)
    return out

# Tenure at churn
tenure_bands = pd.cut(churn.tenure_months_at_churn, [0, 3, 6, 12, 100],
                      labels=["1-3 months", "4-6 months", "7-12 months", "13+ months"])
tenure_share = (tenure_bands.value_counts(normalize=True).sort_index() * 100).round(1).to_dict()
reason_share = (churn.churn_reason.value_counts(normalize=True) * 100).round(1).to_dict()

# At-risk now
risk = snap(latest)[snap(latest).is_at_risk == 1]
# Cohort retention: share of signup cohort still active after k months
cohort = {}
for cm, g in cust.groupby("signup_month"):
    ids = set(g.customer_key)
    cohort[cm] = {}
    for k in [0, 3, 6, 9, 12, 18]:
        target = (pd.Period(cm, "M") + k)
        if str(target) in months:
            alive = active[(active.ym == str(target)) & active.customer_key.isin(ids)].customer_key.nunique()
            cohort[cm][k] = round(100 * alive / len(ids), 1)

kpis = dict(
    period=f"{months[0]} to {months[-1]}", latest_month=latest,
    total_customers_ever=int(cust.customer_key.nunique()),
    active_customers_latest=n_active(latest),
    churned_customers_total=int(churn.customer_key.nunique()),
    mrr_latest=round(mrr(latest), 2), arr_latest=round(mrr(latest) * 12, 2),
    mrr_prior_month=round(mrr(prior), 2),
    mrr_mom_growth_pct=round(100 * (mrr(latest) / mrr(prior) - 1), 2),
    mrr_year_ago=round(mrr(year_ago), 2),
    mrr_yoy_growth_pct=round(100 * (mrr(latest) / mrr(year_ago) - 1), 1),
    active_customers_year_ago=n_active(year_ago),
    avg_monthly_logo_churn_pct_12m=round(100 * last12.logo_churn_rate.mean(), 2),
    avg_monthly_revenue_churn_pct_12m=round(100 * last12.revenue_churn_rate.mean(), 2),
    avg_monthly_revenue_churn_pct_6m=round(100 * rev_churn_6m, 2),
    retention_rate_pct_12m=round(100 - 100 * last12.logo_churn_rate.mean(), 2),
    nrr_pct=round(100 * nrr, 1), grr_pct=round(100 * grr, 1),
    arpu_usd=round(arpu, 2), ltv_usd=round(ltv, 2),
    avg_cac_usd=round(avg_cac, 2), ltv_cac_ratio=round(ltv / avg_cac, 2),
    ttm_movements_usd={k: round(v, 2) for k, v in movements.items()},
    at_risk_customers=int(risk.customer_key.nunique()),
    at_risk_mrr_usd=round(float(risk.mrr_usd.sum()), 2),
    at_risk_mrr_pct=round(100 * float(risk.mrr_usd.sum()) / mrr(latest), 1),
    churn_by_plan=segment_churn(plan, "plan_key", "plan_name"),
    churn_by_channel=segment_churn(chan, "channel_key", "channel_name"),
    churn_tenure_share_pct={str(k): float(v) for k, v in tenure_share.items()},
    churn_reason_share_pct={k: float(v) for k, v in reason_share.items()},
    median_tenure_at_churn_months=float(churn.tenure_months_at_churn.median()),
    total_mrr_lost_to_churn_usd=round(float(churn.mrr_lost_usd.sum()), 2),
)

# --- Reconciliation checks (fail loudly) ---
checks = {}
# 1. Waterfall: prior MRR + movements in latest month = latest MRR
lm = fact[fact.ym == latest]
checks["waterfall_latest_month"] = abs(
    mrr(prior) + lm.new_mrr_usd.sum() + lm.expansion_mrr_usd.sum()
    + lm.contraction_mrr_usd.sum() + lm.churned_mrr_usd.sum() - mrr(latest)) < 1.0
# 2. Active + churned = ever acquired (no reactivations in this dataset)
checks["active_plus_churned_equals_ever"] = (
    n_active(latest) + kpis["churned_customers_total"] == kpis["total_customers_ever"])
# 3. Churn fact agrees with snapshot churn rows
checks["churn_fact_matches_snapshot"] = (
    len(churn) == len(fact[fact.movement_type == "Churned"]))
# 4. No duplicate customer-month in model fact
checks["no_duplicate_customer_month"] = not fact.duplicated(["month_date", "customer_key"]).any()
kpis["reconciliation_checks"] = {k: bool(v) for k, v in checks.items()}
assert all(checks.values()), f"FAILED checks: {checks}"

(ROOT / "validation").mkdir(exist_ok=True)
(ROOT / "validation" / "kpi-summary.json").write_text(json.dumps(kpis, indent=2))
lines = ["# Validation summary (generated by scripts/validate_kpis.py)", "",
         f"Period: {kpis['period']}  |  Latest month: {latest}", ""]
for k, v in kpis.items():
    if isinstance(v, (int, float, str)):
        lines.append(f"- **{k}**: {v}")
lines += ["", "## Reconciliation checks", ""] + \
         [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in checks.items()]
(ROOT / "docs" / "validation-summary.md").write_text("\n".join(lines) + "\n")
print(json.dumps(kpis, indent=2))
print("ALL CHECKS PASS")
