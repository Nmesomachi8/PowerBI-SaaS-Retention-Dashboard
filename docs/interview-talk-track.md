# 2-minute interview talk track

**The problem (20s).** "I built a Power BI dashboard answering one question
for a SaaS business: how much recurring revenue are we losing to churn, who
churns and why, and who is at risk right now? 24 months, 939 customers,
three plans, six acquisition channels."

**The model (30s).** "I modelled it as a star schema at monthly snapshot
grain — FactMRR with explicit new, expansion, contraction and churned MRR
columns, so the waterfall reconciles to the dollar. DimDate is marked as the
date table, single-direction filters, keys hidden, measures in display
folders. Power Query cleans the raw files first: duplicate customer-months,
null usage scores, inconsistent casing."

**The DAX (30s).** "Beyond MRR and churn rates, the interesting measures are
NRR and GRR — I take customers active 12 months ago, re-value them today with
churned customers at zero; GRR caps each customer at their base so expansion
can't hide churn. Cohort retention is a matrix of signup cohort by tenure.
At-risk is a rule on usage, login recency and support tickets."

**The findings (30s).** "MRR is $217k, NRR 112% but GRR only 83% — expansion
is carrying growth. 57% of churn happens in the first 3 months, mostly low
usage, and Social Ads customers churn at 8.85% a month versus 0.45% for
Partner. $31,932 of MRR — 14.7% — is at risk right now, mostly Enterprise."

**The decisions (10s).** "So my recommendations: fix 90-day onboarding,
rebalance spend toward referral and partner channels, push annual billing,
and run a weekly save play on the at-risk list, highest MRR first."

**If asked about the data:** "It's synthetic with documented business logic,
seeded and reproducible — and I wrote a validation script that recomputes
every headline KPI from the CSVs, including a waterfall reconciliation check,
so the numbers in the README are provably the numbers in the data."
