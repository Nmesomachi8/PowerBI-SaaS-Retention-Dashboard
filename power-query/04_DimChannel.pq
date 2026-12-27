let
    Source = Csv.Document(File.Contents("C:\Portfolio\PowerBI-SaaS-Retention-Dashboard\data\raw\raw_channels.csv"),
                 [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"channel_key", Int64.Type}, {"channel_name", type text},
        {"typical_cac_usd", type number}})
in
    Typed
