terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }

    snowflake = {
      source  = "snowflakedb/snowflake"
      version = "2.25.0"
    }
  }
}

provider "aws" {
  region  = var.region
  profile = var.profile
}

provider "snowflake" {
  organization_name = "XCEJVDQ"
  account_name      = "GC54606"
  user              = "CDEBITE_TERRAFORM"
  role              = "CDEBITE_TERRAFORM_ROLE"
  authenticator     = "SNOWFLAKE_JWT"
  private_key       = file(pathexpand(var.snowflake_terraform_private_key_path))
}