# CDEBite Source Profiling Notes

## 1. Overview

Source profiling was carried out to understand the data structure, sizeof the data, relationships and data quality issues before developing the pipeline.

### Source Summary

| Source | Datasets | Records |
|---|---:|---:|
| Supabase PostgreSQL | 6 | 73,851 |
| AWS S3 | 2 | 157,563 |
| Google Sheets | 4 | 4,379 |
| **Total** | **12** | **235,793** |

Record counts represent the source data before cleaning and deduplication.

## 2. Supabase PostgreSQL

**Schema:** = cde_capstone_project

**Profiling using SQL**

| Table | Records |
|---|---:|
| users | 2,000 |
| restaurants | 120 |
| couriers | 150 |
| orders | 15,500 |
| order_items | 38,754 |
| payments | 17,327 |
| Total | 73,851 |

### Findings

- All six tables have primary keys.
- Five foreign key relationships were identified.
- 12,402 out of 15,500 orders were delivered.
- 437 orders have no assigned courier.
- 1,827 orders have two payment attempts.
- Some tables contain an `updated_at` column suitable for consideration for incremental extraction.

## 3. AWS S3

**File format:** Snappy-compressed Parquet

**Data period:** 1–31 October 2026

**Profiling using Boto3, PyArrow and Python**

| Dataset | Files | Records |
|---|---:|---:|
| app_events | 31 | 77,490 |
| driver_gps_pings | 31 | 80,073 |
| Total | 62 | 157,563 |

### Findings

**Application Events**

- All event IDs are unique.
- 15,500 distinct sessions were identified.
- Five sessions have incomplete event sequences.
- All sessions contain an order placement event.
- Promotional codes have inconsistent capitalisation.
- Event properties contain JSON data.

**Courier GPS Data**

- 832 GPS identifiers occur twice.
- Duplicate observations differ only in their `received_at` timestamps.
- No missing values were identified.


Both datasets have complete daily partitions, with no empty files or observed schema inconsistencies.

## 4. Google Sheets

**Profiling tools:** Python and Pandas.

| Dataset | Records |
|---|---:|
| support_refunds_disputes | 662 |
| restaurant_commission_contracts | 240 |
| marketing_campaigns_promos | 5 |
| courier_shifts_incentives | 3,472 |
| Total | 4,379 |

### Findings

- No missing values or exact duplicate records were identified.
- All candidate primary keys are unique.
- Refund records contain 336 approved and 326 pending requests.
- Each restaurant has two contract versions.
- Commission rates changed for 75 restaurants.
- Promotional codes have inconsistent capitalisation.
- Some courier shifts extend beyond midnight.

## 6. Data Quality Issues and Handling

| Issue | Handling approach |
|---|---|
| Duplicate GPS observations | Deduplicate during transformation |
| Inconsistent promotional codes | Standardise using uppercase and trim |
| Multiple payment attempts | Aggregate payments at order level |
| Unmatched refund records | Retain for reconciliation |
| Changing commission rates | Join using contract effective dates |
| Incomplete application sessions | Retain and flag incomplete sessions |
| Overnight courier shifts | Calculate duration using full timestamps |
| Different refund statuses | Handle approved and pending refunds separately |

## 7. Ingestion Strategy

| Source | Approach |
|---|---|
| PostgreSQL | Initial full load and incremental extraction for suitable tables |
| AWS S3 | File-based incremental ingestion |
| Google Sheets | Full snapshot extraction |

Python is used to ingest data from all three sources into the AWS S3 raw data lake.
