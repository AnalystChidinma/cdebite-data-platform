resource "aws_ssm_parameter" "google_sheets_credentials" {
  name        = "/cdebite/production/google_sheets/service_account"
  description = "Google Sheets service account credentials"
  type        = "SecureString"
  tier        = "Standard"

  value = var.google_sheets_credentials


  tags = {
    team        = var.team
    environment = var.environment
    managed_by  = var.managed_by
    service     = "SSM"
  }
}

resource "aws_ssm_parameter" "snowflake_ingestion_private_key" {
  name        = "/cdebite/production/snowflake/ingestion/private_key"
  description = "Snowflake ingestion service account private key"
  type        = "SecureString"
  tier        = "Standard"

  value = var.snowflake_ingestion_private_key

  tags = {
    team        = var.team
    environment = var.environment
    managed_by  = var.managed_by
    service     = "SSM"
  }
}

resource "aws_ssm_parameter" "snowflake_dbt_private_key" {
  name        = "/cdebite/production/snowflake/dbt/private_key"
  description = "Snowflake dbt service account private key"
  type        = "SecureString"
  tier        = "Standard"

  value = var.snowflake_dbt_private_key


  tags = {
    team        = var.team
    environment = var.environment
    managed_by  = var.managed_by
    service     = "SSM"
  }
}

