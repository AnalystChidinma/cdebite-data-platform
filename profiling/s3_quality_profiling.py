
import io
import re

import pandas as pd
import pyarrow.parquet as pq

from s3_dataset_profiling import (
    get_s3_client,
    list_parquet_files,
    SOURCE_BUCKET,
    DATASETS,
)


# 1. Load the complete dataset
def load_dataset(s3_client, dataset):
    """Load all Parquet records for exploratory profiling."""

    prefix = f"cdebite/{dataset}/"
    files = list_parquet_files(s3_client, prefix)

    frames = []

    for obj in files:
        key = obj["Key"]

        response = s3_client.get_object(
            Bucket=SOURCE_BUCKET,
            Key=key,
        )

        body = response["Body"]

        try:
            content = body.read()
        finally:
            body.close()

        table = pq.ParquetFile(
            io.BytesIO(content)
        ).read()

        df = table.to_pandas()

        # Preserve source lineage
        df["_source_file"] = key

        # Extract partition date
        match = re.search(
            r"year=(\d{4})/month=(\d{2})/day=(\d{2})/",
            key,
        )

        if match:
            year, month, day = match.groups()

            df["_partition_date"] = pd.Timestamp(
                f"{year}-{month}-{day}",
                tz="UTC",
            )
        else:
            df["_partition_date"] = pd.NaT

        frames.append(df)

    if not frames:
        raise ValueError(
            f"No Parquet files found for {dataset}"
        )

    return pd.concat(frames, ignore_index=True)


# 2. Null value analysis
def profile_nulls(df):
    """Calculate null counts and percentages."""

    print("\nNULL VALUE ANALYSIS")
    print("-" * 70)

    summary = pd.DataFrame({
        "data_type": df.dtypes.astype(str),
        "null_count": df.isna().sum(),
        "null_percentage": (
            df.isna().mean() * 100
        ).round(2),
        "distinct_values": df.nunique(dropna=True),
    })

    print(summary.to_string())


# 3. Duplicate analysis
def profile_duplicates(df, primary_key):
    """Investigate exact duplicates and duplicate IDs."""

    print("\nDUPLICATE ANALYSIS")
    print("-" * 70)

    business_columns = [
        col for col in df.columns
        if col not in [
            "_source_file",
            "_partition_date",
        ]
    ]

    exact_duplicates = df.duplicated(
        subset=business_columns
    ).sum()

    valid_ids = df[df[primary_key].notna()]

    duplicate_records = valid_ids[
        valid_ids.duplicated(
            subset=[primary_key],
            keep=False,
        )
    ]

    duplicate_key_count = (
        duplicate_records[primary_key].nunique()
    )

    unique_records = valid_ids.drop_duplicates(
        subset=business_columns
    )

    conflicting_ids = unique_records.loc[
        unique_records.duplicated(
            subset=[primary_key],
            keep=False,
        ),
        primary_key,
    ].nunique()

    print(f"Total records: {len(df):,}")
    print(f"Null primary keys: {df[primary_key].isna().sum():,}")
    print(f"Distinct non-null IDs: {df[primary_key].nunique():,}")
    print(f"Exact duplicate rows (excess): {exact_duplicates:,}")
    print(f"Repeated distinct IDs: {duplicate_key_count:,}")
    print(f"Rows involved in repeated IDs: {len(duplicate_records):,}")
    print(f"IDs with conflicting record contents: {conflicting_ids:,}")


# 4. Timestamp and late-arrival analysis
def profile_timestamps(df, event_column, arrival_column):
    """Investigate timestamp and arrival consistency."""

    print("\nTIMESTAMP ANALYSIS")
    print("-" * 70)

    event_time = pd.to_datetime(
        df[event_column],
        utc=True,
        errors="coerce",
    )

    arrival_time = pd.to_datetime(
        df[arrival_column],
        utc=True,
        errors="coerce",
    )

    latency = (
        arrival_time - event_time
    ).dt.total_seconds() / 60

    print(f"Earliest event: {event_time.min()}")
    print(f"Latest event: {event_time.max()}")
    print(f"Earliest arrival: {arrival_time.min()}")
    print(f"Latest arrival: {arrival_time.max()}")

    print(
        f"Missing or invalid event timestamps: "
        f"{event_time.isna().sum():,}"
    )

    print(
        f"Missing or invalid arrival timestamps: "
        f"{arrival_time.isna().sum():,}"
    )

    print("\nArrival latency in minutes:")

    print(
        latency.describe(
            percentiles=[0.50, 0.95, 0.99]
        ).round(2).to_string()
    )

    print(f"\nNegative latency records: {(latency < 0).sum():,}")
    print(f"Arrivals delayed over 1 hour: {(latency > 60).sum():,}")
    print(f"Arrivals delayed over 24 hours: {(latency > 1440).sum():,}")

    comparable = (
        event_time.notna()
        & df["_partition_date"].notna()
    )

    partition_mismatch = (
        comparable
        & (
            event_time.dt.normalize()
            != df["_partition_date"]
        )
    )

    print(
        f"Records with missing partition dates: "
        f"{df['_partition_date'].isna().sum():,}"
    )

    print(
        f"Event date vs partition date mismatches: "
        f"{partition_mismatch.sum():,}"
    )


# 5. Categorical value analysis
def profile_categories(df, columns):
    """Investigate categorical value distributions."""

    print("\nCATEGORICAL VALUE ANALYSIS")
    print("-" * 70)

    for column in columns:
        print(f"\nColumn: {column}")

        print(
            df[column]
            .value_counts(dropna=False)
            .to_string()
        )


# 6. Main execution function
def main():
    s3_client = get_s3_client()

    for dataset in DATASETS:

        print("\n" + "=" * 70)
        print(f"DATASET: {dataset}")
        print("=" * 70)

        df = load_dataset(s3_client, dataset)

        print(f"Total rows: {len(df):,}")

        print(
            f"Memory usage: "
            f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MiB"
        )

        profile_nulls(df)

        if dataset == "app_events":

            profile_duplicates(
                df,
                primary_key="event_id",
            )

            profile_timestamps(
                df,
                event_column="event_timestamp",
                arrival_column="ingested_at",
            )

            profile_categories(
                df,
                columns=[
                    "event_name",
                    "device_platform",
                    "app_version",
                    "city",
                ],
            )

        elif dataset == "driver_gps_pings":

            profile_duplicates(
                df,
                primary_key="ping_id",
            )

            profile_timestamps(
                df,
                event_column="ping_timestamp",
                arrival_column="received_at",
            )

            profile_categories(
                df,
                columns=["courier_status"],
            )


# 7. Script entry point
if __name__ == "__main__":
    main()
