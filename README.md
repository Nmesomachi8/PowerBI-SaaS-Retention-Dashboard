# SaaS Revenue & Customer Retention Dashboard (Power BI)

**Esther Odinihu** — Data Analyst · Microsoft Certified Power BI Data Analyst Associate (PL-300)
[GitHub](https://github.com/Nmesomachi8) · [LinkedIn](https://www.linkedin.com/in/esther-odinihu-254719371)

> **Business question:** How much recurring revenue is the company losing to
> churn, which customers churn and why, and which active customers are at
> risk right now?

A 4-page Power BI report on 24 months of subscription data (Jan 2025 – Dec 2026):
939 customers acquired, 662 still active, across Starter / Growth / Enterprise
plans and 6 acquisition channels. Star-schema model, 25+ DAX measures, Power
Query cleaning, cohort retention heatmap, and an at-risk save-play list.

*Data note: the dataset is synthetic, generated with documented business logic
(`scripts/generate_synthetic_data.py`, seed 42) so the project is fully
reproducible. Every number below is recomputed from the CSVs by
`scripts/validate_kpis.py` — see `validation/kpi-summary.json`.*

---

## Headline findings

| Metric (Dec 2026 unless stated) | Value |
|---|---|
| MRR / ARR | **$217,373 / $2.61M** (+5.9% MoM) |
| Active customers | **662** of 939 acquired (277 churned) |
| Logo churn | **3.67% / month** (12-mo avg) |
| Revenue churn | **1.98% / month** (12-mo avg) |
| Net / Gross Revenue Retention | **NRR 112.4% · GRR 83.2%** |
| ARPU · LTV (margin-adjusted) · LTV:CAC | **$328/mo · $17,401 · 6.1 : 1** |
| At-risk customers / MRR | **104 customers · $31,932 (14.7% of MRR)** |

1. **Churn is an onboarding problem.** 57.4% of all churn happens within the
   first 3 months; median tenure at churn is 3 months. The top churn reason is
   "low usage / did not see value" (43.7%), ahead of price (19.5%).
2. **Starter customers churn 5.7× faster than Enterprise** — 6.41% vs 1.13%
   monthly logo churn (Growth: 2.84%). Annual billing also retains far better:
   19.7% cumulative churn vs 36.3% for monthly billing.
3. **Acquisition channel quality varies more than cost.** Social Ads customers
   churn at 8.85%/month and 52.9% have churned overall, while Referral
   (1.46%/mo) and Partner (0.45%/mo) customers retain. LTV:CAC by channel
   ranges from 1.1 (Paid Search) and 1.5 (Social Ads) to 9.5 (Referral).
   Cheap acquisition that churns in 90 days is not cheap.
4. **Expansion is carrying growth.** In the last 12 months, expansion added
   $42,198 of MRR against $29,957 lost to churn and $4,345 contraction —
   which is why NRR is 112.4% even though GRR is only 83.2%. The existing
   base grows without new sales, but only because larger accounts expand.
5. **$31,932 of MRR (14.7%) is visibly at risk now** — 104 active accounts
   with low usage, no login in 21+ days, or 3+ support tickets. Two-thirds of
   that at-risk MRR sits in Enterprise accounts ($21,317), so a short
   save-play list protects most of it.

## Recommendations

1. **Fix the first 90 days** — guided onboarding, activation milestones and a
   day-30 value review for Starter accounts; target the 57.4% early-churn share.
2. **Rebalance acquisition spend** away from Social Ads / Paid Search toward
   Referral and Partner programmes; judge channels on LTV:CAC, not CAC alone.
3. **Push annual billing** with a discount that pays for itself in retention
   (19.7% vs 36.3% cumulative churn).
4. **Run a weekly save play** on the at-risk list, highest MRR first — low
   usage is the strongest churn signal in the data (9.1% churn in the lowest
   usage band vs 2.1% in the highest), so lead with a value review, not a discount.
5. **Protect expansion** — seat-growth plays in Growth/Enterprise are what
   keep NRR above 100%; losing them exposes the 83.2% GRR underneath.

---

## Report pages

### 1 · Executive Overview
![Executive Overview](images/01-executive-overview.png)

### 2 · Churn Analysis
![Churn Analysis](images/02-churn-analysis.png)

### 3 · Cohort & Retention
![Cohort and Retention](images/03-cohort-retention.png)

### 4 · Customer Risk & LTV
![Customer Risk and LTV](images/04-customer-risk-ltv.png)

## Data model

![Star schema](images/05-model-diagram.png)

Star schema at monthly snapshot grain: **FactMRR** (8,120 rows, one per
customer per month, with explicit new / expansion / contraction / churned MRR
movements so the waterfall reconciles exactly), **FactChurnEvents**,
**DimCustomer**, **DimPlan**, **DimChannel**, and **DimDate** marked as the
date table. Full specification: [`powerbi/model-specification.md`](powerbi/model-specification.md),
relationships: [`powerbi/relationships.csv`](powerbi/relationships.csv),
data dictionary: [`data/data-dictionary.md`](data/data-dictionary.md).

## DAX highlights

25+ measures in [`dax/measures.dax`](dax/measures.dax), organised in display
folders (Revenue, MRR Movements, Customers, Churn & Retention, Unit
Economics, Risk). Definitions: [`dax/kpi-definitions.md`](dax/kpi-definitions.md).

```DAX
Logo Churn Rate % =
DIVIDE ( [Churned Customers], [Active Customers Previous Month] )

Cohort Retention % =
DIVIDE ( [Active Customers], [Cohort Size] )
```

NRR/GRR use a customer-level cohort join (customers active 12 months ago,
re-valued today, churned = $0; GRR caps each customer at base MRR) — see the
full measure in `dax/measures.dax`.

## Power Query

Raw files in `data/raw/` are deliberately messy — duplicate customer-months,
null usage scores, inconsistent country casing, missing industries. The M
scripts in [`power-query/`](power-query/) clean each table (types, dedupe,
null handling, standardisation) and generate DimDate.

## How to open / rebuild

This repo contains the complete project package — data, Power Query, DAX,
theme, model specification and page designs. To produce the `.pbix` in
Power BI Desktop, follow [`powerbi/build-guide.md`](powerbi/build-guide.md)
(≈45–60 minutes): load the Power Query scripts, create the relationships,
mark DimDate, paste the DAX measures, apply `powerbi/theme.json`, and build
the 4 pages to match the screenshots. Validate the Dec 2026 cards against
`validation/kpi-summary.json` (MRR $217,373 · 662 active · NRR 112.4%).

To regenerate the data and re-validate every number:

```bash
python scripts/generate_synthetic_data.py
python scripts/validate_kpis.py
python scripts/build_dashboard_previews.py
```

## Repo structure

```
├── data/raw/            messy source CSVs (Power Query input)
├── data/model/          clean star-schema CSVs
├── data/data-dictionary.md
├── power-query/         M scripts (01–06)
├── dax/                 measures.dax, kpi-definitions.md
├── powerbi/             model-specification.md, build-guide.md,
│                        relationships.csv, theme.json
├── images/              4 report pages + model diagram
├── scripts/             data generation, KPI validation, previews
├── validation/          kpi-summary.json (generated)
└── docs/                interview talk track, validation summary
```

## Limitations

- Synthetic data: patterns (early churn, channel quality, expansion) are
  encoded business logic, not observations of a real company. Partner-channel
  LTV:CAC rests on a small base (78 customers, 3 churned) and should be read
  with caution.
- LTV assumes constant churn and 80% gross margin; no discounting, no
  reactivation (churned customers never return in this dataset).
- Cohort retention is right-censored: recent cohorts have not lived long
  enough to show 12–18 month retention.
- At-risk is a transparent rule (usage / recency / tickets), not a trained
  predictive model — a natural next step.

## 2-minute interview talk track

See [`docs/interview-talk-track.md`](docs/interview-talk-track.md).
