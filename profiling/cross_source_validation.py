
from pathlib import Path

import pandas as pd

from postgres_connection import get_postgres_connection
from s3_dataset_profiling import get_s3_client
from s3_quality_profiling import load_dataset


SAMPLES_DIR = Path(__file__).parent / "samples"


def load_postgres_keys():
    queries = {
        "users": """
            SELECT user_id
            FROM cde_capstone_project.users
        """,
        "restaurants": """
            SELECT restaurant_id
            FROM cde_capstone_project.restaurants
        """,
        "couriers": """
            SELECT courier_id
            FROM cde_capstone_project.couriers
        """,
        "orders": """
            SELECT order_id, promo_code
            FROM cde_capstone_project.orders
        """,
    }

    datasets = {}

    with get_postgres_connection() as connection:
        with connection.cursor() as cursor:
            for name, query in queries.items():
                cursor.execute(query)

                datasets[name] = pd.DataFrame(
                    cursor.fetchall(),
                    columns=[
                        column.name
                        for column in cursor.description
                    ],
                )

    return datasets


def validate_relationship(
    source_name,
    source_keys,
    target_name,
    target_keys,
    normalize=False,
):
    source = source_keys.dropna().astype(str)
    target = target_keys.dropna().astype(str)

    if normalize:
        source = source.str.strip().str.upper()
        target = target.str.strip().str.upper()

    matched = source.isin(target)
    unmatched = source[~matched]

    print(f"\n{source_name} -> {target_name}")
    print(f"Total source rows: {len(source_keys):,}")
    print(f"Null keys excluded: {source_keys.isna().sum():,}")
    print(f"Non-null keys checked: {len(source):,}")
    print(f"Matched rows: {matched.sum():,}")
    print(f"Unmatched rows: {len(unmatched):,}")
    print(f"Distinct unmatched keys: {unmatched.nunique():,}")
    print(f"Distinct matched keys: {source[matched].nunique():,}")
    print(f"Distinct reference keys: {target.nunique():,}")

    if source.empty or target.empty:
        print("Status: REVIEW - empty key set")
    elif unmatched.empty:
        print("Status: PASSED")
    else:
        print("Status: REVIEW REQUIRED")


def main():
    postgres = load_postgres_keys()

    s3_client = get_s3_client()

    app_events = load_dataset(s3_client, "app_events")
    gps_pings = load_dataset(s3_client, "driver_gps_pings")

    refunds = pd.read_excel(
        SAMPLES_DIR / "Copy of support_refunds_disputes.xlsx"
    )

    contracts = pd.read_excel(
        SAMPLES_DIR / "Copy of restuarant_commission_contracts.xlsx"
    )

    shifts = pd.read_excel(
        SAMPLES_DIR / "Copy of courier_shifts_incentives.xlsx"
    )

    campaigns = pd.read_excel(
        SAMPLES_DIR / "Copy of marketing_campaigns_promos.xlsx"
    )

    print("=" * 70)
    print("CDEBITE CROSS-SOURCE RELATIONSHIP VALIDATION")
    print("=" * 70)

    validate_relationship(
        "app_events.user_id",
        app_events["user_id"],
        "users.user_id",
        postgres["users"]["user_id"],
    )

    validate_relationship(
        "app_events.order_id",
        app_events["order_id"],
        "orders.order_id",
        postgres["orders"]["order_id"],
    )

    validate_relationship(
        "app_events.restaurant_id",
        app_events["restaurant_id"],
        "restaurants.restaurant_id",
        postgres["restaurants"]["restaurant_id"],
    )

    validate_relationship(
        "driver_gps_pings.courier_id",
        gps_pings["courier_id"],
        "couriers.courier_id",
        postgres["couriers"]["courier_id"],
    )

    validate_relationship(
        "driver_gps_pings.order_id",
        gps_pings["order_id"],
        "orders.order_id",
        postgres["orders"]["order_id"],
    )

    validate_relationship(
        "support_refunds_disputes.order_id",
        refunds["order_id"],
        "orders.order_id",
        postgres["orders"]["order_id"],
    )

    validate_relationship(
        "restaurant_commission_contracts.restaurant_id",
        contracts["restaurant_id"],
        "restaurants.restaurant_id",
        postgres["restaurants"]["restaurant_id"],
    )

    validate_relationship(
        "courier_shifts_incentives.courier_id",
        shifts["courier_id"],
        "couriers.courier_id",
        postgres["couriers"]["courier_id"],
    )

    print("\n" + "=" * 70)
    print("PROMOTIONAL CODE VALIDATION")
    print("=" * 70)

    for normalize in [False, True]:
        print(f"\nNormalize promotional codes: {normalize}")

        validate_relationship(
            "orders.promo_code",
            postgres["orders"]["promo_code"],
            "campaigns.promo_code",
            campaigns["promo_code"],
            normalize=normalize,
        )

        validate_relationship(
            "app_events.promo_code",
            app_events["promo_code"],
            "campaigns.promo_code",
            campaigns["promo_code"],
            normalize=normalize,
        )


if __name__ == "__main__":
    main()
