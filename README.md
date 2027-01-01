# SaaS Revenue & Customer Retention Dashboard (Power BI)

**Esther Odinihu** — Data Analyst · Microsoft Certified Power BI Data Analyst Associate (PL-300)
[GitHub](https://github.com/Nmesomachi8) · [LinkedIn](https://www.linkedin.com/in/esther-odinihu-254719371)

> **Business question:** How much recurring revenue is the company losing to churn, which customers churn and why, and which active customers are at risk right now?

A Power BI report on 24 months of subscription data (Jan 2025 – Dec 2026): 939 customers acquired, 662 still active, across Starter / Growth / Enterprise plans and 6 acquisition channels. Built with Power Query cleaning, a star-schema model, and core DAX measures.

*Note: synthetic dataset created for portfolio purposes.*

## Key metrics (Dec 2026)

| Metric | Value |
|---|---|
| MRR | **$59,995** |
| Active customers | **662** |
| Overall churn rate | **29.5%** (277 of 939 customers) |
| Retention rate | **70.5%** |
| ARPU | **$91 / month** |
| At-risk customers | **85 active customers · $4,925 MRR** |

Churn by plan: **Starter 44.1% · Growth 21.5% · Enterprise 11.1%**

## What the dashboard shows

- **Executive overview** — MRR trend, active customers, churn, ARPU, and MRR by plan and acquisition channel.
- **Churn analysis** — churn by plan, channel and reason, and the monthly revenue lost to churn.
- **At-risk customers** — a follow-up list of active customers flagged as at risk, with the MRR at risk by plan and channel.

### Executive overview

![Executive overview](screenshots/01-executive-overview.png)

### Churn analysis

![Churn analysis](screenshots/02-churn-analysis.png)

## Key findings

1. **MRR grew from ~$10k to ~$60k** over the 24 months, while monthly net customer additions slowed.
2. **Starter customers churn most.** Starter churn is 44.1%, compared with 21.5% for Growth and 11.1% for Enterprise.
3. **Referral customers stay longest.** Referral churn is 18.8%, the lowest of any channel, while Paid Ads is highest at 38.3%.
4. **Price and competitors drive most churn.** "Too expensive" (24.9%) and "Switched to competitor" (20.2%) together account for 45% of churn reasons, followed by poor onboarding (17.3%).
5. **85 active customers are at risk**, representing $4,925 in MRR — about 8% of total MRR.

## Recommendations

1. **Improve Starter onboarding** in the first 90 days, where churn is highest.
2. **Review Starter pricing and value**, and track competitor offers, since price and competitor switching are the top churn reasons.
3. **Follow up the at-risk list**, starting with the highest-MRR customers.
4. **Invest more in referral and organic acquisition**, and review Paid Ads targeting, given the difference in churn by channel.

## How it was built

- **Power Query** — cleaned the subscription data: removed duplicates, standardised dates and text values, and converted amounts to USD.
- **Data model** — star schema with fact and dimension tables and a dedicated date table.
- **Core DAX measures** — MRR, active customers, churned customers, churn rate, retention rate, ARPU, at-risk customers and MRR at risk.
- **Formatting** — conditional formatting to highlight high churn and at-risk customers.

### Data model

![Data model](screenshots/05-data-model.png)

## Files in this repo

- `saas.pbix` — the Power BI report
- `measures.dax` — the core DAX measures used in the report
- `data.sql` — SQL used to prepare and check the data
- `screenshots/` — dashboard screenshots
- `data/` — source data files

## Tools

Power BI Desktop · Power Query · DAX · SQL · Excel / CSV
