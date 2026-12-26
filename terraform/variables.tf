variable "region" {
  default = "eu-central-1"
}

variable "team" {
  default = "data engineering"
}

variable "managed_by" {
  default = "terraform"
}

variable "environment" {
  default = "production"
}

variable "profile" {
  default = "cdebite-infra"
}

variable "google_sheets_credentials" {
  default = "Google Sheets service account credentials"

}

variable "snowflake_ingestion_private_key" {
  default = "Snowflake ingestion service account private key"

}

variable "snowflake_dbt_private_key" {
  default = "Snowflake dbt service account private key"

}

variable "pgp_public_key" {
  default = "Base64-encoded PGP public key for AWS access key encryption"

}

variable "snowflake_terraform_private_key_path" {
  default     = "~/.snowflake/cdebite_terraform.p8"
}
