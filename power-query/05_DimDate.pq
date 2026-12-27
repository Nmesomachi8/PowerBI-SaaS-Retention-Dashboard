// DimDate — generated in Power Query, then marked as date table in Model view
let
    StartDate = #date(2025, 1, 1),
    EndDate = #date(2026, 12, 31),
    Days = Duration.Days(EndDate - StartDate) + 1,
    Dates = List.Dates(StartDate, Days, #duration(1, 0, 0, 0)),
    Table1 = Table.FromList(Dates, Splitter.SplitByNothing(), {"date"}),
    Typed = Table.TransformColumnTypes(Table1, {{"date", type date}}),
    Year = Table.AddColumn(Typed, "year", each Date.Year([date]), Int64.Type),
    MonthNum = Table.AddColumn(Year, "month_number", each Date.Month([date]), Int64.Type),
    MonthName = Table.AddColumn(MonthNum, "month_name", each Date.MonthName([date]), type text),
    YearMonth = Table.AddColumn(MonthName, "year_month",
                    each Date.ToText([date], "yyyy-MM"), type text),
    Quarter = Table.AddColumn(YearMonth, "quarter",
                    each "Q" & Text.From(Date.QuarterOfYear([date])), type text),
    YearQuarter = Table.AddColumn(Quarter, "year_quarter",
                    each Text.From(Date.Year([date])) & "-Q" &
                         Text.From(Date.QuarterOfYear([date])), type text)
in
    YearQuarter
