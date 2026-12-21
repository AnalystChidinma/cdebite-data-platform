import logging

import boto3

logger = logging.getLogger(__name__)

SOURCE_BUCKET = "cde-capstone-project"
DESTINATION_BUCKET = "cdebite-s3-data-lake"

DATASETS = {
    "app_events": "cdebite/app_events/",
    "driver_gps_pings": "cdebite/driver_gps_pings/"
}


def list_parquet_files(s3_client, bucket_name, prefix):
    """List all Parquet files under an S3 prefix."""

    paginator = s3_client.get_paginator("list_objects_v2")

    pages = paginator.paginate(
        Bucket=bucket_name,
        Prefix=prefix
    )

    files = set()

    for page in pages:
        for obj in page.get("Contents", []):
            if obj["Key"].endswith(".parquet"):
                files.add(obj["Key"])

    return files


def transfer_file(
    source_client,
    destination_client,
    source_key,
    destination_key
):
    """Transfer a Parquet file between AWS accounts."""

    response = source_client.get_object(
        Bucket=SOURCE_BUCKET,
        Key=source_key
    )

    with response["Body"] as body:
        destination_client.upload_fileobj(
            body,
            DESTINATION_BUCKET,
            destination_key
        )


def ingest_s3(source_client, destination_client):
    """Ingest new S3 files into the raw data lake."""

    results = []

    try:
        for table_name, prefix in DATASETS.items():

            destination_prefix = f"raw/s3/{table_name}/"

            source_files = list_parquet_files(
                source_client,
                SOURCE_BUCKET,
                prefix
            )

            destination_files = list_parquet_files(
                destination_client,
                DESTINATION_BUCKET,
                destination_prefix
            )

            if not source_files:
                raise ValueError(
                    f"No Parquet files found in {prefix}"
                )

            uploaded = 0
            skipped = 0

            logger.info(
                "Dataset: %s | Source files: %s",
                table_name,
                len(source_files)
            )

            for source_key in source_files:

                destination_key = source_key.replace(
                    prefix,
                    destination_prefix,
                    1
                )

                if destination_key in destination_files:
                    skipped += 1
                    continue

                transfer_file(
                    source_client,
                    destination_client,
                    source_key,
                    destination_key
                )

                uploaded += 1

                logger.info(
                    "Successfully uploaded: %s",
                    destination_key
                )

            results.append({
                "table_name": table_name,
                "source_files": len(source_files),
                "uploaded_files": uploaded,
                "skipped_files": skipped
            })

            logger.info(
                "Dataset: %s | Uploaded: %s | Skipped: %s",
                table_name,
                uploaded,
                skipped
            )

    except Exception as e:
        logger.exception(f"S3 ingestion failed: {e}")
        raise

    logger.info("S3 ingestion completed successfully")

    return results


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    source_session = boto3.Session(
        profile_name="cdebite",
        region_name="eu-central-1"
    )

    destination_session = boto3.Session(
        profile_name="cdebite-ingestion",
        region_name="eu-central-1"
    )

    source_client = source_session.client("s3")
    destination_client = destination_session.client("s3")

    ingest_s3(source_client, destination_client)