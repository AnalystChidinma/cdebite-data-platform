import logging
import os
import subprocess
import tempfile
from datetime import timedelta
from pathlib import Path

import snowflake.connector
from airflow.providers.amazon.aws.hooks.base_aws import AwsBaseHook
from airflow.providers.smtp.hooks.smtp import SmtpHook
from cryptography.hazmat.primitives import serialization

from ingestion.google_sheets_to_s3 import ingest_google_sheets
from ingestion.postgres_to_s3 import ingest_postgres
from ingestion.s3_to_s3 import ingest_s3
from ingestion.utils.aws_utils import get_ssm_parameter

logger = logging.getLogger(__name__)

# Locations of files and applications inside the Airflow container.
SQL_DIR = Path("/opt/airflow/sql/s3-snowflake")
DBT_PROJECT_DIR = Path("/opt/airflow/cdebite_dbt")
DBT_EXECUTABLE = "/opt/airflow/dbt_venv/bin/dbt"
EDR_EXECUTABLE = "/opt/airflow/dbt_venv/bin/edr"
REPORT_DIR = Path("/opt/airflow/reports")

# Check three additional days for late-arriving PostgreSQL records.
LOOKBACK_DAYS = 3


# AWS connection
def get_aws_client(conn_id, client_type):
    """Connect to an AWS service using an existing Airflow connection.

    This allows the pipeline to access services such as S3 and Parameter Store
    without hardcoding AWS credentials.

    Args:
        conn_id: The Airflow connection ID configured with AWS credentials.
        client_type: The boto3 client service name (e.g., 's3', 'ssm').

    Returns:
        A configured boto3 client for the specified AWS service.
    """

    hook = AwsBaseHook(
        aws_conn_id=conn_id,
        client_type=client_type,
    )

    return hook.get_conn()


# PostgreSQL ingestion
def extract_postgres(**context):
    """Extract new and updated records from PostgreSQL and store as Parquet in S3.

    Extends the extraction window backward by `LOOKBACK_DAYS` to capture
    records that may have arrived late.

    Args:
        **context: Airflow task context dictionary containing runtime metadata
            such as `data_interval_start` and `data_interval_end`.

    Returns:
        The output from `ingest_postgres` (pushed to Airflow XCom).
    """


    # Get the normal extraction period from Airflow.
    interval_start = context["data_interval_start"]
    interval_end = context["data_interval_end"]

    # Extend the extraction period to capture late records.
    start_date = interval_start - timedelta(days=LOOKBACK_DAYS)
    end_date = interval_end

    # Keep the original batch date for organising files in S3.
    batch_date = interval_start.strftime("%Y-%m-%d")

   
    ssm_client = get_aws_client("aws_source", "ssm")

    # Connect to the destination S3 bucket.
    s3_client = get_aws_client("aws_ingestion", "s3")

    logger.info(
        "Extracting PostgreSQL data from %s to %s",
        start_date,
        end_date,
    )

    return ingest_postgres(
        ssm_client=ssm_client,
        s3_client=s3_client,
        start_date=start_date,
        end_date=end_date,
        batch_date=batch_date,
    )


# Google Sheets ingestion
def extract_google_sheets(**context):
    """Collect all records from Google Sheets and store them as Parquet in S3.

    A complete copy is collected during each run because the spreadsheets
    use a full snapshot strategy.

    Args:
        **context: Airflow task context dictionary containing runtime metadata
            such as `data_interval_start`.

    Returns:
        The output from `ingest_google_sheets` (pushed to Airflow XCom).
    """

    # Get the batch date from Airflow.
    batch_date = context["data_interval_start"].strftime("%Y-%m-%d")

    # Connect to AWS to retrieve credentials and upload data.
    ssm_client = get_aws_client("aws_ingestion", "ssm")
    s3_client = get_aws_client("aws_ingestion", "s3")

    logger.info("Extracting Google Sheets for %s", batch_date)

    return ingest_google_sheets(
        ssm_client=ssm_client,
        s3_client=s3_client,
        batch_date=batch_date,
    )


