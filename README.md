# ParkPulse — NYC Parks 311 Service Request Operations

**[Live Interactive Dashboard](https://mdehteshamaslam.github.io/nyc-parks-311-response-powerbi/)** • [Interactive HTML source](index.html) • [Preview](preview.png) • [Complete project ZIP](nyc-parks-311-response-powerbi.zip)

![Static analytical preview](preview.png)

## Objective
A public-service operations manager needs to understand the volume, recorded closure status, and delay profile of NYC Department of Parks & Recreation (DPR) customer requests. This report isolates one complete creation cohort (Q2 2025), highlights high-volume issues and the cases not marked closed as of the extraction, and lets the analyst drill into borough and problem categories. It is an original analytics project, not a city-produced report or a claim about service quality.

## Source and usage
- Provider: NYC 311 / NYC Office of Technology and Innovation. [Official dataset page](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9/about_data), dataset ID erm2-nwe9.
- Exact API extract URL: [CSV query](https://data.cityofnewyork.us/resource/erm2-nwe9.csv?%24select=unique_key%2Ccreated_date%2Cclosed_date%2Cagency%2Ccomplaint_type%2Cborough%2Cstatus&%24where=agency%3D%27DPR%27+AND+created_date+%3E%3D+%272025-04-01T00%3A00%3A00%27+AND+created_date+%3C+%272025-07-01T00%3A00%3A00%27&%24order=unique_key+ASC&%24limit=50000).
- Scope: agency DPR, created_date >= 2025-04-01 and < 2025-07-01, seven selected fields, ordered by unique_key, limit 50,000. Separate count(*) API returned 33,970, exactly equal to downloaded CSV row count. No sampling or truncation.
- Retrieved: 24 December 2026 (IST). Source timestamps are local floating timestamps. Raw CSV SHA-256: 0b844617737cc3161659d659b707aef9b1b47ee2b99877174f62c5a238c16dbb. Exact URL, count URL, hash and date in raw/provenance.json. Raw count response and as-downloaded projected CSV preserved.
- Reuse: NYC Open Data's [Technical Standards Manual §2.3.2](https://opendata.cityofnewyork.us/wp-content/uploads/NYC_OpenData_TechnicalStandardsManual.pdf) makes published datasets a public resource without licensing restrictions, subject to [NYC Open Data Terms of Use](https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje) and applicable NYC.gov/agency terms. The City provides datasets as informational, without warranties; it retains source version control and may update/correct the dataset. This project attributes the City, reproduces only a non-identifying projected extract, and makes no endorsement claim.
- Dataset includes only service requests routed to agencies, not all 311 calls or all parks issues. The publisher says customer PII is not disclosed. To further minimize exposure, the extract excludes addresses, ZIP codes, coordinates, incident details, descriptors and any other unnecessary fields; raw service-request IDs are public record keys, not person IDs. The dashboard itself contains no IDs or exact timestamps and exports only grouped statistics.
- Official data dictionary is described/attached on the dataset page. This project's selected-field and derived-field dictionary is quality/data_dictionary.md.

## Reproducible ETL and data quality
1. Query count(*) and select the scoped CSV directly from Socrata. Preserve original bytes and hash, retrieve one complete extract in deterministic key order. Verify count equals 33,970 and <50,000; fail on any future truncation or conflicting duplicate keys.
2. Read raw data as text, profile before transformation (rows, blank, distinct), trim whitespace; remove exact duplicate rows if any. Validate unique RequestKey and scope. No records were removed in this snapshot.
3. Parse creation and closed timestamps. Verify creation date in the cohort, source agency DPR, valid nonnegative durations for closed records. Do not assume a blank closure timestamp means zero days.
4. Normalize borough/status text; preserve Unspecified instead of assigning a borough. Create reproducible surrogate keys from sorted unique boroughs and problems. Fact retains date, key, status, and flags. Create DimDate for 91 days (Monday creation-week grouping), DimBorough and DimProblem.
5. Mark closure only when source status is Closed. For two Unspecified-status records with a closed timestamp, retain both, but exclude their durations because status conflicts. 4,516 In Progress records have no closed timestamp. Valid duration only when Closed + parseable nonnegative elapsed time. Missing analytic durations are null, not imputed. Two non-Closed statuses with closed timestamps are not treated as closed. 
6. Retain legitimate extreme intervals: max valid interval ~619 days, and 10,061 exceed 30 days. No arbitrary winsorization. Median displayed to reduce sensitivity to long intervals. Seven days is a chosen analytical benchmark, not an agency SLA.
7. Save clean star schema, profiles, quality report and grouped summaries; assert no orphan keys, duplicate IDs, invalid flag relationships, or non-null duration for non-valid cases. Test interactive logic against independent CSV totals. 
   
| Check | Before | After |
|---|---:|---:|
| Raw records / fact unique keys | 33,970 | 33,970 |
| Exact duplicate rows | 0 | 0 |
| Duplicate primary keys | 0 | 0 |
| Missing or invalid creation date | 0 | 0 |
| Blank closure timestamps | 4,516 | 4,516 retained |
| Negative elapsed duration | 0 | 0 |
| Closed timestamp with non-Closed status | 2 | retained, duration null |
| Valid closure durations | 29,452 | 29,452 |
| Null analytical duration | — | 4,518 |
| Unspecified borough | 6 | 6 |

See quality/quality_report.json, before_profile.csv, after_profile.csv and reconciliation summaries. Data was not artificially completed or cleaned by substituting missing values.

## KPI definitions and dashboard
| KPI | Definition |
|---|---|
| Requests | Count of eligible unique rows in selected creation cohort |
| Marked closed | Status is Closed; closure rate = closed / all selected requests |
| Not marked closed | All selected requests minus marked closed, includes Unspecified and In Progress |
| Median closure time | Median valid (closed timestamp minus creation timestamp), divided by 24 hours; excludes 4,518 missing/invalid/nonclosed |
| Within 7 days | Number with valid closure <=168 hours / all selected requests (not just those closed) |
| >30 days closed | Number of valid closure intervals >720 hours |

Filter by creation month, borough and problem. Click borough bars and problem labels to drill; reset filters. Weekly stacked bars group creation dates and split eventual recorded statuses as of extraction, not actual closure weekly throughput. Borough bars show volume and rate. Problem table reports request volume, closure rate, median days, 7-day share and >30d closed count. A dynamic insight flags the category with highest not-marked-closed count. Export the current grouped problem summary CSV. Self-contained index.html works offline.

## Evidence and operational recommendations

1. 33,970 requests across 11 problems and six borough labels (five boroughs + six unspecified records). 29,452 marked closed (86.7%); 4,518 not marked closed (4,516 In Progress + 2 Unspecified). Median administrative closure time: 9.01 days among valid closed intervals. Only 13,540 (39.9% of all requests) had a valid closed interval <=7 days; 10,061 valid closures (34.2%) took >30 days.
2. Demand increased across the creation months: April 8,169, May 12,014, June 13,787. Peak creation week Jun 16: 3,814 requests. Analyze seasonal scheduling and issue mix; one quarter does not prove a durable trend.
3. Overgrown Tree/Branches had 6,342 requests and the largest not-marked-closed count (1,646), 36.4% of the cohort's 4,518. Its recorded closure rate was 74.0%; audit outstanding cases and contractor/work-order handoffs. Damaged Tree had 8,325 requests, 1,089 not marked closed.
4. Root/Sewer/Sidewalk Condition had 2,945 requests, 765 not marked closed, median 118.3 days among valid closures, and 9.2% of all requests closed within seven days. This is a strong candidate for examining multi-agency coordination, permitting or case management; no specific causal explanation established.
5. Queens (11,855; 83.1% marked closed) and Brooklyn (11,692; 82.4%) together account for 69.3% of cohort requests. Examine problem mix and actual staffing/work orders before resource allocations; borough differences are not evidence of unfair service.

## Caveats
Status and closed timestamps are as recorded by the responding agency in a mutable daily dataset, as of the download. Closing a record is not equivalent to physical resolution or customer satisfaction. A request may be duplicated conceptually across callers despite unique record IDs. Missing or contradictory closure fields can bias closure-time results. Median excludes unclosed requests, a selected subset; open cases may ultimately be longer. No agency response-time SLA is assumed, and no geographic population adjustment. The project covers only DPR requests created in this quarter, not all NYC services or current demand. Durations use naive local floating timestamp subtraction, not timezone-normalized elapsed time; crossing daylight-saving transitions can introduce an hour of difference. Do not use these figures as official real-time operational counts. No causal claims about why a case remains open.

## Rebuild and use
Extract the full ZIP for the original folder layout. GitHub root includes individually browseable key files; the archive contains all files in their intended hierarchy. Run:
```sh
python -m pip install -r requirements.txt
python scripts/clean.py
node scripts/test-logic.js
python scripts/preview.py
```
The optional `python scripts/clean.py --download` refreshes the same query but may yield different current status values and counts; the supplied raw snapshot regenerates this report. If updating, revalidate tests, findings and extraction date before publishing. The static preview is independently drawn from cleaned data rather than a native Power BI screenshot. Open index.html directly (no server or external assets required).

Power BI: import four CSVs, set types, create relationships, apply theme, add DAX measures and build visuals as described in powerbi/Model.md. Native .pbix creation is unavailable here. The project is Power BI-ready, not a native Power BI report.

## Structure
- raw/ exact projected source CSV, count response, provenance (full ZIP)
- data/ FactRequest, DimDate, DimProblem, DimBorough CSVs
- quality/ before/after reports, summaries, data dictionary, test result
- scripts/ ETL and HTML template, independent preview renderer, JS logic tests
- powerbi/ model guide, measures and theme
- index.html live interactive entry point; preview.png static analytical view
