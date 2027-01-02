# CDEBite Data Platform

## Project Overview

CDEBite is an on-demand food delivery platform operating across Lisbon, Porto, Braga and Coimbra in Portugal.

This project implements an end-to-end ELT data pipeline that integrates transactional, operational and marketing data from multiple sources into a centralised data warehouse for analytics and business reporting.

## Business Problems

The project addresses four major business challenges:

- **Order profitability:** Limited visibility into revenue, discounts, refunds, restaurant commissions and courier costs.
- **Delivery delays:** Difficulty identifying factors contributing to delayed deliveries.
- **Marketing performance:** Limited understanding of promotional campaigns, repeat purchases and customer interactions.
- **Data reliability:** Inconsistent data, duplicate records and reconciliation issues across source systems.

## Solution Architecture

![CDEBite Architecture](docs/architecture.png)

The pipeline extracts data from Supabase PostgreSQL, AWS S3 and Google Sheets using Python. Data is stored in an S3 raw data lake in Parquet format before being loaded into Snowflake.

dbt Core is used for data transformation, modelling and testing, while Apache Airflow orchestrates the entire workflow.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and ingestion |
| PostgreSQL | Transactional data source |
| Google Sheets | Commercial and operational data source |
| AWS S3 | Raw data storage |
| AWS IAM | Access and permission management |
| AWS SSM Parameter Store | Credential management |
| Snowflake | Cloud data warehouse |
| dbt Core | Data transformation, modelling and testing |
| Elementary | Data quality monitoring |
| Apache Airflow | Workflow orchestration |
| Docker | Containerisation |
| Terraform | Infrastructure provisioning |
| GitHub Actions | CI/CD automation |
| Docker Hub | Container image registry |
| Ruff | Python code linting |
| SQLFluff | Snowflake SQL linting |

## Data Sources

The project integrates 12 datasets across three source systems.

| Source | Datasets | Initial records |
|---|---:|---:|
| Supabase PostgreSQL | 6 | 73,851 |
| AWS S3 | 2 | 157,563 |
| Google Sheets | 4 | 4,379 |
| **Total** | **12** | **235,793** |

### Entity Relationship Diagram

![PostgreSQL ERD](docs/erd.png)


The PostgreSQL source database consists of six relational tables, with orders serving as the central transactional table.

| Parent table | Child table | Join column | Relationship |
|---|---|---|---|
| users | orders | user_id | One-to-many |
| restaurants | orders | restaurant_id | One-to-many |
| couriers | orders | courier_id | One-to-many |
| orders | order_items | order_id | One-to-many |
| orders | payments | order_id | One-to-many |

A customer can place multiple orders, a restaurant can fulfil multiple orders, and a courier can deliver multiple orders. Each order can contain multiple items and have multiple payment attempts. An order may also exist without an assigned courier.

Additional source documentation:

- [Source Profiling Notes](docs/source_profiling.md)
- [Data Dictionary](docs/data_dictionary.md)
## Infrastructure and Security

Terraform is used to provision and manage AWS and Snowflake infrastructure.

The infrastructure includes:

- S3 data lake with versioning enabled.
- Remote Terraform state stored in AWS S3.
- IAM users, roles and policies.
- AWS SSM Parameter Store for sensitive credentials.
- Snowflake database, warehouse and schemas.
- Snowflake storage integration and external stage.
- Role-based access control.

Snowflake service users authenticate using RSA key pairs. Separate permissions are assigned to ingestion and transformation processes.

## Data Ingestion

Python scripts extract data from the three source systems and store it in the S3 raw data lake.

| Source | Ingestion strategy |
|---|---|
| PostgreSQL | Initial full load and incremental extraction using `updated_at` for suitable tables |
| AWS S3 | File-based incremental ingestion |
| Google Sheets | Full snapshot extraction |

PostgreSQL tables without a suitable incremental column are extracted using full loads.

Raw data is preserved in Parquet format, while cleaning and deduplication are performed downstream using dbt.

Snowflake loads data from S3 using external stages and `COPY INTO` commands.

## Data Transformation and Modelling

dbt Core is used to transform raw data into analytics-ready models in Snowflake.

The transformation follows three layers:

| Layer | Purpose |
|---|---|
| Staging | Data cleaning, standardisation and deduplication |
| Intermediate | Business logic, joins and aggregations |
| Marts | Dimension and fact tables for analytics |

A total of 28 business models were developed.

### Dimension Tables

- `dim_customers`
- `dim_restaurants`
- `dim_couriers`
- `dim_promotions`
- `dim_date`

### Fact Tables