# S3 ingestion
def extract_source_s3():
    """Transfer new Parquet files from the source S3 bucket into the S3 data lake.

    Files with paths that already exist in the destination bucket are skipped
    to avoid unnecessary transfers.

    Returns:
        The output from `ingest_s3` (pushed to Airflow XCom).
    """

    source_client = get_aws_client("aws_source", "s3")
    destination_client = get_aws_client("aws_ingestion", "s3")

    logger.info("Transferring source S3 files")

    return ingest_s3(
        source_client=source_client,
        destination_client=destination_client,
    )


# Snowflake connection
def get_snowflake_connection():
    """Establish a secure key-pair connection to Snowflake.

    Retrieves the ingestion user's private key from AWS Parameter Store,
    converts it to DER format, and authenticates with Snowflake via JWT.

    Returns:
        snowflake.connector.SnowflakeConnection: An active Snowflake connection
            configured for the RAW schema.
    """

    ssm_client = get_aws_client("aws_ingestion", "ssm")

    # Retrieve the Snowflake private key from Parameter Store.
    private_key_pem = get_ssm_parameter(
        ssm_client,
        "/cdebite/production/snowflake/ingestion/private_key",
    )

    # Read the private key retrieved from Parameter Store.
    private_key = serialization.load_pem_private_key(
        private_key_pem.encode("utf-8"),
        password=None,
    )

    # Convert the key into the format required by Snowflake.
    private_key_der = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    # Connect using the ingestion user's assigned permissions.
    return snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user="CDEBITE_INGESTION",
        private_key=private_key_der,
        authenticator="SNOWFLAKE_JWT",
        role="CDEBITE_INGESTION_ROLE",
        warehouse="CDEBITE_WH",
        database="CDEBITE_DB",
        schema="RAW",
    )


# Snowflake loading
def execute_sql_file(filename):
    """Open a SQL file and execute its statements inside Snowflake.

    Logs each Snowflake query ID and any returned query results in Airflow
    to support monitoring and troubleshooting.

    Args:
        filename (str): Name of the SQL script inside `SQL_DIR` to execute.
    """

    sql_path = SQL_DIR / filename

    logger.info("Executing SQL script: %s", sql_path)

    # Open the Snowflake connection and SQL file.
    with (
        get_snowflake_connection() as connection,
        sql_path.open("r", encoding="utf-8") as sql_file,
    ):

        # Execute the SQL statements in the file.
        for cursor in connection.execute_stream(sql_file):
            logger.info("Query ID: %s", cursor.sfqid)

            if cursor.description:
                logger.info(
                    "Query result: %s",
                    cursor.fetchall(),
                )

    logger.info("Successfully completed: %s", filename)


def load_postgres():
    """Load PostgreSQL Parquet data from S3 into Snowflake RAW tables.

    Executes the `postgres.sql` loading script via `execute_sql_file`.
    """

    execute_sql_file("postgres.sql")


def load_google_sheets():
    """Load Google Sheets Parquet data from S3 into Snowflake RAW tables.

    Executes the `google.sql` loading script via `execute_sql_file`.
    """

    execute_sql_file("google.sql")


def load_source_s3():
    """Load application events and courier GPS data from S3 into Snowflake RAW tables.

    Executes the `s3.sql` loading script via `execute_sql_file`.
    """

    execute_sql_file("s3.sql")


