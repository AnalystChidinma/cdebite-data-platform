import io
from statistics import mean

import boto3
import pyarrow.parquet as pq


AWS_PROFILE = "cdebite"
AWS_REGION = "eu-central-1"
SOURCE_BUCKET = "cde-capstone-project"

DATASETS = [
    "app_events",
    "driver_gps_pings",
]


def get_s3_client():
    """Create an authenticated S3 client."""

    session = boto3.Session(
        profile_name=AWS_PROFILE,
        region_name=AWS_REGION,
    )

    return session.client("s3")


def list_parquet_files(s3_client, prefix):
    """Discover all Parquet objects under a prefix."""

    paginator = s3_client.get_paginator(
        "list_objects_v2"
    )

    files = []

    for page in paginator.paginate(
        Bucket=SOURCE_BUCKET,
        Prefix=prefix,
    ):
        for obj in page.get("Contents", []):
            if obj["Key"].endswith(".parquet"):
                files.append(obj)

    return sorted(files, key=lambda obj: obj["Key"])


def profile_dataset(s3_client, dataset):
    """Profile all Parquet files in a dataset."""

    prefix = f"cdebite/{dataset}/"
    files = list_parquet_files(s3_client, prefix)

    if not files:
        raise ValueError(
            f"No Parquet files found under {prefix}"
        )

    row_counts = []
    total_size = 0
    total_row_groups = 0
    compression_codecs = set()
    schema_mismatches = []
    empty_files = []

    reference_schema = None

    print("\n" + "=" * 70)
    print(f"Dataset: {dataset}")
    print("=" * 70)

    for obj in files:
        key = obj["Key"]

        response = s3_client.get_object(
            Bucket=SOURCE_BUCKET,
            Key=key,
        )

        body = response["Body"]

        try:
            file_content = body.read()
        finally:
            body.close()

        parquet_file = pq.ParquetFile(
            io.BytesIO(file_content)
        )

        metadata = parquet_file.metadata
        schema = parquet_file.schema_arrow

        row_counts.append(metadata.num_rows)
        total_size += obj["Size"]
        total_row_groups += metadata.num_row_groups

        if metadata.num_rows == 0:
            empty_files.append(key)

        if reference_schema is None:
            reference_schema = schema

        elif not schema.equals(
            reference_schema,
            check_metadata=False,
        ):
            schema_mismatches.append(key)

        for i in range(metadata.num_row_groups):
            for j in range(metadata.num_columns):
                codec = (
                    metadata.row_group(i)
                    .column(j)
                    .compression
                )
                compression_codecs.add(codec)

        print(
            f"{key} | "
            f"Rows: {metadata.num_rows:,}"
        )

    print("\nDATASET SUMMARY")
    print("-" * 70)

    print(f"Total files: {len(files):,}")
    print(f"Total rows: {sum(row_counts):,}")
    print(f"Minimum rows per file: {min(row_counts):,}")
    print(f"Maximum rows per file: {max(row_counts):,}")
    print(f"Average rows per file: {mean(row_counts):,.2f}")
    print(f"Total size: {total_size / 1024**2:.2f} MiB")
    print(f"Total row groups: {total_row_groups:,}")
    print(f"Empty files: {len(empty_files)}")
    print(f"Schema mismatches: {len(schema_mismatches)}")
    print(f"Compression codecs: {sorted(compression_codecs)}")

    if schema_mismatches:
        print("\nFiles with schema differences:")
        for key in schema_mismatches:
            print(key)

    if empty_files:
        print("\nEmpty files:")
        for key in empty_files:
            print(key)


def main():
    s3_client = get_s3_client()

    for dataset in DATASETS:
        profile_dataset(s3_client, dataset)


if __name__ == "__main__":
    main()