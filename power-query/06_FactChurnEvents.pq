let
    Source = Csv.Document(File.Contents("C:\Portfolio\PowerBI-SaaS-Retention-Dashboard\data\raw\raw_churn_events.csv"),
                 [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"customer_key", Int64.Type}, {"churn_month", type text},
        {"churn_date", type date}, {"tenure_months_at_churn", Int64.Type},
        {"plan_key_at_churn", Int64.Type}, {"channel_key", Int64.Type},
        {"churn_reason", type text}, {"mrr_lost_usd", type number}}),
    Deduped = Table.Distinct(Typed, {"customer_key"})
in
    Deduped
