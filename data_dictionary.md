# Data dictionary

Official source: [NYC 311 Service Requests from 2020 to Present](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9/about_data). The publisher provides field descriptions and an attached workbook (311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) at the dataset page. We intentionally retrieved only the seven required public fields. No address, precise coordinates, names, free text or identifiers of individuals.

## Source fields (selected CSV)
| Raw field | Type | Meaning |
|---|---|---|
| unique_key | Text | published unique service request identifier, not an individual identifier |
| created_date | Floating timestamp | agency request creation date/time |
| closed_date | Floating timestamp, nullable | time agency recorded request as closed; not necessarily physical resolution |
| agency | Text | responding agency acronym; all DPR |
| complaint_type | Text | Problem, formerly Complaint Type; high-level service topic |
| borough | Text | borough; Unspecified allowed |
| status | Text | source request status as published at retrieval |

## Cleaned model
| Table | Field | Type/definition |
|---|---|---|
| FactRequest | RequestKey | Text; unique published key |
| FactRequest | CreatedDate | Date, local wall-clock date from created_date |
| FactRequest | CreatedTimestamp | Date/time, ISO local floating time |
| FactRequest | ClosedTimestamp | Nullable date/time, ISO local floating time |
| FactRequest | BoroughKey | Whole number, FK DimBorough |
| FactRequest | ProblemKey | Whole number, FK DimProblem |
| FactRequest | Status | Text, trimmed and normalized to title case |
| FactRequest | ClosedFlag | Whole number, 1 iff normalized Status=Closed |
| FactRequest | DurationValid | Whole number, 1 iff ClosedFlag=1 and both dates parsed and nonnegative interval |
| FactRequest | DurationHours | Nullable decimal hours from Close minus Create, only for DurationValid=1 |
| FactRequest | Within7Flag | Whole number, 1 iff valid interval <=168 hours, otherwise 0 |
| FactRequest | Over30Flag | Whole number, 1 iff valid interval >720 hours, otherwise 0 |
| DimDate | Date, Month, MonthName, WeekStart | Date grain of 91 creation days, sortable YYYY-MM, display month and Monday week start |
| DimBorough | BoroughKey, Borough | Whole number/text mapping; 5 named boroughs and Unspecified |
| DimProblem | ProblemKey, Problem | Whole number/text mapping; 11 published problem categories |

The HTML embeds a minimal list of day offset, borough/problem indices (zero-based), closed flag, and valid interval in seconds. No RequestKey or precise timestamps appear in HTML. Data exports are grouped summary rows only.
