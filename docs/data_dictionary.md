# CDEBite Data Dictionary

## 1. Overview

This document describes the 12 source datasets used in the CDEBite data platform, including their columns, data types, keys and descriptions.

**Data sources:** Supabase PostgreSQL, AWS S3 and Google Sheets.

**Key definitions:**

- PK – Primary Key
- FK – Foreign Key
- UK – Unique Key
- CK – Candidate Key
- RK – Reference Key
- — – No key

## 2. Supabase PostgreSQL

**Schema:** = cde_capstone_project

### a. users

Grain: One row per customer.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| user_id | UUID | No | PK | Customer ID |
| full_name | VARCHAR | No | — | Customer name |
| email | VARCHAR | No | UK | Email address |
| phone_number | VARCHAR | Yes | — | Phone number |
| city | VARCHAR | No | — | Customer city |
| signup_at | TIMESTAMPTZ | No | — | Registration timestamp |
| account_status | VARCHAR | No | — | Account status |
| updated_at | TIMESTAMPTZ | No | — | Last update |

### b. restaurants

Grain: One row per restaurant.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| restaurant_id | UUID | No | PK | Restaurant ID |
| restaurant_name | VARCHAR | No | — | Restaurant name |
| cuisine_type | VARCHAR | No | — | Cuisine category |
| city | VARCHAR | No | — | Restaurant city |
| street_address | TEXT | No | — | Street address |
| latitude | NUMERIC | Yes | — | Location latitude |
| longitude | NUMERIC | Yes | — | Location longitude |
| avg_prep_time_mins | INTEGER | Yes | — | Average preparation time |
| is_active | BOOLEAN | No | — | Active status |
| created_at | TIMESTAMPTZ | No | — | Creation timestamp |
| updated_at | TIMESTAMPTZ | No | — | Last update |

### c. couriers

Grain: One row per courier.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| courier_id | UUID | No | PK | Courier ID |
| full_name | VARCHAR | No | — | Courier name |
| phone_number | VARCHAR | Yes | — | Phone number |
| city | VARCHAR | No | — | Courier city |
| vehicle_type | VARCHAR | No | — | Delivery vehicle |
| created_at | TIMESTAMPTZ | No | — | Creation timestamp |

### d. orders

Grain: One row per order.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| order_id | UUID | No | PK | Order ID |
| user_id | UUID | No | FK | Customer ID |
| restaurant_id | UUID | No | FK | Restaurant ID |
| delivery_latitude | NUMERIC | Yes | — | Delivery latitude |
| delivery_longitude | NUMERIC | Yes | — | Delivery longitude |
| courier_id | UUID | Yes | FK | Assigned courier |
| promo_code | VARCHAR | Yes | RK | Promotion code |
| order_status | VARCHAR | No | — | Order status |
| subtotal_amount | NUMERIC | No | — | Order subtotal |
| delivery_fee | NUMERIC | No | — | Delivery charge |
| discount_amount | NUMERIC | No | — | Applied discount |
| total_amount | NUMERIC | No | — | Recorded order total |
| placed_at | TIMESTAMPTZ | No | — | Order placement time |
| preparing_at | TIMESTAMPTZ | Yes | — | Preparation start time |
| picked_up_at | TIMESTAMPTZ | Yes | — | Pickup time |
| delivered_at | TIMESTAMPTZ | Yes | — | Delivery time |
| cancelled_at | TIMESTAMPTZ | Yes | — | Cancellation time |
| updated_at | TIMESTAMPTZ | No | — | Last update |

### e. order_items

Grain: One row per order item.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| order_item_id | UUID | No | PK | Order item ID |
| order_id | UUID | No | FK | Order ID |
| item_name | VARCHAR | No | — | Item name |
| item_category | VARCHAR | Yes | — | Item category |
| quantity | INTEGER | No | — | Quantity purchased |
| unit_price | NUMERIC | No | — | Price per unit |
| line_total | NUMERIC | No | — | Recorded item total |
| created_at | TIMESTAMPTZ | No | — | Creation timestamp |

### f. payments

Grain: One row per payment attempt.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| payment_id | UUID | No | PK | Payment ID |
| order_id | UUID | No | FK | Order ID |
| payment_method | VARCHAR | No | — | Payment method |
| payment_status | VARCHAR | No | — | Payment status |
| amount | NUMERIC | No | — | Payment amount |
| currency | CHARACTER | No | — | Payment currency |
| provider_txn_ref | VARCHAR | Yes | — | Provider reference |
| attempt_number | INTEGER | No | — | Payment attempt number |
| created_at | TIMESTAMPTZ | No | — | Creation timestamp |
| updated_at | TIMESTAMPTZ | No | — | Last update |

