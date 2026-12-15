resource "snowflake_file_format_parquet" "cdebite_parquet" {
  database = snowflake_database.cdebite_db.name
  schema   = snowflake_schema.raw.name
  name     = "CDEBITE_PARQUET_FORMAT"
}

resource "snowflake_stage_external_s3" "cdebite_raw_stage" {
  name     = "CDEBITE_RAW_STAGE"
  database = snowflake_database.cdebite_db.name
  schema   = snowflake_schema.raw.name
  url      = "s3://cdebite-s3-data-lake/raw/"

  storage_integration = snowflake_storage_integration_aws.cdebite_integration.name

  file_format {
    format_name = snowflake_file_format_parquet.cdebite_parquet.fully_qualified_name
  }

}

