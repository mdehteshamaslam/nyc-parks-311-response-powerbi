# Power BI reconstruction guide

## Model
FactRequest contains one row per eligible published 311 service request in the Q2 2025 DPR creation cohort (33,970 rows). RequestKey is its unique identifier. Use three single-direction 1:* relationships:
- DimDate[Date] → FactRequest[CreatedDate]
- DimBorough[BoroughKey] → FactRequest[BoroughKey]
- DimProblem[ProblemKey] → FactRequest[ProblemKey]

ClosedTimestamp is a datetime attribute, not the active date relationship. The report filters by creation date, not closure date. Do not create an active closure-date relationship that would remove requests still in progress.

## Build
1. Extract ZIP. In Power BI Desktop, Get Data → Text/CSV, load four tables under data/. Rename them exactly as their file stems. Set types: RequestKey text; CreatedDate/DimDate[Date]/WeekStart date; timestamps datetime; keys, flags whole number; DurationHours decimal; labels/status text. Ensure null DurationHours and ClosedTimestamp remain null, not 0. Mark DimDate as date table using Date.
2. Create relationships above. Add each measure in Measures.dax separately. Set percentage measure formats to 1 decimal, median closure days to 1 decimal, counts whole numbers.
3. View → Themes → Browse for themes: theme.json. Set canvas to widescreen. Add slicers for DimDate[MonthName] (sort by Month), DimBorough[Borough], DimProblem[Problem].
4. Four top cards: Service requests, Closure rate, Median closure days, Within 7 days share of all requests. Subtitle cards/tooltip for Not marked closed, Marked closed, Valid closed intervals and Within 7 days.
5. Stacked column chart: DimDate[WeekStart] by Marked closed and Not marked closed. Use ascending week and show partial edge weeks; title explicitly creation week. Bar chart: DimBorough[Borough] vs Service requests; include Closure rate tooltip, sort descending. Enable cross-filtering.
6. Table: DimProblem[Problem], Service requests, Not marked closed, Closure rate, Median closure days, Within 7 days share of all requests, Over 30 days closed. Conditional formatting on closure rate and pending count. Enable cross-filtering and drill; sort Service requests descending.
7. Use a text box for source, cohort, extracted-status date and limitations. Seven days is an analytical benchmark, not a contractual or agency SLA. Include data dictionary.
8. Check dashboard default: 33,970 requests, 29,452 marked closed, 86.7%, 9.0 median days, 39.9% within seven days across all requests. Queens filter: 11,855, 83.1%, 13.6 days. June filter: 13,787 requests. Reset all filters. Save PBIX in native Windows Desktop.

Do not average medians by group; calculate over the selected underlying valid request intervals. Do not use closures per creation week as completed-work throughput.
