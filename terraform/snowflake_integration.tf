resource "snowflake_storage_integration_aws" "cdebite_integration" {
  name                      = "CDEBITE_S3_INTEGRATION"
  enabled                   = true
  storage_provider          = "S3"
  storage_allowed_locations = ["s3://cdebite-s3-data-lake/raw/"]
  storage_aws_role_arn      = aws_iam_role.snowflake_role.arn
}