# dbt transformation
def run_dbt_build():
    """Run `dbt deps` and `dbt build` against the production Snowflake target.

    Retrieves the dbt Snowflake private key from AWS Parameter Store, stores it
    in a temporary `0600`-permissioned file during execution, and builds and
    tests all staging, intermediate, and analytical models.
    """

    ssm_client = get_aws_client("aws_dbt", "ssm")

    # Retrieve the dbt user's Snowflake private key.
    private_key = get_ssm_parameter(
        ssm_client,
        "/cdebite/production/snowflake/dbt/private_key",
    )

    # Create a temporary folder for the private key.
    # The folder is automatically removed after execution.
    with tempfile.TemporaryDirectory() as temp_dir:

        key_path = Path(temp_dir) / "dbt_private_key.p8"

        key_path.write_text(private_key, encoding="utf-8")

        # Allow only the file owner to read and write the key.
        key_path.chmod(0o600)

        env = os.environ.copy()

        # Tell dbt where to find the temporary private key.
        env["SNOWFLAKE_PRIVATE_KEY_PATH"] = str(key_path)

        logger.info("Installing dbt packages")

        subprocess.run(
            [
                DBT_EXECUTABLE,
                "deps",
                "--profiles-dir",
                ".",
            ],
            cwd=DBT_PROJECT_DIR,
            env=env,
            check=True,
        )

        logger.info("Executing dbt build")

        # Execute dbt models and data quality tests.
        # check=True allows Airflow to detect command failures.
        subprocess.run(
            [
                DBT_EXECUTABLE,
                "build",
                "--profiles-dir",
                ".",
                "--target",
                "prod",
            ],
            cwd=DBT_PROJECT_DIR,
            env=env,
            check=True,
        )

    logger.info("dbt build completed successfully.")


# Elementary data quality reporting
def generate_elementary_report():
    """Generate a 90-day Elementary HTML observability and data quality report.

    Authenticates with Snowflake using a temporary private key file retrieved
    from AWS Parameter Store and writes `elementary_report.html` to `REPORT_DIR`.
    """

    ssm_client = get_aws_client("aws_dbt", "ssm")

    private_key = get_ssm_parameter(
        ssm_client,
        "/cdebite/production/snowflake/dbt/private_key",
    )

    # Create the report folder if it does not exist.
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    # Temporarily store the private key for authentication.
    with tempfile.TemporaryDirectory() as temp_dir:

        key_path = Path(temp_dir) / "dbt_private_key.p8"

        key_path.write_text(private_key, encoding="utf-8")
        key_path.chmod(0o600)

        env = os.environ.copy()
        env["SNOWFLAKE_PRIVATE_KEY_PATH"] = str(key_path)

        logger.info("Generating Elementary report")

        # Generate a report covering the last 90 days.
        subprocess.run(
            [
                EDR_EXECUTABLE,
                "report",
                "--profiles-dir",
                ".",
                "--days-back",
                "90",
                "--file-path",
                str(REPORT_DIR / "elementary_report.html"),
            ],
            cwd=DBT_PROJECT_DIR,
            env=env,
            check=True,
        )

    logger.info("Elementary report generated successfully.")


# Failure notification
def notify_failure(context):
    """Send an HTML failure alert email when an Airflow task fails.

    Extracts the failed task ID, DAG ID, run ID, and log URL from the Airflow
    callback context and sends a notification via `SmtpHook`.

    Args:
        context (dict): Airflow task failure callback context dictionary
            containing `task_instance`.
    """

    # Retrieve information about the failed task.
    task_instance = context["task_instance"]

    subject = f"CDEBite Pipeline Failed: {task_instance.task_id}"

    message = f"""
    <h3>CDEBite Pipeline Failure</h3>

    <p>DAG: {task_instance.dag_id}</p>
    <p>Task: {task_instance.task_id}</p>
    <p>Run ID: {task_instance.run_id}</p>

    <p>
        Please review the task logs in Airflow
        and investigate the failure.
    </p>

    <p>
        <a href="{task_instance.log_url}">
            View Airflow Logs
        </a>
    </p>
    """

    # Send the email using the configured SMTP connection.
    with SmtpHook(smtp_conn_id="smtp_default") as smtp:
        smtp.send_email_smtp(
            to=[
                "sulaimannajeebadesoji@gmail.com",
                "chidinmaokeh3@gmail.com",
            ],
            subject=subject,
            html_content=message,
        )