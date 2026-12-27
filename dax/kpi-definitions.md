# KPI definitions

| KPI | Definition | Notes |
|---|---|---|
| MRR | Sum of `mrr_usd` for active customers in the selected month | Snapshot grain: one row per customer per month |
| ARR | MRR × 12 | Run-rate, not recognised revenue |
| New / Expansion / Contraction / Churned MRR | Movement columns in FactMRR; contraction and churned are negative | Prior MRR + all four movements = current MRR (validated) |
| Logo churn rate | Customers churned in month ÷ active customers at end of prior month | Headline = 12-month average |
| Revenue churn rate | MRR lost to churn in month ÷ prior-month MRR | Lower than logo churn because churn is concentrated in low-value Starter accounts |
| Retention rate | 1 − logo churn rate | Monthly |
| NRR | MRR today from customers active 12 months ago (incl. expansion, churned = $0) ÷ their MRR 12 months ago | >100% means the existing base grows without new sales |
| GRR | Same cohort, each customer capped at their base MRR (expansion excluded) | Isolates churn + contraction |
| ARPU | MRR ÷ active customers | Monthly |
| LTV | ARPU × 80% gross margin ÷ avg monthly revenue churn (last 6 months, 1.51%) | Margin-adjusted; assumes constant churn |
| CAC | Mean `cac_usd` in DimCustomer | Acquisition cost per customer |
| LTV:CAC | LTV ÷ CAC | >3:1 is a common healthy benchmark |
| At-risk customer | Active and (usage score < 40 OR ≥21 days since login OR ≥3 support tickets that month) | Rule-based flag in FactMRR (`is_at_risk`) |
| Cohort retention | Active customers from a signup cohort at tenure *k* ÷ cohort size | Only cohorts old enough to reach tenure *k* are counted |
