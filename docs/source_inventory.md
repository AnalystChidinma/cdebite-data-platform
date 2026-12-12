# CDEBite Source Inventory

**Date:** 12 December 2026

## 1. Introduction

Before developing the data pipeline, I carried out source profiling to understand the available datasets, their structure, data volume, relationships and potential data quality issues.

CDEBite has three data sources: Supabase PostgreSQL, AWS S3 and Google Sheets.

## 2. Source Overview

| Source | Data format | Datasets | Record count |
|---|---|---:|---:|
| Supabase PostgreSQL | Relational tables | 6 | 73,851 |
| AWS S3 | Parquet | 2 | 157,563 |
| Google Sheets | Spreadsheets | 4 | 4,379 |
| **Total** | | **12** | **235,793** |

The record counts are based on the data available at the time of profiling, before any cleaning or deduplication.

## 3. Supabase PostgreSQL

PostgreSQL contains the transactional data for the food delivery platform.

- **Schema:** `cde_capstone_project`
- **Access:** PostgreSQL connection
- **Credentials:** AWS SSM Parameter Store
- **Profiling method:** SQL queries

### Available Tables

| Table | Record count | Primary key | Description |
|---|---:|---|---|
| users | 2,000 | user_id | Registered customers on the platform |
| restaurants | 120 | restaurant_id | Restaurants operating on the platform |
| couriers | 150 | courier_id | Couriers responsible for order deliveries |
| orders | 15,500 | order_id | Customer orders and their delivery lifecycle |
| order_items | 38,754 | order_item_id | Individual items purchased within an order |
| payments | 17,327 | payment_id | Payment attempts associated with customer orders |
| **Total** | **73,851** | | |

### Profiling Findings

- All six tables have primary keys.
- Five foreign key relationships exist within the source schema.
- The users table has a unique constraint on email.
- Out of 15,500 orders, 12,402 were delivered.
- A total of 437 orders have no assigned courier.
- Some orders have more than one payment attempt.
- A total of 1,827 orders have two payment attempts.
- Some tables contain an `updated_at` column that can be considered for incremental extraction.

## 4. AWS S3

The S3 source contains application events and courier GPS data.

- **Bucket:** `cde-capstone-project`
- **Prefix:** `cdebite/`
- **Region:** `eu-central-1`
- **File format:** Parquet
- **Compression:** Snappy
- **Partition structure:** `year=YYYY/month=MM/day=DD/`
- **Data period:** 1–31 October 2026
- **Profiling tools:** Python, Boto3, PyArrow and Pandas

### Available Datasets

| Dataset | Files | Record count | Size | Description |
|---|---:|---:|---:|---|
| app_events | 31 | 77,490 | 6.42 MiB | Customer interactions with the application |
| driver_gps_pings | 31 | 80,073 | 7.13 MiB | Courier location and movement during deliveries |
| **Total** | **62** | **157,563** | **13.55 MiB** | |

### Profiling Findings

**Application Events**

- All event identifiers are unique.
- There are 15,500 distinct application sessions.
- Five sessions do not contain all five expected event types.
- All observed sessions contain an order placement event.
- Some columns contain null values depending on the event type.
- Promotional codes have inconsistent capitalisation.
- The `event_properties` column contains JSON data.

Since all observed sessions contain an order placement event, the available data is insufficient to measure overall customer abandonment.

**Courier GPS Data**

- There are 79,241 distinct ping identifiers out of 80,073 records.
- A total of 832 ping identifiers occur twice.
- The repeated records differ only in their `received_at` timestamps.
- No missing values were identified.
- Eleven records have a heading value of 360 degrees.

Both S3 datasets have complete daily partitions for October 2026, with no empty files or observed schema inconsistencies.

## 5. Google Sheets

Google Sheets contains additional commercial and operational data that is not available in the transactional database.

I downloaded copies of the four spreadsheets and used Python and Pandas to profile their contents.

