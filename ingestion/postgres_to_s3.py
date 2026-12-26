"""Extract PostgreSQL data and store it as Parquet files in AWS S3."""

import logging
from datetime import UTC, datetime

import boto3
import pandas as pd
import psycopg2

from ingestion.utils.aws_utils import (
    get_ssm_json_parameter,
    upload_parquet_to_s3,
)


logger = logging.getLogger(__name__)


SOURCE_SCHEMA = "cde_capstone_project"
DESTINATION_BUCKET = "cdebite-s3-data-lake"

TABLES = [
    "users",
    "restaurants",
    "couriers",
    "orders",
    "order_items",
    "payments",
]

# Tables that support incremental extraction using updated_at.
# The remaining tables are extracted as full snapshots.
INCREMENTAL_TABLES = [
    "users",
    "restaurants",
    "orders",
    "payments",
]


def get_postgres_connection(ssm_client):
    """
    Fetches the database login credentials from AWS Parameter Store and opens
    a secure, encrypted connection to the PostgreSQL database.

    Args:
        ssm_client: AWS client used to retrieve the database password and details.

    Returns:
        psycopg2.connection: An active connection to the PostgreSQL database.
    """
    credentials = get_ssm_json_parameter(
        ssm_client,
        "/production/supabase/database/credentials",
    )

    return psycopg2.connect(
        host=credentials["host"],
        database=credentials["database_name"],
        user=credentials["username"],
        password=credentials["password"],
        port=5432,
        sslmode="require",
    )


def extract_table(
    connection,
    schema_name,
    table_name,
    start_date=None,
    end_date=None,
):
    """
    Reads rows from a specific PostgreSQL table and returns them as a table-like
    DataFrame. If the table supports incremental loads and dates are provided, it
    only fetches rows updated within that date range; otherwise, it grabs everything.

    Args:
        connection: Active PostgreSQL database connection.
        schema_name (str): The database schema containing the table.
        table_name (str): Name of the table to extract.
        start_date (datetime, optional): Start of the update window (inclusive).
        end_date (datetime, optional): End of the update window (exclusive).

    Returns:
        pd.DataFrame: A DataFrame containing the extracted table rows and columns.
    """
    if schema_name != SOURCE_SCHEMA or table_name not in TABLES:
        raise ValueError("Invalid source schema or table.")

    query = f"SELECT * FROM {schema_name}.{table_name}"
    params = None

    # Apply incremental filtering when both extraction dates are provided and the table supports incremental extraction.
    # Use an inclusive start and exclusive end to avoid duplicate
    if (
        table_name in INCREMENTAL_TABLES
        and start_date is not None
        and end_date is not None
    ):
        query += """
            WHERE updated_at >= %s
              AND updated_at < %s
        """
        params = (start_date, end_date)

    with connection.cursor() as cursor:
        cursor.execute(query, params)
        columns = [column.name for column in cursor.description]
        rows = cursor.fetchall()

    return pd.DataFrame(rows, columns=columns)


def ingest_postgres(
    ssm_client,
    s3_client,
    start_date=None,
    end_date=None,
    batch_date=None,
):
    """
    Connects to PostgreSQL, extracts all configured tables (either as full
    snapshots or only recent updates), converts them to Parquet files, and
    uploads them to Amazon S3.

    Skips uploading empty incremental batches, ensures the database connection
    always closes safely at the end, and reports any errors to Airflow.

    Args:
        ssm_client: AWS client used to fetch database credentials.
        s3_client: AWS client used to upload files to S3 storage.
        start_date (datetime, optional): Start timestamp for incremental loads.
        end_date (datetime, optional): End timestamp for incremental loads.
        batch_date (str, optional): Date string (YYYY-MM-DD) used to organize S3 folders.

    Returns:
        list[dict]: A summary list showing each table name, load type, row count, and S3 path.
    """
    if (start_date is None) != (end_date is None):
        raise ValueError("Both start_date and end_date must be provided.")

    if start_date is not None and start_date >= end_date:
        raise ValueError("start_date must be earlier than end_date.")

    if batch_date is None:
        if start_date is not None:
            batch_date = start_date.strftime("%Y-%m-%d")
        else:
            raise ValueError("A batch_date is required for full loads.")

    results = []
    connection = get_postgres_connection(ssm_client)
    logger.info("PostgreSQL connection established successfully")

    try:
        for table_name in TABLES:
            dataframe = extract_table(
                connection,
                SOURCE_SCHEMA,
                table_name,
                start_date,
                end_date,
            )

            logger.info(
                "Table: %s | Rows: %s | Columns: %s",
                table_name,
                len(dataframe),
                len(dataframe.columns),
            )

            if (
                table_name in INCREMENTAL_TABLES
                and start_date is not None
            ):
                load_type = "incremental"
            else:
                load_type = "full"

            if load_type == "incremental" and dataframe.empty:
                logger.info(
                    "No new or updated records in %s",
                    table_name,
                )
                continue

            object_key = (
                f"raw/postgres/{table_name}/{load_type}/"
                f"batch_date={batch_date}/{table_name}.parquet"
            )

            upload_parquet_to_s3(
                s3_client,
                dataframe,
                DESTINATION_BUCKET,
                object_key,
            )

            results.append({
                "table_name": table_name,
                "load_type": load_type,
                "row_count": len(dataframe),
                "object_key": object_key,
            })

            logger.info(
                "Successfully uploaded: %s",
                object_key,
            )

    except Exception:
        logger.exception("PostgreSQL ingestion failed")
        raise

    finally:
        connection.close()
        logger.info("PostgreSQL connection closed")

    logger.info("PostgreSQL ingestion completed successfully")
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

    ssm_client = source_session.client("ssm")
    s3_client = destination_session.client("s3")

    start_date = datetime(2026, 10, 15, tzinfo=UTC)
    end_date = datetime(2026, 10, 16, tzinfo=UTC)

    ingest_postgres(
        ssm_client,
        s3_client,
        start_date=start_date,
        end_date=end_date,
    )