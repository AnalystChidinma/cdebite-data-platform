USE ROLE CDEBITE_TERRAFORM_ROLE;
USE DATABASE CDEBITE_DB;
USE SCHEMA RAW;


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.USERS (
    user_id         VARCHAR(36) NOT NULL,
    full_name       VARCHAR NOT NULL,
    email           VARCHAR NOT NULL,
    phone_number    VARCHAR,
    city            VARCHAR NOT NULL,
    signup_at       TIMESTAMP_TZ NOT NULL,
    account_status  VARCHAR NOT NULL,
    updated_at      TIMESTAMP_TZ NOT NULL,

    _ingested_at    TIMESTAMP_LTZ,
    _source_file    VARCHAR,
    _batch_id       VARCHAR
)
;



CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.RESTAURANTS (
    restaurant_id       VARCHAR(36) NOT NULL,
    restaurant_name     VARCHAR NOT NULL,
    cuisine_type        VARCHAR NOT NULL,
    city                VARCHAR NOT NULL,
    street_address      VARCHAR NOT NULL,
    latitude            NUMBER(9,6),
    longitude           NUMBER(9,6),
    avg_prep_time_mins  NUMBER(10,0),
    is_active           BOOLEAN NOT NULL,
    created_at          TIMESTAMP_TZ NOT NULL,
    updated_at          TIMESTAMP_TZ NOT NULL,

    _ingested_at        TIMESTAMP_LTZ,
    _source_file        VARCHAR,
    _batch_id           VARCHAR
);



CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.COURIERS (
    courier_id      VARCHAR(36) NOT NULL,
    full_name       VARCHAR NOT NULL,
    phone_number    VARCHAR,
    city            VARCHAR NOT NULL,
    vehicle_type    VARCHAR NOT NULL,
    created_at      TIMESTAMP_TZ NOT NULL,

    _ingested_at    TIMESTAMP_LTZ,
    _source_file    VARCHAR,
    _batch_id       VARCHAR
);


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.ORDERS (
    order_id            VARCHAR(36) NOT NULL,
    user_id             VARCHAR(36) NOT NULL,
    restaurant_id       VARCHAR(36) NOT NULL,
    delivery_latitude   NUMBER(9,6),
    delivery_longitude  NUMBER(9,6),
    courier_id          VARCHAR(36),
    promo_code          VARCHAR,
    order_status        VARCHAR NOT NULL,
    subtotal_amount     NUMBER(10,2) NOT NULL,
    delivery_fee        NUMBER(10,2) NOT NULL,
    discount_amount     NUMBER(10,2) NOT NULL,
    total_amount        NUMBER(10,2) NOT NULL,
    placed_at           TIMESTAMP_TZ NOT NULL,
    preparing_at        TIMESTAMP_TZ,
    picked_up_at        TIMESTAMP_TZ,
    delivered_at        TIMESTAMP_TZ,
    cancelled_at        TIMESTAMP_TZ,
    updated_at          TIMESTAMP_TZ NOT NULL,

    _ingested_at        TIMESTAMP_LTZ,
    _source_file        VARCHAR,
    _batch_id           VARCHAR
);


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.ORDER_ITEMS (
    order_item_id   VARCHAR(36) NOT NULL,
    order_id        VARCHAR(36) NOT NULL,
    item_name       VARCHAR NOT NULL,
    item_category   VARCHAR,
    quantity        NUMBER(10,0) NOT NULL,
    unit_price      NUMBER(10,2) NOT NULL,
    line_total      NUMBER(10,2) NOT NULL,
    created_at      TIMESTAMP_TZ NOT NULL,

    _ingested_at    TIMESTAMP_LTZ,
    _source_file    VARCHAR,
    _batch_id       VARCHAR
);


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.PAYMENTS (
    payment_id        VARCHAR(36) NOT NULL,
    order_id          VARCHAR(36) NOT NULL,
    payment_method    VARCHAR NOT NULL,
    payment_status    VARCHAR NOT NULL,
    amount            NUMBER(10,2) NOT NULL,
    currency          VARCHAR NOT NULL,
    provider_txn_ref  VARCHAR,
    attempt_number    NUMBER(10,0) NOT NULL,
    created_at        TIMESTAMP_TZ NOT NULL,
    updated_at        TIMESTAMP_TZ NOT NULL,

    _ingested_at      TIMESTAMP_LTZ,
    _source_file      VARCHAR,
    _batch_id         VARCHAR
);