# SaaS Revenue & Customer Retention Dashboard (Power BI)

**Esther Odinihu** — Data Analyst (PL-300) · [GitHub](https://github.com/Nmesomachi8)

> **Business question:** How much recurring revenue is the company losing to churn, which customers churn, and which active customers are at risk right now?

A Power BI report covering 24 months (Jan 2025 – Dec 2026) and 939 customers, of whom 662 were still active in Dec 2026. It focuses on the core SaaS metrics: MRR, churn, retention, ARPU and at-risk customers, broken down by plan and acquisition channel. Built with Power Query cleaning, a star-schema model, and core DAX measures.

*Note: synthetic data, generated for this project.*

## Key metrics (Dec 2026)

| Metric | Value |
|---|---|
| MRR | **$217,373** |
| Active customers | **662** |
| Logo churn | **3.67% / month** |
| Revenue churn | **1.98% / month** |
| Retention | **662 of 939 customers still active** |
| ARPU | **$328 / month** |
| At-risk customers | **104 active customers · $31,932 MRR (14.7% of MRR)** |

Monthly logo churn by plan: **Starter 6.41% · Growth 2.84% · Enterprise 1.13%**

## What the dashboard shows

- **Executive overview** — MRR, active customers, churn and ARPU, with MRR by plan and acquisition channel.
- **Churn analysis** — churn by plan, channel and billing cycle, and when in the customer lifetime churn happens.
- **At-risk customers** — a follow-up list of active customers flagged as at risk, with the MRR at risk.

### Executive overview

![Executive overview](images/01-executive-overview.png)

### Churn analysis

![Churn analysis](images/02-churn-analysis.png)

## Key findings

1. **Starter customers churn most.** Monthly logo churn is 6.41% on Starter, compared with 2.84% on Growth and 1.13% on Enterprise.
2. **Acquisition channel matters.** Social Ads customers churn at 8.85% per month (52.9% overall), while Referral customers churn at just 1.46% per month.
3. **Churn happens early.** 57.4% of churned customers left within their first 3 months.
4. **Annual billing retains better.** Overall churn is 19.7% for annual billing, compared with 36.3% for monthly billing.
5. **104 active customers are at risk**, representing $31,932 in MRR — 14.7% of total MRR.

## Recommendations

1. **Strengthen onboarding for new and Starter customers**, especially in the first 3 months.
2. **Invest more in referral acquisition**, and review Social Ads targeting and expectations.
3. **Encourage annual billing**, for example with an annual-plan discount.
4. **Follow up the at-risk list**, starting with the highest-MRR customers.

## How it was built

- **Power Query** — cleaned the subscription data before modelling.
- **Data model** — star schema with fact and dimension tables and a dedicated date table.
- **Core DAX measures** — MRR, active customers, churned customers, churn rate, retention, ARPU, at-risk customers and MRR at risk.
- **Formatting** — conditional formatting to highlight high churn and at-risk customers.

### Data model

![Data model](images/05-data-model.png)

## Files in this repo

- `powerbi/` — the Power BI report
- `dax/` — the core DAX measures used in the report
- `power-query/` — data cleaning steps
- `data/` — source data
- `images/` — dashboard screenshots
- `docs/` — project notes
- `scripts/` and `validation/` — data preparation and checks

## Tools

Power BI Desktop · Power Query · DAX · SQL
