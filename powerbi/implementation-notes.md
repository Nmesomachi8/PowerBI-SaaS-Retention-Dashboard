# Power BI implementation notes

## Data preparation
Power Query scripts in `power-query/` load the raw CSVs, standardise types
and casing, remove duplicate customer-months, handle nulls, and generate
`DimDate`. Clean star-schema tables are also provided in `data/model/`.

## Semantic model
- Fact tables: `FactMRR` at customer-month grain and `FactChurnEvents`.
- Dimensions: `DimCustomer`, `DimPlan`, `DimChannel`, and `DimDate` marked
  as the date table.
- Relationships are listed in `relationships.csv`; keys are hidden and
  measures are organised in a dedicated Measures table by display folder.
- Auto date/time is disabled; month and plan sort columns are configured in
  the model specification.

## Measures and theme
DAX measures in `dax/measures.dax` cover revenue, MRR movements, customers,
churn and retention, unit economics, and customer risk. Definitions are in
`dax/kpi-definitions.md`. The report theme is `powerbi/theme.json`.

## Report pages
1. **Executive Overview** — MRR, ARR, active customers, logo churn and NRR
   cards; MRR trend; MRR movement waterfall; active-customer trend.
2. **Churn Analysis** — churn by plan, channel, tenure band and billing
   cycle, with churn reasons.
3. **Cohort & Retention** — cohort-month by tenure-month retention matrix
   with conditional formatting, plus retention by starting plan.
4. **Customer Risk & LTV** — at-risk customer table with drillthrough,
   LTV:CAC by channel, churn by usage band, and at-risk MRR by plan.

Pages use date, plan and channel slicers, bookmark navigation, tooltips and
alt text.

## Validation
Headline measures reconcile to `validation/kpi-summary.json`:
MRR $217,373 · active customers 662 · NRR 112.4% · at-risk MRR $31,932.
The MRR waterfall also reconciles exactly: prior MRR plus new, expansion,
contraction and churned movements equals current MRR.
