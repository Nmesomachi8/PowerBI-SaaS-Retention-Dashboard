let
    Source = Csv.Document(File.Contents("C:\Portfolio\PowerBI-SaaS-Retention-Dashboard\data\raw\raw_plans.csv"),
                 [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"plan_key", Int64.Type}, {"plan_name", type text},
        {"list_price_per_seat_usd", type number}, {"plan_tier", Int64.Type}})
in
    Typed
