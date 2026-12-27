// FactMRR — load raw monthly snapshots, clean, dedupe
let
    Source = Csv.Document(File.Contents("C:\Portfolio\PowerBI-SaaS-Retention-Dashboard\data\raw\raw_mrr_snapshots.csv"),
                 [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"month_date", type date}, {"customer_key", Int64.Type},
        {"plan_key", Int64.Type}, {"channel_key", Int64.Type},
        {"is_active", Int64.Type}, {"seats", Int64.Type},
        {"mrr_usd", type number}, {"previous_mrr_usd", type number},
        {"movement_type", type text}, {"new_mrr_usd", type number},
        {"expansion_mrr_usd", type number}, {"contraction_mrr_usd", type number},
        {"churned_mrr_usd", type number}, {"usage_score", type number},
        {"support_tickets", Int64.Type}, {"days_since_last_login", Int64.Type},
        {"tenure_months", Int64.Type}, {"is_at_risk", Int64.Type}}),
    // Raw file contains duplicate customer-months and ~1% null usage scores
    Deduped = Table.Distinct(Typed, {"month_date", "customer_key"}),
    FilledUsage = Table.ReplaceValue(Deduped, null, 50, Replacer.ReplaceValue, {"usage_score"}),
    Trimmed = Table.TransformColumns(FilledUsage,
        {{"movement_type", each Text.Proper(Text.Trim(_)), type text}})
in
    Trimmed
