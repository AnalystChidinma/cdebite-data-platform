USE ROLE CDEBITE_TERRAFORM_ROLE;
USE DATABASE CDEBITE_DB;
USE SCHEMA RAW;


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.APP_EVENTS (
    event_id         VARCHAR,
    session_id       VARCHAR,
    user_id          VARCHAR,
    order_id         VARCHAR,
    restaurant_id    VARCHAR,
    event_name       VARCHAR,
    event_timestamp  TIMESTAMP_TZ,
    ingested_at      TIMESTAMP_TZ,
    promo_code       VARCHAR,
    device_platform  VARCHAR,
    app_version      VARCHAR,
    city             VARCHAR,
    event_properties VARCHAR,

    _ingested_at     TIMESTAMP_LTZ,
    _source_file     VARCHAR,
    _batch_id        VARCHAR
);


CREATE TABLE IF NOT EXISTS CDEBITE_DB.RAW.DRIVER_GPS_PINGS (
    ping_id         VARCHAR,
    courier_id      VARCHAR,
    order_id        VARCHAR,
    ping_timestamp  TIMESTAMP_TZ,
    received_at     TIMESTAMP_TZ,
    latitude        FLOAT,
    longitude       FLOAT,
    speed_kmh       FLOAT,
    heading_deg     FLOAT,
    accuracy_m      FLOAT,
    courier_status  VARCHAR,
    battery_pct     NUMBER(19,0),

    _ingested_at    TIMESTAMP_LTZ,
    _source_file    VARCHAR,
    _batch_id       VARCHAR
);