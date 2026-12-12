# CDEBite Data Dictionary

**Date:** 12 December 2026

## 1. Introduction

Following the source profiling exercise, I prepared this data dictionary to document the columns, data types, keys and meaning of each field across the three source systems.

The document covers 12 datasets from Supabase PostgreSQL, AWS S3 and Google Sheets.

### Key Definitions

- **PK:** Primary key defined in the source database.
- **FK:** Foreign key defined in the source database.
- **UK:** Unique key.
- **CK:** Candidate key identified during profiling.
- **RK:** Reference key used to relate datasets across sources.
- **—:** No key identified.

For PostgreSQL, nullability is based on the database schema. For S3 and Google Sheets, missing values and candidate keys are based on the profiling results.

## 2. Supabase PostgreSQL

**Schema:** `cde_capstone_project`

### 2.1 users

Contains information about registered customers.

**Grain:** One row per user.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| user_id | UUID | No | PK | Unique identifier for each user |
| full_name | VARCHAR | No | — | Full name of the user |
| email | VARCHAR | No | UK | User's email address |
| phone_number | VARCHAR | Yes | — | User's phone number |
| city | VARCHAR | No | — | City associated with the user |
| signup_at | TIMESTAMPTZ | No | — | Date and time the user registered |
| account_status | VARCHAR | No | — | Current status of the user account |
| updated_at | TIMESTAMPTZ | No | — | Date and time the record was last updated |

### 2.2 restaurants

Contains information about restaurants operating on the platform.

**Grain:** One row per restaurant.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| restaurant_id | UUID | No | PK | Unique identifier for each restaurant |
| restaurant_name | VARCHAR | No | — | Name of the restaurant |
| cuisine_type | VARCHAR | No | — | Type of cuisine offered |
| city | VARCHAR | No | — | City where the restaurant operates |
| street_address | TEXT | No | — | Restaurant street address |
| latitude | NUMERIC | Yes | — | Latitude of the restaurant |
| longitude | NUMERIC | Yes | — | Longitude of the restaurant |
| avg_prep_time_mins | INTEGER | Yes | — | Average food preparation time in minutes |
| is_active | BOOLEAN | No | — | Indicates whether the restaurant is active |
| created_at | TIMESTAMPTZ | No | — | Date and time the record was created |
| updated_at | TIMESTAMPTZ | No | — | Date and time the record was last updated |

### 2.3 couriers

Contains information about couriers responsible for delivering orders.

**Grain:** One row per courier.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| courier_id | UUID | No | PK | Unique identifier for each courier |
| full_name | VARCHAR | No | — | Full name of the courier |
| phone_number | VARCHAR | Yes | — | Courier's phone number |
| city | VARCHAR | No | — | City associated with the courier |
| vehicle_type | VARCHAR | No | — | Type of vehicle used for deliveries |
| created_at | TIMESTAMPTZ | No | — | Date and time the record was created |

### 2.4 orders

Contains customer orders, order amounts and timestamps associated with the order lifecycle.

**Grain:** One row per order.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| order_id | UUID | No | PK | Unique identifier for each order |
| user_id | UUID | No | FK | Customer who placed the order |
| restaurant_id | UUID | No | FK | Restaurant fulfilling the order |
| delivery_latitude | NUMERIC | Yes | — | Latitude of the delivery location |
| delivery_longitude | NUMERIC | Yes | — | Longitude of the delivery location |
| courier_id | UUID | Yes | FK | Courier assigned to the order |
| promo_code | VARCHAR | Yes | RK | Promotional code associated with the order |
| order_status | VARCHAR | No | — | Current status of the order |
| subtotal_amount | NUMERIC | No | — | Order amount before delivery fees and discounts |
| delivery_fee | NUMERIC | No | — | Delivery charge associated with the order |
| discount_amount | NUMERIC | No | — | Discount applied to the order |
| total_amount | NUMERIC | No | — | Recorded total order amount |
| placed_at | TIMESTAMPTZ | No | — | Date and time the order was placed |
| preparing_at | TIMESTAMPTZ | Yes | — | Date and time food preparation started |
| picked_up_at | TIMESTAMPTZ | Yes | — | Date and time the order was picked up |
| delivered_at | TIMESTAMPTZ | Yes | — | Date and time the order was delivered |
| cancelled_at | TIMESTAMPTZ | Yes | — | Date and time the order was cancelled |
| updated_at | TIMESTAMPTZ | No | — | Date and time the record was last updated |

**Relationships:**

- `user_id` references `users.user_id`.
- `restaurant_id` references `restaurants.restaurant_id`.
- `courier_id` references `couriers.courier_id`.
- `promo_code` relates to `marketing_campaigns_promos.promo_code` after normalisation.

**Observed order statuses:** placed, preparing, picked_up, delivered and cancelled.

### 2.5 order_items

Contains the individual items purchased within each order.

