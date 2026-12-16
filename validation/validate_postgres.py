import boto3
import pyarrow.parquet as pq

from io import BytesIO
from datetime import datetime, timezone

from ingestion.test_postgres_to_s3 import TABLES, DESTINATION_BUCKET


session = boto3.Session(
    profile_name="cdebite-ingestion",
    region_name="eu-central-1"
)

s3_client = session.client("s3")

# ingestion_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# validate the new parquet file in s3
batch_date = "2026-12-15"


for table_name in TABLES:

    # object_key = f"raw/postgres/{table_name}/ingestion_date={ingestion_date}/{table_name}.parquet"

    # validate the parquet file for full load in s3
    object_key = (
    f"raw/postgres/{table_name}/full/"
    f"batch_date={batch_date}/{table_name}.parquet"
)

    response = s3_client.get_object(
        Bucket=DESTINATION_BUCKET,
        Key=object_key
    )

    with response["Body"] as body:
        parquet_data = body.read()

    parquet_file = pq.ParquetFile(BytesIO(parquet_data))

    print(f"\nTable: {table_name}")
    print(f"Rows: {parquet_file.metadata.num_rows:,}")
    print(f"Columns: {parquet_file.metadata.num_columns}")
    print(parquet_file.schema_arrow)

    