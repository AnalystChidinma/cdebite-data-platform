# CDEBite Technology Decision Record

**Date:** 12 December 2026

**Status:** Proposed for implementation

## 1. Background

After profiling the three source systems, I identified 12 datasets containing 235,793 records across Supabase PostgreSQL, AWS S3 and Google Sheets.

Based on the data volume, source structure, business requirements and available resources, I selected the following technologies to build the CDEBite data platform.

My approach is to keep the architecture simple while ensuring that the pipeline is maintainable, reproducible and capable of handling future data growth.

## 2. Technology Stack

| Component | Selected technology |
|---|---|
| Data ingestion | Python |
| Data lake | AWS S3 |
| Data warehouse | Snowflake |
| Data transformation and modelling | dbt Core |
| Workflow orchestration | Apache Airflow |
| Infrastructure as Code | Terraform |
| Containerisation | Docker |
| Container registry | Docker Hub |
| CI/CD | GitHub Actions |
| Data quality and observability | dbt and Elementary |
| Secrets management | AWS SSM Parameter Store |
| Version control | Git and GitHub |

## 3. Technology Decisions

### 3.1 Data Ingestion — Python

**Alternatives considered:** Python and Airbyte.

I selected Python because the source data volume is relatively small and the three source systems can be accessed using existing Python libraries.

Psycopg will be used to connect to PostgreSQL, Boto3 for AWS services and the Google Sheets API for spreadsheet extraction.

Although Airbyte provides existing connectors and ingestion management capabilities, introducing another platform would increase the infrastructure and operational requirements of this project.

Using Python gives me control over the extraction process, file formats and incremental loading logic.

**Trade-off:** Incremental state management, error handling and ingestion validation will need to be implemented within the pipeline.

### 3.2 Data Lake — AWS S3

**Decision:** Use AWS S3 as the raw data storage layer.

S3 will provide a central location for storing data extracted from the three source systems before loading it into Snowflake.

I selected the Frankfurt region (`eu-central-1`) because the existing S3 source is located in that region. Keeping the source and target S3 buckets in the same region avoids unnecessary cross-region data transfers.

Existing Parquet files will be preserved, while PostgreSQL and Google Sheets data will be extracted into Parquet format.

Raw data will be retained to support reprocessing and reconciliation.

**Trade-off:** File organisation, access permissions and storage lifecycle management need to be considered.

### 3.3 Data Warehouse — Snowflake

**Alternatives considered:** Snowflake and Databricks.

I selected Snowflake because the main objective of the project is to integrate structured and semi-structured data for SQL-based analytics and dimensional modelling.

Snowflake integrates with AWS S3 and dbt, allowing data to be loaded into raw tables before transformation.

Its separation of storage and compute also allows compute resources to be managed independently.

**Trade-off:** Warehouse usage must be monitored to avoid unnecessary compute costs.

### 3.4 Data Transformation — dbt Core

**Alternatives considered:** dbt Core and standalone SQL scripts.

I selected dbt Core to manage SQL transformations, model dependencies, data quality tests and documentation.

The transformation models will be organised into staging, intermediate and marts layers.

Identified data quality issues, including repeated GPS identifiers, inconsistent promotional codes and unmatched support records, will be handled during transformation.

**Trade-off:** dbt requires a configured execution environment and a separate orchestration tool for scheduled pipeline execution.

### 3.5 Workflow Orchestration — Apache Airflow

**Alternatives considered:** Apache Airflow and cron.

I selected Airflow because the pipeline involves multiple data sources and dependent tasks.

Airflow will coordinate data extraction, Snowflake loading, dbt transformations and data quality checks. It will also provide task execution logs, retries and failure monitoring.

For this project, Airflow will run locally using Docker.

**Trade-off:** Local orchestration depends on the availability of the host machine, internet connection and Docker environment. It does not provide the availability of a managed production deployment.

### 3.6 Infrastructure as Code — Terraform

**Alternatives considered:** Terraform and manual resource provisioning.

I selected Terraform to provision and manage the AWS and Snowflake resources required by the project.

This will allow the infrastructure configuration to be version-controlled and reproduced without relying on manual console configurations.

Terraform state will be stored remotely in a secured S3 bucket.

**Trade-off:** Terraform requires state management, provider configuration and appropriate permissions to provision resources.

### 3.7 Containerisation — Docker

**Decision:** Use Docker to package the pipeline execution environment.

Docker will help maintain consistent dependencies across development and pipeline execution environments.

Docker Compose will be used to manage the local Airflow services.

**Trade-off:** Containers consume local computing resources and require image and dependency maintenance.

### 3.8 Container Registry — Docker Hub

**Alternatives considered:** Docker Hub and Amazon ECR.

I selected Docker Hub because it provides a straightforward way to store and distribute Docker images built for the project.

GitHub Actions will be used to build and publish the images.

**Trade-off:** Registry authentication, image versioning and access permissions must be managed.

### 3.9 CI/CD — GitHub Actions

**Decision:** Use GitHub Actions for continuous integration and delivery.

GitHub Actions will automate code validation, testing and Docker image builds when changes are made to the repository.

This will help identify issues before changes are merged into the main branch.

**Trade-off:** Deployment to the local Airflow environment requires a separate deployment mechanism.

### 3.10 Data Quality and Observability — dbt and Elementary

**Decision:** Use dbt tests and Elementary.

dbt tests will be used to validate data quality, including uniqueness, missing values and relationships between datasets.

Elementary will provide additional visibility into data quality test results and pipeline data reliability.

The known unmatched support records will be retained and monitored rather than removed from the source data.

**Trade-off:** Elementary introduces additional dependencies and requires configuration alongside the dbt project.

### 3.11 Secrets Management — AWS SSM Parameter Store

**Alternatives considered:** AWS SSM Parameter Store and local environment files.

I selected AWS SSM Parameter Store to manage sensitive connection information because the PostgreSQL source credentials are already available through this service.

This approach avoids hardcoding credentials directly into the pipeline or committing them to GitHub.

Sensitive parameters created for the project will use SecureString where appropriate.

**Trade-off:** The pipeline requires an authorised AWS identity and appropriate IAM permissions to retrieve parameters.

## 4. Summary

The selected technologies provide a practical approach to building an end-to-end data platform for CDEBite.

The architecture uses Python for ingestion, AWS S3 for raw storage, Snowflake for warehousing, dbt for transformation and Airflow for orchestration.

Terraform, Docker and GitHub Actions will support infrastructure management, consistent execution environments and automation.

Given the current data volume, distributed processing technologies such as Apache Spark and additional streaming infrastructure are not required for this implementation.

The selected approach prioritises simplicity, data quality, maintainability and reproducibility.