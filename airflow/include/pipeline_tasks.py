
import logging
import os
import subprocess
import tempfile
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

SQL_DIR = Path("/opt/airflow/sql/s3-snowflake")
DBT_PROJECT_DIR = Path("/opt/airflow/cdebite_dbt")
DBT_EXECUTABLE = "/opt/airflow/dbt_venv/bin/dbt"
EDR_EXECUTABLE = "/opt/airflow/dbt_venv/bin/edr"
REPORT_DIR = Path("/opt/airflow/reports")


#aws connection to get aws_client
def get_aws_client(conn_id, client_type):
    """Create an AWS client using an Airflow connection."""

    hook = AwsBaseHook(
        aws_conn_id=conn_id,
        client_type=client_type,
    )

    return hook.get_conn()


#ingestion pipeline
def extract_postgres(**context):
    """Extract PostgreSQL data into the S3 raw layer."""

    start_date = context["data_interval_start"]
    end_date = context["data_interval_end"]

    batch_date = start_date.strftime("%Y-%m-%d")

    ssm_client = get_aws_client("aws_source", "ssm")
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


def extract_google_sheets(**context):
    """Extract Google Sheets data into the S3 raw layer."""

    batch_date = context["data_interval_start"].strftime(
        "%Y-%m-%d"
    )

    ssm_client = get_aws_client("aws_ingestion", "ssm")
    s3_client = get_aws_client("aws_ingestion", "s3")

    logger.info("Extracting Google Sheets for %s", batch_date)

    return ingest_google_sheets(
        ssm_client=ssm_client,
        s3_client=s3_client,
        batch_date=batch_date,
    )


def extract_source_s3():
    """Transfer source Parquet files into the S3 raw layer."""

    source_client = get_aws_client("aws_source", "s3")
    destination_client = get_aws_client("aws_ingestion", "s3")

    logger.info("Transferring source S3 files")

    return ingest_s3(
        source_client=source_client,
        destination_client=destination_client,
    )


#snowflake connection and authorization
def get_snowflake_connection():
    """Connect to Snowflake using key-pair authentication."""

    ssm_client = get_aws_client("aws_ingestion", "ssm")

    private_key_pem = get_ssm_parameter(
        ssm_client,
        "/cdebite/production/snowflake/ingestion/private_key",
    )

    private_key = serialization.load_pem_private_key(
        private_key_pem.encode("utf-8"),
        password=None,
    )

    private_key_der = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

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


# snowflake loading
def execute_sql_file(filename):
    """Execute Snowflake loading statements."""

    sql_path = SQL_DIR / filename

    logger.info("Executing SQL script: %s", sql_path)

    with get_snowflake_connection() as connection:
        with sql_path.open("r", encoding="utf-8") as sql_file:
            for cursor in connection.execute_stream(sql_file):
                logger.info("Query ID: %s", cursor.sfqid)

                if cursor.description:
                    logger.info(
                        "Query result: %s",
                        cursor.fetchall(),
                    )

    logger.info("Successfully completed: %s", filename)


def load_postgres():
    """Load PostgreSQL data into Snowflake."""

    execute_sql_file("postgres.sql")


def load_google_sheets():
    """Load Google Sheets data into Snowflake."""

    execute_sql_file("google.sql")


def load_source_s3():
    """Load source S3 data into Snowflake."""

    execute_sql_file("s3.sql")


#dbt transformation
def run_dbt_build():
    """Execute dbt models and tests using secure authentication."""

    ssm_client = get_aws_client("aws_dbt", "ssm")

    private_key = get_ssm_parameter(
        ssm_client,
        "/cdebite/production/snowflake/dbt/private_key",
    )

    with tempfile.TemporaryDirectory() as temp_dir:

        key_path = Path(temp_dir) / "dbt_private_key.p8"

        key_path.write_text(private_key, encoding="utf-8")
        key_path.chmod(0o600)

        env = os.environ.copy()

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


# elementary report generation
def generate_elementary_report():
    """Generate the Elementary data quality report."""

    ssm_client = get_aws_client("aws_dbt", "ssm")

    private_key = get_ssm_parameter(
        ssm_client,
        "/cdebite/production/snowflake/dbt/private_key",
    )

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as temp_dir:

        key_path = Path(temp_dir) / "dbt_private_key.p8"

        key_path.write_text(private_key, encoding="utf-8")
        key_path.chmod(0o600)

        env = os.environ.copy()

        env["SNOWFLAKE_PRIVATE_KEY_PATH"] = str(key_path)

        logger.info("Generating Elementary report")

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


# failure message notification
def notify_failure(context):
    """Notify the engineering team when a task fails."""

    task_instance = context["task_instance"]

    subject = (
        f"CDEBite Pipeline Failed: "
        f"{task_instance.task_id}"
    )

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

    with SmtpHook(smtp_conn_id="smtp_default") as smtp:
        smtp.send_email_smtp(
            to=[
                "sulaimannajeebadesoji@gmail.com",
                "chidinmaokeh3@gmail.com",
            ],
            subject=subject,
            html_content=message,
        )
