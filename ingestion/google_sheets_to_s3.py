
import logging
import boto3
import gspread
import pandas as pd

from datetime import datetime, timezone
from google.oauth2.service_account import Credentials

from ingestion.utils.aws_utils import (
    get_ssm_json_parameter,
    upload_parquet_to_s3
)


logger = logging.getLogger(__name__)

DESTINATION_BUCKET = "cdebite-s3-data-lake"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly"
]

SHEETS = {
    "marketing_campaigns_promos": "1LaFHsh8MuVaEiV3PEAiPMsaLOidP7KOkIS0u3rKTGwM",
    "support_refunds_disputes": "1xv3kDY7_b4acJrlbKGA6vADhOsEJrLXcmhG2_hO0rjQ",
    "restaurant_commission_contracts": "1x3fUxOJtoKRMT1dm9fbdLNHP3mRzTIAGBx4p1bZbAnI",
    "courier_shifts_incentives": "1wKtZZydg90mocHUnibIF7qAT8utyAN9_poAqlKNMQO0"
}


def get_google_sheets_client(ssm_client):
    """Authenticate with the Google Sheets API."""

    credentials = get_ssm_json_parameter(
        ssm_client,
        "/cdebite/production/google_sheets/service_account"
    )

    google_credentials = Credentials.from_service_account_info(
        credentials,
        scopes=SCOPES
    )

    return gspread.authorize(google_credentials)


def extract_google_sheet(google_client, spreadsheet_id):
    """Extract records from a Google spreadsheet."""

    spreadsheet = google_client.open_by_key(spreadsheet_id)

    worksheet = spreadsheet.get_worksheet(0)

    records = worksheet.get_all_records()

    dataframe = pd.DataFrame(records)

    return dataframe


def ingest_google_sheets(ssm_client, s3_client, batch_date):
    """Extract Google Sheets data and upload Parquet files to S3."""

    results = []

    try:
        google_client = get_google_sheets_client(ssm_client)

        logger.info("Google Sheets authentication successful")

        for table_name, spreadsheet_id in SHEETS.items():

            dataframe = extract_google_sheet(
                google_client,
                spreadsheet_id
            )

            logger.info(
                "Table: %s | Rows: %s | Columns: %s",
                table_name,
                len(dataframe),
                len(dataframe.columns)
            )

            if dataframe.empty:
                raise ValueError(
                    f"No records found in {table_name}"
                )

            object_key = (
                f"raw/google_sheets/{table_name}/full/"
                f"batch_date={batch_date}/{table_name}.parquet"
            )

            upload_parquet_to_s3(
                s3_client,
                dataframe,
                DESTINATION_BUCKET,
                object_key
            )

            results.append({
                "table_name": table_name,
                "load_type": "full",
                "row_count": len(dataframe),
                "object_key": object_key
            })

            logger.info(
                "Successfully uploaded: %s",
                object_key
            )

    except Exception as e:
        logger.exception(f"Google Sheets ingestion failed: {e}")
        raise

    logger.info("Google Sheets ingestion completed successfully")

    return results


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    session = boto3.Session(
        profile_name="cdebite-ingestion",
        region_name="eu-central-1"
    )

    ssm_client = session.client("ssm")
    s3_client = session.client("s3")

    batch_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    ingest_google_sheets(
        ssm_client,
        s3_client,
        batch_date
    )