**Grain:** One row per order item.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| order_item_id | UUID | No | PK | Unique identifier for each order item |
| order_id | UUID | No | FK | Order associated with the item |
| item_name | VARCHAR | No | — | Name of the purchased item |
| item_category | VARCHAR | Yes | — | Category of the purchased item |
| quantity | INTEGER | No | — | Number of units purchased |
| unit_price | NUMERIC | No | — | Price per unit |
| line_total | NUMERIC | No | — | Recorded total amount for the order item |
| created_at | TIMESTAMPTZ | No | — | Date and time the record was created |

**Relationship:** `order_id` references `orders.order_id`.

### 2.6 payments

Contains payment attempts associated with customer orders.

**Grain:** One row per payment attempt.

| Column | Data type | Nullable | Key | Description |
|---|---|---|---|---|
| payment_id | UUID | No | PK | Unique identifier for each payment attempt |
| order_id | UUID | No | FK | Order associated with the payment |
| payment_method | VARCHAR | No | — | Method used to make the payment |
| payment_status | VARCHAR | No | — | Status of the payment attempt |
| amount | NUMERIC | No | — | Amount associated with the payment attempt |
| currency | CHARACTER | No | — | Currency of the payment |
| provider_txn_ref | VARCHAR | Yes | — | Transaction reference from the payment provider |
| attempt_number | INTEGER | No | — | Sequence number of the payment attempt |
| created_at | TIMESTAMPTZ | No | — | Date and time the payment record was created |
| updated_at | TIMESTAMPTZ | No | — | Date and time the payment record was last updated |

**Relationship:** `order_id` references `orders.order_id`.

**Observed payment statuses:** succeeded and failed.

An order can have more than one payment attempt.

## 3. AWS S3

**Source bucket:** `cde-capstone-project`

**File format:** Parquet

The data types documented below are based on the Parquet schemas inspected using PyArrow. The missing values column describes what was observed during profiling, not an enforced constraint.

### 3.1 app_events

Contains customer interactions with the application.

**Grain:** One row per recorded application event.

| Column | Data type | Missing values observed | Key | Description |
|---|---|---|---|---|
| event_id | large_string | No | CK | Unique identifier for each application event |
| session_id | large_string | No | — | Identifier grouping events within a session |
| user_id | large_string | No | RK | User associated with the event |
| order_id | large_string | Yes | RK | Order associated with the event, where applicable |
| restaurant_id | large_string | Yes | RK | Restaurant associated with the event |
| event_name | large_string | No | — | Type of application event |
| event_timestamp | timestamp[us, UTC] | No | — | Date and time the event occurred |
| ingested_at | timestamp[us, UTC] | No | — | Recorded date and time the event was ingested |
| promo_code | large_string | Yes | RK | Promotional code associated with the event |
| device_platform | large_string | No | — | Platform used to access the application |
| app_version | large_string | No | — | Version of the application |
| city | large_string | No | — | City associated with the event |
| event_properties | large_string | No | — | Additional event information stored as JSON text |

**Observed event types:**

- app_opened
- restaurant_viewed
- item_added
- checkout_started
- order_placed

**Relationships:**

- `user_id` relates to `users.user_id`.
- `order_id` relates to `orders.order_id`.
- `restaurant_id` relates to `restaurants.restaurant_id`.
- `promo_code` relates to `marketing_campaigns_promos.promo_code` after normalisation.

The event_properties field contains JSON objects with fields including cart_value and item_count.

### 3.2 driver_gps_pings

Contains location and movement information recorded during courier deliveries.

**Grain:** One row per received GPS observation.

| Column | Data type | Missing values observed | Key | Description |
|---|---|---|---|---|
| ping_id | large_string | No | CK* | Identifier for each GPS observation |
| courier_id | large_string | No | RK | Courier associated with the GPS observation |
| order_id | large_string | No | RK | Order associated with the GPS observation |
| ping_timestamp | timestamp[us, UTC] | No | — | Date and time the GPS observation was recorded |
| received_at | timestamp[us, UTC] | No | — | Date and time the GPS observation was received |
| latitude | double | No | — | Latitude of the courier's location |
| longitude | double | No | — | Longitude of the courier's location |
| speed_kmh | double | No | — | Recorded courier speed in kilometres per hour |
| heading_deg | double | No | — | Direction of movement in degrees |
| accuracy_m | double | No | — | Reported GPS accuracy in metres |
| courier_status | large_string | No | — | Courier status at the time of the observation |
| battery_pct | int64 | No | — | Recorded device battery percentage |

**Relationships:**

- `courier_id` relates to `couriers.courier_id`.
- `order_id` relates to `orders.order_id`.

**Observed courier statuses:** delivering and delivered.

*The ping_id column is a proposed key after deduplication. It is not unique in the raw source data because 832 identifiers occur twice.*

### 3.3 S3 Partition Information

Both Parquet datasets are organised using the following partition fields:

