USE ROLE CDEBITE_INGESTION_ROLE;
USE WAREHOUSE CDEBITE_WH;
USE DATABASE CDEBITE_DB;
USE SCHEMA RAW;

WITH reconciliation AS (

    SELECT
        'USERS' AS TABLE_NAME,
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/postgres/users/full/batch_date=2026-12-15/
        ) AS SOURCE_COUNT,
        (SELECT COUNT(*) FROM USERS) AS TARGET_COUNT

    UNION ALL

    SELECT
        'RESTAURANTS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/postgres/restaurants/full/batch_date=2026-12-15/
        ),
        (SELECT COUNT(*) FROM RESTAURANTS)

    UNION ALL

    SELECT
        'COURIERS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/postgres/couriers/full/batch_date=2026-12-15/
        ),
        (SELECT COUNT(*) FROM COURIERS)

    UNION ALL

    SELECT
        'ORDERS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/postgres/orders/full/batch_date=2026-12-15/
        ),
        (SELECT COUNT(*) FROM ORDERS)

    UNION ALL

    SELECT
        'ORDER_ITEMS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/postgres/order_items/full/batch_date=2026-12-15/
        ),
        (SELECT COUNT(*) FROM ORDER_ITEMS)

    UNION ALL

    SELECT
        'PAYMENTS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/postgres/payments/full/batch_date=2026-12-15/
        ),
        (SELECT COUNT(*) FROM PAYMENTS)

    UNION ALL

    SELECT
        'MARKETING_CAMPAIGNS_PROMOS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/google_sheets/marketing_campaigns_promos/full/batch_date=2026-12-16/
        ),
        (SELECT COUNT(*) FROM MARKETING_CAMPAIGNS_PROMOS)

    UNION ALL

    SELECT
        'RESTAURANT_COMMISSION_CONTRACTS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/google_sheets/restaurant_commission_contracts/full/batch_date=2026-12-16/
        ),
        (SELECT COUNT(*) FROM RESTAURANT_COMMISSION_CONTRACTS)

    UNION ALL

    SELECT
        'COURIER_SHIFTS_INCENTIVES',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/google_sheets/courier_shifts_incentives/full/batch_date=2026-12-16/
        ),
        (SELECT COUNT(*) FROM COURIER_SHIFTS_INCENTIVES)

    UNION ALL

    SELECT
        'SUPPORT_REFUNDS_DISPUTES',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/google_sheets/support_refunds_disputes/full/batch_date=2026-12-16/
        ),
        (SELECT COUNT(*) FROM SUPPORT_REFUNDS_DISPUTES)

    UNION ALL

    SELECT
        'APP_EVENTS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/s3/app_events/year=2026/month=10/
        ),
        (SELECT COUNT(*) FROM APP_EVENTS)

    UNION ALL

    SELECT
        'DRIVER_GPS_PINGS',
        (SELECT COUNT(*) FROM
            @CDEBITE_RAW_STAGE/s3/driver_gps_pings/year=2026/month=10/
        ),
        (SELECT COUNT(*) FROM DRIVER_GPS_PINGS)
)

SELECT
    TABLE_NAME,
    SOURCE_COUNT,
    TARGET_COUNT,
    SOURCE_COUNT - TARGET_COUNT AS DIFFERENCE,
    CASE
        WHEN SOURCE_COUNT = TARGET_COUNT
            AND SOURCE_COUNT > 0 THEN 'PASS'
        ELSE 'FAIL'
    END AS VALIDATION_STATUS
FROM reconciliation
ORDER BY TABLE_NAME;