### Available Datasets

| Dataset | Record count | Candidate primary key | Description |
|---|---:|---|---|
| support_refunds_disputes | 662 | ticket_id | Customer complaints and refund requests |
| restaurant_commission_contracts | 240 | contract_id | Restaurant commission rates and contract periods |
| marketing_campaigns_promos | 5 | campaign_promo_id | Marketing campaigns and promotional discounts |
| courier_shifts_incentives | 3,472 | shift_id | Courier working hours, hourly rates and delivery incentives |
| **Total** | **4,379** | | |

### Profiling Findings

- No missing values or exact duplicate records were identified across the four spreadsheets.
- All candidate primary keys are unique.
- Support refunds contain 336 approved and 326 pending records.
- Each restaurant has two contract records with different effective periods.
- Commission rates changed for 75 restaurants.
- Marketing promotions include percentage and fixed-amount discounts.
- Promotional codes have inconsistent capitalisation.
- Some courier shifts extend beyond midnight.

## 6. Cross-Source Relationships

After profiling the individual sources, I used Python and Pandas to check whether identifiers from the S3 and Google Sheets datasets exist in their corresponding reference datasets.

Null identifiers were excluded from the relationship checks.

| Source dataset | Reference dataset | Join column | Records checked | Unmatched |
|---|---|---|---:|---:|
| app_events | users | user_id | 77,490 | 0 |
| app_events | orders | order_id | 15,500 | 0 |
| app_events | restaurants | restaurant_id | 61,995 | 0 |
| driver_gps_pings | couriers | courier_id | 80,073 | 0 |
| driver_gps_pings | orders | order_id | 80,073 | 0 |
| support_refunds_disputes | orders | order_id | 662 | 220 |
| restaurant_commission_contracts | restaurants | restaurant_id | 240 | 0 |
| courier_shifts_incentives | couriers | courier_id | 3,472 | 0 |
| orders | marketing_campaigns_promos | promo_code | 4,283 | 0* |
| app_events | marketing_campaigns_promos | promo_code | 8,566 | 0* |


### Findings

Nine out of the ten relationships passed after promotional code normalisation.

The support refunds dataset contains 220 order identifiers that could not be matched to the available PostgreSQL orders. This represents 33.23% of the support records.

Before normalising promotional codes, 1,995 order records and 3,990 application event records could not be matched to the marketing campaigns dataset. After normalisation, all non-null promotional codes matched successfully.

The reason for the unmatched support records has not yet been confirmed.

## 7. Data Quality Issues and Proposed Handling

| Issue identified | Proposed handling |
|---|---|
| Repeated GPS identifiers | Remove repeated observations during transformation while preserving raw data |
| Inconsistent promotional codes | Standardise using uppercase and trim |
| Multiple payment attempts | Aggregate payments at order level where required |
| Unmatched support records | Retain and flag for reconciliation |
| Changing restaurant commission rates | Use contract effective dates when joining to orders |
| Incomplete application sessions | Retain and flag incomplete sessions |
| Overnight courier shifts | Calculate shift duration using complete timestamps |
| Approved and pending refunds | Report separately based on refund status |

These issues will be considered during data transformation and modelling.

## 8. Proposed Ingestion Approach

| Source | Ingestion approach |
|---|---|
| PostgreSQL | Initial full load, followed by incremental extraction for suitable tables |
| AWS S3 | File-based incremental ingestion |
| Google Sheets | Full snapshot extraction |

Based on the observed data volume and source structure, Python will be used to ingest data from the three sources into the S3 raw data lake.

## 9. Profiling Evidence

The Python scripts used for source profiling and cross-source validation are available in the `profiling/` directory.

PostgreSQL profiling was carried out using SQL queries.

## 10. Summary

The source profiling exercise identified 12 datasets containing a total of 235,793 records.

The exercise helped me understand the source data, identify relationships between datasets and discover data quality issues that need to be addressed during pipeline development and transformation.