| Partition field | Description |
|---|---|
| year | Year associated with the source partition |
| month | Month associated with the source partition |
| day | Day associated with the source partition |

These fields are available in the S3 object paths and are not stored as columns within the individual Parquet files.

## 4. Google Sheets

The following data types were observed when reading the downloaded spreadsheet copies using Pandas.

The spreadsheet datasets do not have database-enforced primary or foreign key constraints. Candidate and reference keys were identified during profiling and cross-source validation.

### 4.1 support_refunds_disputes

Contains customer support tickets and refund requests.

**Grain:** One row per support ticket.

| Column | Observed data type | Missing values observed | Key | Description |
|---|---|---|---|---|
| ticket_id | String | No | CK | Unique identifier for each support ticket |
| order_id | String | No | RK | Order associated with the support ticket |
| reason | String | No | — | Reason for the complaint or refund request |
| refund_amount | Float64 | No | — | Refund amount recorded against the ticket |
| status | String | No | — | Current status of the refund request |
| created_at | Datetime | No | — | Date and time the support ticket was created |

**Observed reasons:** cold_food, wrong_order, missing_item and late_delivery.

**Observed statuses:** approved and pending.

**Relationship:** `order_id` relates to `orders.order_id`.

During cross-source validation, 220 support ticket order identifiers could not be matched to the available orders.

### 4.2 restaurant_commission_contracts

Contains historical commission agreements between CDEBite and its restaurants.

**Grain:** One row per restaurant contract version.

| Column | Observed data type | Missing values observed | Key | Description |
|---|---|---|---|---|
| contract_id | String | No | CK | Unique identifier for each contract record |
| restaurant_id | String | No | RK | Restaurant associated with the contract |
| restaurant_name | String | No | — | Name of the restaurant |
| commission_pct | Float64 | No | — | Commission rate expressed as a percentage |
| onboarding_fee | Int64 | No | — | Onboarding fee recorded in the contract |
| effective_from | Datetime | No | — | Date the contract becomes effective |
| effective_to | Datetime | No | — | Date the contract ceases to be effective |

**Relationship:** `restaurant_id` relates to `restaurants.restaurant_id`.

Each restaurant has two contract versions. The applicable commission rate depends on the relevant contract period.

### 4.3 marketing_campaigns_promos

Contains marketing campaigns and promotional discount information.

**Grain:** One row per campaign promotion.

| Column | Observed data type | Missing values observed | Key | Description |
|---|---|---|---|---|
| campaign_promo_id | String | No | CK | Unique identifier for each campaign promotion |
| campaign_name | String | No | — | Name of the marketing campaign |
| promo_code | String | No | CK | Promotional code associated with the campaign |
| discount_type | String | No | — | Type of discount offered |
| discount_value | Int64 | No | — | Discount value based on the discount type |
| min_order_subtotal | Int64 | No | — | Minimum order subtotal required for the promotion |
| start_date | Datetime | No | — | Start date of the promotion |
| end_date | Datetime | No | — | End date of the promotion |
| target_city | String | No | — | City or group of cities eligible for the promotion |

**Observed discount types:** percentage and fixed_amount.

The discount_value field represents either a percentage or a fixed monetary amount, depending on the discount_type.

The promo_code column is used to relate campaign records to orders and application events. Its values require consistent capitalisation before joining.

### 4.4 courier_shifts_incentives

Contains courier working hours, hourly rates and delivery incentives.

**Grain:** One row per courier shift.

| Column | Observed data type | Missing values observed | Key | Description |
|---|---|---|---|---|
| shift_id | String | No | CK | Unique identifier for each courier shift |
| courier_id | String | No | RK | Courier assigned to the shift |
| city | String | No | — | City associated with the shift |
| vehicle_type | String | No | — | Vehicle type associated with the courier shift |
| shift_start_ts | Datetime | No | — | Date and time the shift started |
| shift_end_ts | Datetime | No | — | Date and time the shift ended |
| base_hourly_rate | Int64 | No | — | Base payment rate per working hour |
| peak_bonus_per_order | Float64 | No | — | Bonus amount per qualifying peak-period order |

**Relationship:** `courier_id` relates to `couriers.courier_id`.

Some shifts extend beyond midnight. Shift duration should therefore be calculated using both the date and time.

## 5. General Notes

- PostgreSQL primary and foreign keys are based on the constraints identified during source profiling.
- Candidate and reference keys in S3 and Google Sheets are based on observed data and cross-source validation.
- PostgreSQL timestamps use TIMESTAMPTZ, while S3 event timestamps are stored in UTC.
- Spreadsheet timestamps do not explicitly identify their timezone.
- Spreadsheet fields representing contract and campaign dates will be treated as dates during transformation.
- The currency of spreadsheet monetary values requires confirmation.
- Customer names, email addresses, phone numbers and location information should be handled as sensitive data.
- The documented data types represent the source structures and may be standardised when loading and transforming the data in Snowflake.