"""Copy new Parquet data files from the source S3 bucket into the CDEBite data lake."""

import logging

import boto3


logger = logging.getLogger(__name__)


SOURCE_BUCKET = "cde-capstone-project"
DESTINATION_BUCKET = "cdebite-s3-data-lake"

DATASETS = {
    "app_events": "cdebite/app_events/",
    "driver_gps_pings": "cdebite/driver_gps_pings/",
}


def list_parquet_files(s3_client, bucket_name, prefix):
    """
    Find all Parquet files stored in a particular S3 location.

    If there are too many files to retrieve at once,
    collect them in smaller groups until all files have been listed.

      
    Because S3 only shows up to 1,000 files at a time, this function flips
    through all pages automatically until every file path is collected.
    

    Args:
        s3_client: AWS client used to view files in S3.
        bucket_name (str): The name of the S3 storage bucket to search.
        prefix (str): The folder path inside the bucket to look in.

    Returns:
        set[str]: A unique collection of all Parquet file paths found.
    """
    # A paginator helps retrieve files in smaller groups.
    paginator = s3_client.get_paginator("list_objects_v2")
    pages = paginator.paginate(
        Bucket=bucket_name,
        Prefix=prefix,
    )

    files = set()

    for page in pages:
        for obj in page.get("Contents", []):
            if obj["Key"].endswith(".parquet"): # collect files ending with .parquet
                files.add(obj["Key"])

    return files


def transfer_file(
    source_client,
    destination_client,
    source_key,
    destination_key,
):
    """
    Copies a single Parquet file directly from the source S3 storage bucket
    into our destination S3 storage bucket.

    The file streams straight across AWS without ever being downloaded or
    saved onto the local computer running the script.

    Args:
        source_client: AWS client with permission to read from the source bucket.
        destination_client: AWS client with permission to write to the destination bucket.
        source_key (str): The current file path in the source bucket.
        destination_key (str): The target file path where it will be saved.
    """
    response = source_client.get_object(
        Bucket=SOURCE_BUCKET,
        Key=source_key,
    )

    with response["Body"] as body:
        destination_client.upload_fileobj(
            body,
            DESTINATION_BUCKET,
            destination_key,
        )


def ingest_s3(source_client, destination_client):
    """
    Checks for new data files across all configured datasets and copies only
    the missing ones into the CDEBite data lake.

    For each dataset, it compares what exists in the source bucket against
    what has already been copied—skipping duplicates and transferring only
    new files. If any error occurs, it logs the issue so Airflow can retry.

    Args:
        source_client: AWS client used to read files from the source account.
        destination_client: AWS client used to upload files to the data lake account.

    Returns:
        list[dict]: A summary report for each dataset showing total, uploaded, and skipped files.
    """
    results = []

    try:
        for table_name, prefix in DATASETS.items():
            destination_prefix = f"raw/s3/{table_name}/"

            source_files = list_parquet_files(
                source_client,
                SOURCE_BUCKET,
                prefix,
            )

            destination_files = list_parquet_files(
                destination_client,
                DESTINATION_BUCKET,
                destination_prefix,
            )

            if not source_files:
                raise ValueError(f"No Parquet files found in {prefix}")

            uploaded = 0
            skipped = 0

            logger.info(
                "Dataset: %s | Source files: %s",
                table_name,
                len(source_files),
            )

            for source_key in source_files:
                destination_key = source_key.replace(
                    prefix,
                    destination_prefix,
                    1,
                )

                if destination_key in destination_files:
                    skipped += 1
                    continue

                transfer_file(
                    source_client,
                    destination_client,
                    source_key,
                    destination_key,
                )

                uploaded += 1
                logger.info(
                    "Successfully uploaded: %s",
                    destination_key,
                )

            results.append({
                "table_name": table_name,
                "source_files": len(source_files),
                "uploaded_files": uploaded,
                "skipped_files": skipped,
            })

            logger.info(
                "Dataset: %s | Uploaded: %s | Skipped: %s",
                table_name,
                uploaded,
                skipped,
            )

    except Exception:
        logger.exception("S3 ingestion failed")
        raise

    logger.info("S3 ingestion completed successfully")
    return results


# Runs only when executing this file directly for manual testing (ignored by Airflow).
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    source_session = boto3.Session(
        profile_name="cdebite",
        region_name="eu-central-1",
    )

    destination_session = boto3.Session(
        profile_name="cdebite-ingestion",
        region_name="eu-central-1",
    )

    source_client = source_session.client("s3")
    destination_client = destination_session.client("s3")

    ingest_s3(source_client, destination_client)