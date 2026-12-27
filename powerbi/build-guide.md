# Build guide — recreate the report in Power BI Desktop

The screenshots in `images/` are the target design (built from the same data
and KPIs). Follow these steps to produce the `.pbix`; it takes about 45–60
minutes the first time.

## 1. Load data (≈10 min)
1. Open Power BI Desktop → **Get data → Blank query** for each file in
   `power-query/`, paste the M code into **Advanced Editor**, and rename the
   query to match the file (FactMRR, DimCustomer, DimPlan, DimChannel,
   DimDate, FactChurnEvents).
2. Update the `C:\Portfolio\...` path in each script to where you cloned the repo.
3. **Close & Apply.**

*Shortcut:* load the clean CSVs in `data/model/` directly and rename tables to
match. You lose the Power Query cleaning story, so the raw route is preferred.

## 2. Model (≈10 min)
1. Model view: create the 8 relationships in `relationships.csv`.
2. Mark DimDate as date table; turn off auto date/time
   (File → Options → Data Load).
3. Hide key columns; sort month_name by month_number, plan_name by plan_tier.
4. Create an empty **Measures** table (Enter data → one column → delete it),
   then paste each measure from `dax/measures.dax` and set its display folder
   and format (see `model-specification.md`).

## 3. Theme & pages (≈25 min)
1. View → Themes → Browse → `powerbi/theme.json`.
2. Set each page to 16:9. Add a navy title bar shape, page title, and slicers
   for DimDate[year_month], DimPlan[plan_name], DimChannel[channel_name].
3. **Executive Overview** — 5 KPI cards (MRR, ARR, Active Customers, Logo
   Churn Rate %, NRR %); area chart MRR by month; bar chart of the four
   movement measures (last 12 months); column chart Active Customers by month.
4. **Churn Analysis** — cards; bar churn % by plan; bar churn % by channel;
   bar churn reasons (FactChurnEvents); column tenure band; column billing cycle.
5. **Cohort & Retention** — matrix: rows DimCustomer[cohort_month], columns
   FactMRR[tenure_months], values Cohort Retention %; conditional formatting
   colour scale red → purple. Line chart retention by starting plan.
6. **Customer Risk & LTV** — cards; table of at-risk customers sorted by MRR
   (filter is_at_risk = 1, latest month) with drillthrough to a customer page;
   bar LTV:CAC by channel; column churn % by usage band; bar At-Risk MRR by plan.
7. Add bookmarks for page navigation and alt text on each visual
   (Format → General → Alt text).

## 4. Validate before publishing (≈5 min)
Check the Dec 2026 cards against `validation/kpi-summary.json`:
MRR $217,373 · Active customers 662 · NRR 112.4% · At-risk MRR $31,932.
If a card differs, the usual cause is a missing date-table mark or a
two-way relationship.

## 5. Save & publish
Save as `SaaS-Retention-Dashboard.pbix` in the repo root, replace the preview
images with screenshots of your pages, and commit.
