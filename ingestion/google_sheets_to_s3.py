import logging
from datetime import UTC, datetime

import boto3
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

from ingestion.utils.aws_utils import (
    get_ssm_json_parameter,
    upload_parquet_to_s3,
)


# Create a logger to track activities and errors.
logger = logging.getLogger(__name__)



DESTINATION_BUCKET = "cdebite-s3-data-lake"


# Allow the application to read Google Sheets without modifying them.
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly"
]


# Each table name is mapped to its Google spreadsheet ID.
SHEETS = {
    "marketing_campaigns_promos": "1LaFHsh8MuVaEiV3PEAiPMsaLOidP7KOkIS0u3rKTGwM",
    "support_refunds_disputes": "1xv3kDY7_b4acJrlbKGA6vADhOsEJrLXcmhG2_hO0rjQ",
    "restaurant_commission_contracts": "1x3fUxOJtoKRMT1dm9fbdLNHP3mRzTIAGBx4p1bZbAnI",
    "courier_shifts_incentives": "1wKtZZydg90mocHUnibIF7qAT8utyAN9_poAqlKNMQO0",
}


def get_google_sheets_client(ssm_client):
    """
    Fetch Google service account credentials from AWS SSM and return an
    authorized gspread client for interacting with Google Sheets.

    Args:
        ssm_client: Boto3 SSM client used to retrieve the secret parameter.

    Returns:
        gspread.Client: An authenticated Google Sheets client.
    """


    credentials = get_ssm_json_parameter(
        ssm_client,
        "/cdebite/production/google_sheets/service_account",
    )

    # Prepare the credentials needed to access Google Sheets.
    google_credentials = Credentials.from_service_account_info(
        credentials,
        scopes=SCOPES,
    )

    
    return gspread.authorize(google_credentials)


def extract_google_sheet(google_client, spreadsheet_id):
    """
    Opens a Google Sheet by its ID, reads all rows from the first tab,
    and returns the data as a pandas DataFrame.

    Args:
        google_client: Authorized gspread client.
        spreadsheet_id (str): The unique ID of the Google Spreadsheet.

    Returns:
        pd.DataFrame: A DataFrame containing the worksheet's records.
    """
    spreadsheet = google_client.open_by_key(spreadsheet_id)
    worksheet = spreadsheet.get_worksheet(0)
    records = worksheet.get_all_records()

   
    dataframe = pd.DataFrame(records)

    return dataframe


def ingest_google_sheets(ssm_client, s3_client, batch_date):
    """
    Pulls data from all configured Google Sheets, checks that none of them
    are empty, saves them as Parquet files, and uploads them to Amazon S3
    organized by today's date.

    If anything goes wrong (like an empty sheet or a connection error), it
    logs the problem and stops immediately so Airflow knows to retry.

    Args:
        ssm_client: AWS client used to fetch the Google login credentials.
        s3_client: AWS client used to upload the files to S3 storage.
        batch_date (str): The date string (YYYY-MM-DD) used to organize the S3 folders.

    Returns:
        list[dict]: A summary list showing each table name, row count, and S3 file path.
    """
    results = []

    try:
        google_client = get_google_sheets_client(ssm_client)
        logger.info("Google Sheets authentication successful")

        for table_name, spreadsheet_id in SHEETS.items():
            dataframe = extract_google_sheet(
                google_client,
                spreadsheet_id,
            )

            logger.info(
                "Table: %s | Rows: %s | Columns: %s",
                table_name,
                len(dataframe),
                len(dataframe.columns),
            )

            if dataframe.empty:
                raise ValueError(f"No records found in {table_name}")

            object_key = (
                f"raw/google_sheets/{table_name}/full/"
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
                "load_type": "full",
                "row_count": len(dataframe),
                "object_key": object_key,
            })

            logger.info("Successfully uploaded: %s", object_key)

    except Exception:
        logger.exception("Google Sheets ingestion failed")
        raise

    logger.info("Google Sheets ingestion completed successfully")
    return results


# Runs only when executing this file directly for manual testing (ignored by Airflow).
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    session = boto3.Session(
        profile_name="cdebite-ingestion",
        region_name="eu-central-1",
    )
    ssm_client = session.client("ssm")
    s3_client = session.client("s3")
    batch_date = datetime.now(UTC).strftime("%Y-%m-%d")

    ingest_google_sheets(
        ssm_client,
        s3_client,
        batch_date,
    )