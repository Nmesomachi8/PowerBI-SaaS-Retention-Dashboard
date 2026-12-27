"""
Generate a reproducible, documented SYNTHETIC SaaS dataset for a Power BI
portfolio project. No real company or customer data is used.

Business logic encoded on purpose (so the dashboard has defensible insights):
- Churn hazard is highest in the first 3 months of tenure (onboarding risk).
- Starter plan, monthly billing and Social Ads acquisition churn fastest.
- Referral and Partner customers retain best but cost more to acquire.
- Growth/Enterprise customers expand seats, so expansion partly offsets churn.
- Low product usage and more support tickets precede churn.

Seed: 42. Period: Jan 2025 - Dec 2026 (24 monthly snapshots).
Outputs: data/raw/*.csv (deliberately messy) and data/model/*.csv (clean,
star-schema-ready). Run from the repo root:  python scripts/generate_synthetic_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
ROOT = Path(__file__).resolve().parents[1]
RAW, MODEL = ROOT / "data" / "raw", ROOT / "data" / "model"
RAW.mkdir(parents=True, exist_ok=True); MODEL.mkdir(parents=True, exist_ok=True)

MONTHS = pd.period_range("2025-01", "2026-12", freq="M")
PLANS = {  # plan_key: (name, base price per seat-month USD, typical seats)
    1: ("Starter", 29, (1, 3)),
    2: ("Growth", 79, (1, 4)),
    3: ("Enterprise", 249, (1, 6)),
}
CHANNELS = {  # channel_key: (name, CAC USD, churn hazard multiplier, plan mix)
    1: ("Organic Search", 900, 0.85, [0.55, 0.35, 0.10]),
    2: ("Paid Search", 2400, 1.00, [0.45, 0.40, 0.15]),
    3: ("Social Ads", 700, 1.65, [0.75, 0.22, 0.03]),
    4: ("Referral", 1200, 0.55, [0.35, 0.45, 0.20]),
    5: ("Partner", 3500, 0.60, [0.15, 0.45, 0.40]),
    6: ("Outbound Sales", 6000, 0.80, [0.05, 0.45, 0.50]),
}
INDUSTRIES = ["Technology", "Healthcare", "Finance", "Retail & E-commerce",
              "Education", "Professional Services", "Manufacturing", "Media"]
COUNTRIES = ["United States", "United Kingdom", "Canada", "Germany",
             "Australia", "Nigeria", "India", "Netherlands"]
COUNTRY_P = [0.42, 0.14, 0.10, 0.08, 0.07, 0.07, 0.07, 0.05]
CHURN_REASONS = ["Low usage / did not see value", "Too expensive",
                 "Missing features", "Switched to competitor",
                 "Business closed / budget cut", "Poor support experience"]
REASON_P = [0.34, 0.22, 0.16, 0.13, 0.09, 0.06]

customers, snapshots, churn_events = [], [], []
cid = 0
for mi, month in enumerate(MONTHS):
    # Acquisition grows over time: ~26/month early -> ~52/month late.
    n_new = int(round(26 + mi * 1.15 + rng.normal(0, 2)))
    for _ in range(max(n_new, 15)):
        cid += 1
        ch_key = int(rng.choice(list(CHANNELS), p=[0.24, 0.20, 0.22, 0.16, 0.10, 0.08]))
        ch_name, cac_base, hazard_mult, plan_mix = CHANNELS[ch_key]
        plan_key = int(rng.choice([1, 2, 3], p=plan_mix))
        annual = rng.random() < (0.25 if plan_key == 1 else 0.45 if plan_key == 2 else 0.65)
        seats = int(rng.integers(PLANS[plan_key][2][0], PLANS[plan_key][2][1] + 1))
        mrr = float(PLANS[plan_key][1] * seats)
        if annual:
            mrr *= 0.85  # annual-billing discount, recognised monthly
        cac = float(round(cac_base * rng.lognormal(0, 0.25) * (1 + 0.6 * (plan_key - 1))))
        # Latent engagement: drives usage score and churn.
        engagement = float(np.clip(rng.normal(62, 20) - (12 if ch_key == 3 else 0)
                                   + (10 if ch_key in (4, 5) else 0), 5, 98))
        cust = dict(customer_key=cid, customer_id=f"CUST-{cid:04d}",
                    company_name=f"Company {cid:04d}",
                    industry=str(rng.choice(INDUSTRIES)),
                    country=str(rng.choice(COUNTRIES, p=COUNTRY_P)),
                    channel_key=ch_key, signup_month=str(month),
                    signup_date=str(month.to_timestamp().date()),
                    initial_plan_key=plan_key,
                    billing_cycle="Annual" if annual else "Monthly",
                    cac_usd=cac, engagement_baseline=round(engagement, 1))
        customers.append(cust)

        prev_mrr, churned = 0.0, False
        for t in range(mi, len(MONTHS)):
            tenure = t - mi  # months since signup; 0 = signup month
            snap_month = MONTHS[t]
            usage = float(np.clip(engagement + rng.normal(0, 9) - max(0, tenure - 8) * 0.4, 2, 100))
            tickets = int(rng.poisson(0.35 + (1.1 if usage < 35 else 0) + (0.4 if plan_key == 3 else 0)))
            days_login = int(np.clip(rng.gamma(2.0, 3.0) + (18 if usage < 35 else 0), 0, 60))

            if tenure > 0:
                # --- churn hazard for this month ---
                base = {1: 0.055, 2: 0.032, 3: 0.016}[plan_key]
                tenure_mult = 1.9 if tenure <= 3 else 1.25 if tenure <= 6 else 0.8
                usage_mult = 2.1 if usage < 35 else 1.3 if usage < 50 else 0.65
                billing_mult = 0.55 if annual else 1.15
                p_churn = min(base * tenure_mult * usage_mult * billing_mult * hazard_mult, 0.45)
                if rng.random() < p_churn:
                    snapshots.append(dict(
                        month_date=str(snap_month.to_timestamp().date()),
                        customer_key=cid, plan_key=plan_key, channel_key=ch_key,
                        is_active=0, seats=0, mrr_usd=0.0, previous_mrr_usd=round(prev_mrr, 2),
                        movement_type="Churned", new_mrr_usd=0.0, expansion_mrr_usd=0.0,
                        contraction_mrr_usd=0.0, churned_mrr_usd=round(-prev_mrr, 2),
                        usage_score=round(usage, 1), support_tickets=tickets,
                        days_since_last_login=days_login, tenure_months=tenure,
                        is_at_risk=0))
                    reason = str(rng.choice(CHURN_REASONS, p=REASON_P))
                    if usage < 35 and rng.random() < 0.6:
                        reason = "Low usage / did not see value"
                    churn_events.append(dict(customer_key=cid,
                        churn_month=str(snap_month), churn_date=str(snap_month.to_timestamp().date()),
                        tenure_months_at_churn=tenure, plan_key_at_churn=plan_key,
                        channel_key=ch_key, churn_reason=reason,
                        mrr_lost_usd=round(prev_mrr, 2)))
                    churned = True
                    break
                # --- expansion / contraction / plan upgrade ---
                p_expand = {1: 0.05, 2: 0.11, 3: 0.14}[plan_key] * (1.4 if usage > 70 else 0.7)
                movement, new_m, exp_m, con_m = "Retained", 0.0, 0.0, 0.0
                if rng.random() < p_expand:
                    delta = prev_mrr * float(rng.uniform(0.08, 0.30))
                    seats += int(rng.integers(1, 3)); mrr = prev_mrr + delta
                    movement, exp_m = "Expansion", delta
                    if plan_key < 3 and rng.random() < 0.18:
                        plan_key += 1
                elif rng.random() < 0.03 and prev_mrr > PLANS[plan_key][1]:
                    delta = prev_mrr * float(rng.uniform(0.08, 0.22))
                    mrr = prev_mrr - delta; movement, con_m = "Contraction", -delta
                else:
                    mrr = prev_mrr
            else:
                movement, new_m, exp_m, con_m = "New", mrr, 0.0, 0.0

            at_risk = int(usage < 40 or days_login >= 21 or tickets >= 3)
            snapshots.append(dict(
                month_date=str(snap_month.to_timestamp().date()),
                customer_key=cid, plan_key=plan_key, channel_key=ch_key,
                is_active=1, seats=int(seats), mrr_usd=round(mrr, 2),
                previous_mrr_usd=round(prev_mrr, 2), movement_type=movement,
                new_mrr_usd=round(new_m, 2), expansion_mrr_usd=round(exp_m, 2),
                contraction_mrr_usd=round(con_m, 2), churned_mrr_usd=0.0,
                usage_score=round(usage, 1), support_tickets=tickets,
                days_since_last_login=days_login, tenure_months=tenure,
                is_at_risk=at_risk))
            prev_mrr = mrr
        cust["status_dec_2026"] = "Churned" if churned else "Active"

dim_customer = pd.DataFrame(customers)
fact = pd.DataFrame(snapshots)
churn = pd.DataFrame(churn_events)
dim_plan = pd.DataFrame([dict(plan_key=k, plan_name=v[0], list_price_per_seat_usd=v[1],
                              plan_tier=k) for k, v in PLANS.items()])
dim_channel = pd.DataFrame([dict(channel_key=k, channel_name=v[0],
                                 typical_cac_usd=v[1]) for k, v in CHANNELS.items()])
dim_date = pd.DataFrame([dict(date=str(d.date()), year=d.year, month_number=d.month,
                              month_name=d.strftime("%B"), year_month=d.strftime("%Y-%m"),
                              quarter=f"Q{d.quarter}", year_quarter=f"{d.year}-Q{d.quarter}")
                         for d in pd.date_range("2025-01-01", "2026-12-31", freq="D")])

# Cohort columns on dim_customer
dim_customer["cohort_month"] = dim_customer["signup_month"]
fact = fact.sort_values(["month_date", "customer_key"]).reset_index(drop=True)

for name, df in [("dim_customer", dim_customer), ("dim_plan", dim_plan),
                 ("dim_channel", dim_channel), ("dim_date", dim_date),
                 ("fact_mrr_snapshot", fact), ("fact_churn_events", churn)]:
    df.to_csv(MODEL / f"{name}.csv", index=False)

# ---- Raw (messy) versions: what Power Query cleans. Same underlying truth. ----
raw_cust = dim_customer.copy()
raw_cust["industry"] = raw_cust["industry"].where(rng.random(len(raw_cust)) > 0.04, None)
raw_cust["country"] = raw_cust["country"].str.strip()
raw_cust.loc[rng.random(len(raw_cust)) < 0.05, "country"] = \
    raw_cust.loc[rng.random(len(raw_cust)) < 0.05, "country"].str.upper()
raw_cust = pd.concat([raw_cust, raw_cust.sample(12, random_state=1)], ignore_index=True)
raw_cust.to_csv(RAW / "raw_customers.csv", index=False)

raw_fact = fact.copy()
raw_fact = pd.concat([raw_fact, raw_fact.sample(40, random_state=2)], ignore_index=True)
raw_fact.loc[rng.random(len(raw_fact)) < 0.01, "usage_score"] = None
raw_fact.to_csv(RAW / "raw_mrr_snapshots.csv", index=False)
dim_plan.to_csv(RAW / "raw_plans.csv", index=False)
dim_channel.to_csv(RAW / "raw_channels.csv", index=False)
churn.to_csv(RAW / "raw_churn_events.csv", index=False)

print(f"customers={len(dim_customer)} snapshots={len(fact)} churn_events={len(churn)}")
print(f"active Dec 2026={(fact[(fact.month_date=='2026-12-01') & (fact.is_active==1)]).customer_key.nunique()}")
