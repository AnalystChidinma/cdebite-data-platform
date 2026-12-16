
import boto3
import psycopg2
import pandas as pd

from datetime import datetime, timezone

from ingestion.utils.aws_utils import (
    get_ssm_json_parameter,
    upload_parquet_to_s3
)


SOURCE_SCHEMA = "cde_capstone_project"
DESTINATION_BUCKET = "cdebite-s3-data-lake"

TABLES = [
    "users",
    "restaurants",
    "couriers",
    "orders",
    "order_items",
    "payments"
]

INCREMENTAL_TABLES = [
    "users",
    "restaurants",
    "orders",
    "payments"
]


def get_postgres_connection(ssm_client):
    """Establish a connection to the source PostgreSQL database."""

    credentials = get_ssm_json_parameter(
        ssm_client,
        "/production/supabase/database/credentials"
    )

    return psycopg2.connect(
        host=credentials["host"],
        database=credentials["database_name"],
        user=credentials["username"],
        password=credentials["password"],
        port=5432,
        sslmode="require"
    )


def extract_table(
    connection,
    schema_name,
    table_name,
    start_date=None,
    end_date=None
    
):
    """Extract data from a PostgreSQL table."""

    query = f"SELECT * FROM {schema_name}.{table_name}"

    params = None

    if table_name in INCREMENTAL_TABLES:
        if start_date is not None and end_date is not None:

            query += """
                WHERE updated_at >= %s
                  AND updated_at < %s
            """

            params = (start_date, end_date)

    with connection.cursor() as cursor:
        cursor.execute(query, params)

        columns = [column.name for column in cursor.description]
        rows = cursor.fetchall()

    dataframe = pd.DataFrame(rows, columns=columns)

    return dataframe


if __name__ == "__main__":

    source_session = boto3.Session(
        profile_name="cdebite",
        region_name="eu-central-1"
    )

    destination_session = boto3.Session(
        profile_name="cdebite-ingestion",
        region_name="eu-central-1"
    )

    ssm_client = source_session.client("ssm")
    s3_client = destination_session.client("s3")

    ingestion_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # Full-load execution
    # start_date = None
    # end_date = None
    
    # Incremental-load execution
    start_date = datetime(2026, 10, 15, tzinfo=timezone.utc)
    end_date = datetime(2026, 10, 16, tzinfo=timezone.utc)

    if (start_date is None) != (end_date is None):
        raise ValueError("Both start_date and end_date must be provided.")

    if start_date is not None and start_date >= end_date:
        raise ValueError("start_date must be earlier than end_date.")

    connection = get_postgres_connection(ssm_client)

    try:
        for table_name in TABLES:

            dataframe = extract_table(
                connection,
                SOURCE_SCHEMA,
                table_name,
                start_date,
                end_date
            )

            print(
                f"Table: {table_name} | "
                f"Rows: {len(dataframe):,} | "
                f"Columns: {len(dataframe.columns)}"
            )

            if table_name in INCREMENTAL_TABLES and start_date is not None:
                load_type = "incremental"
            else:
                load_type = "full"

            if load_type == "incremental" and dataframe.empty:
                print(f"No new or updated records in {table_name}")
                continue

            if start_date is not None:
                batch_date = start_date.strftime("%Y-%m-%d")
            else:
                batch_date = ingestion_date

            object_key = (
                f"raw/postgres/{table_name}/{load_type}/"
                f"batch_date={batch_date}/{table_name}.parquet"
            )

            upload_parquet_to_s3(
                s3_client,
                dataframe,
                DESTINATION_BUCKET,
                object_key
            )

            print(f"Successfully uploaded: {object_key}")

    finally:
        connection.close()
