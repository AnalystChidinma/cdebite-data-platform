
import json
from collections import Counter

import pandas as pd

from s3_dataset_profiling import get_s3_client
from s3_quality_profiling import load_dataset


# 1. Investigate conflicting GPS identifiers
def investigate_gps_duplicates(df):

    print("\nGPS DUPLICATE INVESTIGATION")
    print("-" * 70)

    duplicates = df[
        df.duplicated(
            subset=["ping_id"],
            keep=False,
        )
    ].copy()

    business_columns = [
        col for col in df.columns
        if col not in [
            "ping_id",
            "_source_file",
            "_partition_date",
        ]
    ]

    differences = (
        duplicates.groupby("ping_id")[business_columns]
        .nunique(dropna=False)
    )

    conflict_summary = (
        differences.gt(1)
        .sum()
        .sort_values(ascending=False)
    )

    print("\nConflicting IDs by column:")
    print(conflict_summary.to_string())

    print("\nRepeated IDs by occurrence count:")

    print(
        duplicates.groupby("ping_id")
        .size()
        .value_counts()
        .sort_index()
        .to_string()
    )

    same_timestamp = (
        differences["ping_timestamp"] == 1
    ).sum()

    different_received_at = (
        differences["received_at"] > 1
    ).sum()

    print(
        f"\nRepeated IDs with identical ping timestamp: "
        f"{same_timestamp:,}"
    )

    print(
        f"Repeated IDs with different received_at: "
        f"{different_received_at:,}"
    )

    cross_partition = (
        duplicates.groupby("ping_id")["_partition_date"]
        .nunique()
        .gt(1)
        .sum()
    )

    print(
        f"Repeated IDs across multiple partitions: "
        f"{cross_partition:,}"
    )


# 2. Investigate conditional null values
def investigate_event_nulls(df):

    print("\nCONDITIONAL NULL ANALYSIS")
    print("-" * 70)

    columns = [
        "order_id",
        "restaurant_id",
        "promo_code",
    ]

    null_summary = (
        df.groupby("event_name")[columns]
        .agg(lambda col: col.isna().sum())
    )

    null_summary.insert(
        0,
        "total_events",
        df.groupby("event_name").size(),
    )

    print(null_summary.to_string())


# 3. Investigate session completeness
def investigate_sessions(df):

    print("\nSESSION COMPLETENESS ANALYSIS")
    print("-" * 70)

    expected_events = [
        "app_opened",
        "restaurant_viewed",
        "item_added",
        "checkout_started",
        "order_placed",
    ]

    session_events = pd.crosstab(
        df["session_id"],
        df["event_name"],
    ).reindex(
        columns=expected_events,
        fill_value=0,
    )

    print(f"Total sessions: {len(session_events):,}")

    print("\nSessions containing each event:")

    print(
        session_events.gt(0)
        .sum()
        .to_string()
    )

    print("\nSessions missing each event:")

    print(
        session_events.eq(0)
        .sum()
        .to_string()
    )

    print("\nSessions containing repeated event types:")

    print(
        session_events.gt(1)
        .sum()
        .to_string()
    )

    complete_sessions = (
        session_events.gt(0)
        .all(axis=1)
        .sum()
    )

    print(
        f"\nSessions containing all five event types: "
        f"{complete_sessions:,}"
    )

    print("\nEvent count per session:")

    print(
        session_events.sum(axis=1)
        .value_counts()
        .sort_index()
        .to_string()
    )


# 4. Investigate JSON event properties
def investigate_event_properties(df):

    print("\nEVENT PROPERTIES JSON ANALYSIS")
    print("-" * 70)

    valid_json = 0
    invalid_json = 0
    missing_json = 0

    json_types = Counter()
    property_keys = Counter()

    for value in df["event_properties"]:

        if pd.isna(value):
            missing_json += 1
            continue

        try:
            parsed = json.loads(value)

            valid_json += 1

            json_types[type(parsed).__name__] += 1

            if isinstance(parsed, dict):
                property_keys.update(parsed.keys())

        except (json.JSONDecodeError, TypeError):
            invalid_json += 1

    print(f"Valid JSON records: {valid_json:,}")
    print(f"Invalid JSON records: {invalid_json:,}")
    print(f"Missing JSON records: {missing_json:,}")

    print("\nJSON value types:")

    for name, count in json_types.most_common():
        print(f"{name}: {count:,}")

    print("\nTop-level JSON property keys:")

    for key, count in property_keys.most_common():
        print(f"{key}: {count:,}")


# 5. Investigate GPS numerical attributes
def investigate_gps_values(df):

    print("\nGPS NUMERICAL VALIDATION")
    print("-" * 70)

    columns = [
        "latitude",
        "longitude",
        "speed_kmh",
        "heading_deg",
        "accuracy_m",
        "battery_pct",
    ]

    print("\nNumerical statistics:")

    print(
        df[columns]
        .describe()
        .round(4)
        .to_string()
    )

    checks = {
        "Invalid latitude": (
            ~df["latitude"].between(-90, 90)
        ),

        "Invalid longitude": (
            ~df["longitude"].between(-180, 180)
        ),

        "Negative speed": (
            df["speed_kmh"] < 0
        ),

        "Heading outside 0 to 360 inclusive": (
            ~df["heading_deg"].between(0, 360)
        ),

        "Heading exactly 360": (
            df["heading_deg"] == 360
        ),

        "Negative GPS accuracy": (
            df["accuracy_m"] < 0
        ),

        "Invalid battery percentage": (
            ~df["battery_pct"].between(0, 100)
        ),
    }

    print("\nValidation results:")

    for name, condition in checks.items():
        print(f"{name}: {condition.sum():,}")


# 6. Main execution
def main():

    s3_client = get_s3_client()

    print("\n" + "=" * 70)
    print("APP EVENTS INVESTIGATION")
    print("=" * 70)

    app_events = load_dataset(
        s3_client,
        "app_events",
    )

    investigate_event_nulls(app_events)
    investigate_sessions(app_events)
    investigate_event_properties(app_events)

    del app_events

    print("\n" + "=" * 70)
    print("DRIVER GPS PINGS INVESTIGATION")
    print("=" * 70)

    gps_pings = load_dataset(
        s3_client,
        "driver_gps_pings",
    )

    investigate_gps_duplicates(gps_pings)
    investigate_gps_values(gps_pings)


if __name__ == "__main__":
    main()