## 3. AWS S3

**File format:** Parquet

Both datasets are partitioned by year, month and day in their S3 object paths.

### a. app_events

Grain: One row per application event.

| Column | Data type | Key | Description |
|---|---|---|---|
| event_id | large_string | CK | Event ID |
| session_id | large_string | — | Session ID |
| user_id | large_string | RK | Customer ID |
| order_id | large_string | RK | Order ID |
| restaurant_id | large_string | RK | Restaurant ID |
| event_name | large_string | — | Event type |
| event_timestamp | timestamp[us, UTC] | — | Event time |
| ingested_at | timestamp[us, UTC] | — | Ingestion time |
| promo_code | large_string | RK | Promotion code |
| device_platform | large_string | — | Device platform |
| app_version | large_string | — | Application version |
| city | large_string | — | Event city |
| event_properties | large_string | — | Additional JSON properties |

Missing values were observed in [order_id, restaurant_id and promo_code].

### b. driver_gps_pings

Grain: One row per received GPS observation.

| Column | Data type | Key | Description |
|---|---|---|---|
| ping_id | large_string | CK* | GPS observation ID |
| courier_id | large_string | RK | Courier ID |
| order_id | large_string | RK | Order ID |
| ping_timestamp | timestamp[us, UTC] | — | GPS observation time |
| received_at | timestamp[us, UTC] | — | Received timestamp |
| latitude | double | — | Location latitude |
| longitude | double | — | Location longitude |
| speed_kmh | double | — | Courier speed |
| heading_deg | double | — | Movement direction |
| accuracy_m | double | — | GPS accuracy |
| courier_status | large_string | — | Courier status |
| battery_pct | int64 | — | Battery percentage |

No missing values were observed.

*`ping_id` is a proposed key after deduplication.

## 4. Google Sheets

No missing values were observed in these four datasets.

### a support_refunds_disputes

Grain: One row per support ticket.

| Column | Data type | Key | Description |
|---|---|---|---|
| ticket_id | String | CK | Support ticket ID |
| order_id | String | RK | Order ID |
| reason | String | — | Refund reason |
| refund_amount | Float64 | — | Refund amount |
| status | String | — | Refund status |
| created_at | Datetime | — | Ticket creation time |

### b restaurant_commission_contracts

Grain: One row per restaurant contract version.

| Column | Data type | Key | Description |
|---|---|---|---|
| contract_id | String | CK | Contract ID |
| restaurant_id | String | RK | Restaurant ID |
| restaurant_name | String | — | Restaurant name |
| commission_pct | Float64 | — | Commission percentage |
| onboarding_fee | Int64 | — | Onboarding fee |
| effective_from | Datetime | — | Contract start date |
| effective_to | Datetime | — | Contract end date |

### c marketing_campaigns_promos

Grain: One row per campaign promotion.

| Column | Data type | Key | Description |
|---|---|---|---|
| campaign_promo_id | String | CK | Campaign promotion ID |
| campaign_name | String | — | Campaign name |
| promo_code | String | CK | Promotion code |
| discount_type | String | — | Percentage or fixed discount |
| discount_value | Int64 | — | Discount value |
| min_order_subtotal | Int64 | — | Minimum order subtotal |
| start_date | Datetime | — | Promotion start date |
| end_date | Datetime | — | Promotion end date |
| target_city | String | — | Eligible cities |

### d courier_shifts_incentives

Grain: One row per courier shift.

| Column | Data type | Key | Description |
|---|---|---|---|
| shift_id | String | CK | Shift ID |
| courier_id | String | RK | Courier ID |
| city | String | — | Shift city |
| vehicle_type | String | — | Delivery vehicle |
| shift_start_ts | Datetime | — | Shift start time |
| shift_end_ts | Datetime | — | Shift end time |
| base_hourly_rate | Int64 | — | Hourly payment rate |
| peak_bonus_per_order | Float64 | — | Peak-period order bonus |

## 5. Data Relationships

| Reference field | Related dataset |
|---|---|
| user_id | users |
| restaurant_id | restaurants |
| courier_id | couriers |
| order_id | orders |
| promo_code | marketing_campaigns_promos |


## 6. Data Quality and Considerations

- 832 GPS identifiers occur twice in the source data.
- 220 support ticket order IDs do not match available orders.
- Orders can have multiple payment attempts.
- Restaurant commission rates depend on contract effective dates.
- Promotion codes require consistent capitalisation before joining.
- Courier shifts may extend beyond midnight.
- S3 timestamps use UTC, while spreadsheet timestamps have no explicit timezone.
- Spreadsheet monetary currencies require confirmation.
- Source data types may be standardised during transformations.
