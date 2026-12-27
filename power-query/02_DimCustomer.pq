// DimCustomer — dedupe, standardise country casing, fill missing industry
let
    Source = Csv.Document(File.Contents("C:\Portfolio\PowerBI-SaaS-Retention-Dashboard\data\raw\raw_customers.csv"),
                 [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"customer_key", Int64.Type}, {"customer_id", type text},
        {"company_name", type text}, {"industry", type text},
        {"country", type text}, {"channel_key", Int64.Type},
        {"signup_month", type text}, {"signup_date", type date},
        {"initial_plan_key", Int64.Type}, {"billing_cycle", type text},
        {"cac_usd", type number}}),
    Deduped = Table.Distinct(Typed, {"customer_key"}),
    CleanCountry = Table.TransformColumns(Deduped,
        {{"country", each Text.Proper(Text.Trim(_)), type text},
         {"industry", each if _ = null or Text.Trim(_) = "" then "Not specified" else Text.Trim(_), type text}}),
    Cohort = Table.AddColumn(CleanCountry, "cohort_month", each [signup_month], type text),
    RemovedHelpers = Table.RemoveColumns(Cohort, {"engagement_baseline", "status_dec_2026"})
in
    RemovedHelpers
