USE ROLE CDEBITE_TERRAFORM_ROLE;
USE DATABASE CDEBITE_DB;
USE SCHEMA RAW;


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.SUPPORT_REFUNDS_DISPUTES (
    ticket_id       VARCHAR,
    order_id        VARCHAR,
    reason          VARCHAR,
    refund_amount   FLOAT,
    status          VARCHAR,
    created_at      TIMESTAMP_NTZ,

    _ingested_at    TIMESTAMP_LTZ,
    _source_file    VARCHAR,
    _batch_id       VARCHAR
);


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.RESTAURANT_COMMISSION_CONTRACTS (
    contract_id      VARCHAR,
    restaurant_id    VARCHAR,
    restaurant_name  VARCHAR,
    commission_pct   FLOAT,
    onboarding_fee   NUMBER(19,0),
    effective_from   TIMESTAMP_NTZ,
    effective_to     TIMESTAMP_NTZ,

    _ingested_at     TIMESTAMP_LTZ,
    _source_file     VARCHAR,
    _batch_id        VARCHAR
);



CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.MARKETING_CAMPAIGNS_PROMOS (
    campaign_promo_id   VARCHAR,
    campaign_name       VARCHAR,
    promo_code          VARCHAR,
    discount_type       VARCHAR,
    discount_value      NUMBER(19,0),
    min_order_subtotal  NUMBER(19,0),
    start_date          TIMESTAMP_NTZ,
    end_date            TIMESTAMP_NTZ,
    target_city         VARCHAR,

    _ingested_at        TIMESTAMP_LTZ,
    _source_file        VARCHAR,
    _batch_id           VARCHAR
);


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.COURIER_SHIFTS_INCENTIVES (
    shift_id              VARCHAR,
    courier_id            VARCHAR,
    city                  VARCHAR,
    vehicle_type          VARCHAR,
    shift_start_ts        TIMESTAMP_NTZ,
    shift_end_ts          TIMESTAMP_NTZ,
    base_hourly_rate      NUMBER(19,0),
    peak_bonus_per_order  FLOAT,

    _ingested_at          TIMESTAMP_LTZ,
    _source_file          VARCHAR,
    _batch_id             VARCHAR
);