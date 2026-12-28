"""CDEBite Daily ELT Pipeline DAG.

Orchestrates the end-to-end daily data workflow at 02:00 Europe/Lisbon:
1. Extracts data from PostgreSQL, Google Sheets, and source S3 into S3 raw storage.
2. Loads raw Parquet files into Snowflake RAW tables.
3. Builds and tests staging, intermediate, and analytical models via dbt.
4. Generates a 90-day Elementary data quality and observability report.
5. Sends an email notification upon pipeline completion or individual task failure.
"""

from datetime import timedelta

import pendulum
from airflow.providers.smtp.operators.smtp import EmailOperator
from airflow.providers.standard.operators.empty import EmptyOperator
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG, TaskGroup
from airflow.timetables.interval import CronDataIntervalTimetable
from include.pipeline_tasks import (
    extract_google_sheets,
    extract_postgres,
    extract_source_s3,
    generate_elementary_report,
    load_google_sheets,
    load_postgres,
    load_source_s3,
    notify_failure,
    run_dbt_build,
)

# Default task configuration applied to every operator in the DAG.
# Individual task failures trigger `notify_failure` after 3 exponential-backoff retries.
default_args = {
    "owner": "data_engineering",
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
    "on_failure_callback": notify_failure,
}


with DAG(
    dag_id="cdebite_pipeline",
    description="CDEBite end-to-end data engineering pipeline",
    default_args=default_args,
    start_date=pendulum.datetime(
        2026, 12, 19, 2, 0, tz="Europe/Lisbon"
    ),
    schedule=CronDataIntervalTimetable(
        "0 2 * * *",
        timezone="Europe/Lisbon",
    ),
    catchup=True,
    max_active_runs=1,
    tags=["cdebite", "data-engineering", "elt"],
) as dag:

    start = EmptyOperator(
        task_id="start_pipeline",
    )

    # Extract data from upstream sources into the S3 raw layer
    with TaskGroup(
        group_id="ingestion",
        tooltip="Extract source data into the S3 raw layer",
    ) as ingestion:

        postgres_to_s3 = PythonOperator(
            task_id="postgres_to_s3",
            python_callable=extract_postgres,
            do_xcom_push=False,
        )

        google_sheets_to_s3 = PythonOperator(
            task_id="google_sheets_to_s3",
            python_callable=extract_google_sheets,
            do_xcom_push=False,
        )

        source_s3_to_s3 = PythonOperator(
            task_id="source_s3_to_s3",
            python_callable=extract_source_s3,
            do_xcom_push=False,
        )

     # Load raw S3 Parquet files into Snowflake RAW tables
    with TaskGroup(
        group_id="loading",
        tooltip="Load S3 Parquet files into Snowflake RAW",
    ) as loading:

        postgres_to_snowflake = PythonOperator(
            task_id="postgres_to_snowflake",
            python_callable=load_postgres,
            do_xcom_push=False,
        )

        google_sheets_to_snowflake = PythonOperator(
            task_id="google_sheets_to_snowflake",
            python_callable=load_google_sheets,
            do_xcom_push=False,
        )

        s3_to_snowflake = PythonOperator(
            task_id="s3_to_snowflake",
            python_callable=load_source_s3,
            do_xcom_push=False,
        )
   # Ensuring all RAW tables are populated before dbt runs
    loading_complete = EmptyOperator(
        task_id="loading_complete",
    )

    # Transform RAW tables into analytical models and execute dbt tests
    with TaskGroup(
        group_id="transformation",
        tooltip="Transform and test data using dbt",
    ) as transformation:

        dbt_build = PythonOperator(
            task_id="dbt_build",
            python_callable=run_dbt_build,
            do_xcom_push=False,
        )

    # Generate the Elementary HTML observability and test-results report
    with TaskGroup(
        group_id="data_quality",
        tooltip="Generate Elementary data quality report",
    ) as data_quality:

        elementary_report = PythonOperator(
            task_id="elementary_report",
            python_callable=generate_elementary_report,
            do_xcom_push=False,
        )

    # Send a single DAG-level completion email once all stages succeed
    send_success_notification = EmailOperator(
        task_id="send_success_notification",
        conn_id="smtp_default",
        to=[
            "sulaimannajeebadesoji@gmail.com",
            "chidinmaokeh3@gmail.com",
        ],
        subject="CDEBite Daily Pipeline Completed Successfully",
        html_content="""
            <h3>CDEBite Daily Pipeline Update</h3>

            <p>The daily data pipeline has completed successfully.</p>

            <p>Completed processes:</p>

            <ul>
                <li>Source data ingestion</li>
                <li>Snowflake data loading</li>
                <li>dbt transformation and testing</li>
                <li>Elementary data quality reporting</li>
            </ul>

            <p>The updated analytical datasets are available
            in Snowflake.</p>

            <p>Regards,<br>Data Engineering Team</p>
        """,
    )

    end = EmptyOperator(
        task_id="end_pipeline",
    )

   
    (
        start
        >> ingestion
        >> loading
        >> loading_complete
        >> transformation
        >> data_quality
        >> send_success_notification
        >> end
    )
