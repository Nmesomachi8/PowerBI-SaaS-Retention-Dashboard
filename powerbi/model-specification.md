# Semantic model specification

Star schema, monthly snapshot grain. See `images/05-model-diagram.png` and
`relationships.csv`.

## Tables

| Table | Source | Grain | Rows |
|---|---|---|---|
| FactMRR | `data/raw/raw_mrr_snapshots.csv` via `power-query/01_FactMRR.pq` | 1 row per customer per month (incl. a churn row with `mrr_usd = 0`) | 8,120 |
| FactChurnEvents | `data/raw/raw_churn_events.csv` | 1 row per churned customer | 277 |
| DimCustomer | `data/raw/raw_customers.csv` | 1 row per customer | 939 |
| DimPlan | `data/raw/raw_plans.csv` | Starter / Growth / Enterprise | 3 |
| DimChannel | `data/raw/raw_channels.csv` | 6 acquisition channels | 6 |
| DimDate | Generated in Power Query (`05_DimDate.pq`) | 1 row per day, 2025-01-01 – 2026-12-31 | 730 |
| Measures | Empty table created in Power BI | Holds all DAX measures | — |

Clean model-ready copies of every table are in `data/model/` if you prefer to
skip the raw-cleaning step.

## Model settings

- Mark **DimDate** as the date table (`date` column). Disable auto date/time.
- All relationships many-to-one, single cross-filter direction (fact ← dimension).
- Hide all key columns (`*_key`) and `FactMRR[previous_mrr_usd]` from report view.
- Sort `DimDate[month_name]` by `month_number`; sort `DimPlan[plan_name]` by `plan_tier`.
- Measure display folders: 01 Revenue, 02 MRR Movements, 03 Customers,
  04 Churn & Retention, 05 Unit Economics, 06 Risk.
- Format: currency measures `$#,##0`; percentages `0.0%` (DAX returns decimals);
  LTV:CAC `0.0`.

## Why a snapshot fact?

MRR, churn and cohort retention are all "state at month-end" questions. A
monthly snapshot with explicit movement columns (new / expansion / contraction /
churned) makes the waterfall reconcile exactly and keeps DAX simple and fast —
no need to reconstruct history from transaction events in every measure.