| Fact table | Purpose |
|---|---|
| fct_order_profitability | Analyse estimated order profitability |
| fct_order_delivery_performance | Analyse delivery performance and delays |
| fct_courier_shifts | Analyse courier shift costs and productivity |
| fct_customer_orders | Analyse customer purchasing behaviour |
| fct_app_sessions | Analyse application interactions and funnel progression |

### dbt Data Lineage

The dbt lineage graph illustrates the dependencies between the following:

source datasets, staging models, intermediate models, dimension tables, fact tables and data tests.

![dbt Lineage Graph](docs/dbt_lineage.png)

## Workflow Orchestration

Apache Airflow runs locally in Docker and orchestrates the pipeline.

The workflow executes in the following order:

1. Extract data from the three source systems.
2. Store extracted data in AWS S3.
3. Load raw data into Snowflake.
4. Execute dbt transformations and tests.
5. Generate the Elementary data quality report.
6. Send an email notification upon successful completion.

The pipeline is scheduled to run daily at 2:00 AM, Lisbon time.

Airflow is configured with task retries, exponential backoff and and email notifications for pipeline success and task failures.

### Pipeline Execution and Failure Handling

The pipeline was tested to demonstrate successful execution and failure handling across the end-to-end workflow.

#### Failed Pipeline Execution

![Failed Airflow Run](docs/failed_pipeline.png)

#### Successful Pipeline Execution

![Sucessful Airflow Run](docs/successful_pipeline.png)

## Data Quality and Validation

Data quality checks are implemented using dbt tests and Elementary.

The initial source-to-target validation confirmed that all 235,793 source records were loaded into Snowflake.

### dbt Test Results

| Result | Count |
|---|---:|
| Passed | 137 |
| Warnings | 2 |
| Failed | 0 |
| **Total** | **139** |

The warnings relate to 220 support refund records that could not be matched to existing orders.

Elementary generates a report for monitoring data quality and test results.

### Elementary Data Quality Dashboard

Elementary provides visibility into dbt test results, data quality warnings and model performance.

The report generated on December 22, 2026, in the development environment recorded 137 passed tests, 2 warnings and no failed tests.

![Elementary Dashboard](docs/elementary_dashboard.png)

## CI/CD

GitHub Actions automates code validation and Docker image delivery.

### Continuous Integration

### Continuous Integration

- Python linting using Ruff.
- Python syntax validation.
- Snowflake SQL linting using SQLFluff.
- Terraform formatting and configuration validation.
- Docker image build validation.

### Continuous Delivery

After changes are merged into the main branch, GitHub Actions builds and publishes the Docker image to Docker Hub.

Images are tagged using `latest` and the Git commit SHA for version tracking.


## Running the Pipeline

### Prerequisites

- Docker Desktop and Docker Compose
- AWS account and configured credentials
- Snowflake account
- Access to the source systems
- Terraform
- Required Airflow connections and environment variables

After provisioning the infrastructure and configuring the required connections, start Airflow:

```bash
cd airflow
docker compose up -d
```

Access the Airflow interface:

```text
http://localhost:8080
```

Enable and trigger the CDEBite pipeline DAG.

Sensitive credentials must be configured separately and should not be committed to the repository.

## Project Limitations

- Some support refund records cannot be matched to existing orders, limiting refund reconciliation.

- Courier shift coverage is incomplete, limiting profitability estimates for some delivered orders.

- Profitability calculations are estimates based on available revenue and cost information.

- File-based S3 ingestion detects new files but does not detect changes to existing files with the same object key.

- Airflow runs locally and requires the host machine and Docker services to remain available for scheduled execution.

## Future Improvements

- Deploy Airflow to a cloud environment.
- Develop business intelligence dashboards using the analytical models.

## Conclusion

The CDEBite data platform integrates multiple data sources into a centralised warehouse, automates data processing and provides reliable analytical models to support business decision-making.

## References

The following official documentation was consulted during the development of this project:

- [Apache Airflow](https://www.astronomer.io/docs/airflow/airflow-context)
- [Xcom](https://www.astronomer.io/docs/airflow/airflow-passing-data-between-tasks)
- [Snowflake](https://docs.snowflake.com/en/sql-reference/sql/create-stage)
- [dbt](https://docs.getdbt.com/docs/build/data-tests?utm_source=chatgpt.com&version=2)
- [dbt](https://docs.getdbt.com/docs/local/profiles.yml)
- [Terraform](https://registry.terraform.io/namespaces/hashicorp)
- [AWS Boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [GitHub Actions](https://docs.github.com/en/actions/get-started/understand-github-actions)
- [Ruff](https://docs.astral.sh/ruff/)

## Author

Chidinma Okeh

Core Data Engineers Bootcamp 3.0 — Capstone Project
