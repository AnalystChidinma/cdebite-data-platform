resource "snowflake_account_role" "cdebite_ingestion_role" {
  name    = "CDEBITE_INGESTION_ROLE"
  comment = "Role for CDEBite raw data ingestion to snowflake"
}

resource "snowflake_account_role" "cdebite_dbt_role" {
  name    = "CDEBITE_DBT_ROLE"
  comment = "Role for CDEBite data transformation and testing"
}


resource "snowflake_service_user" "cdebite_ingestion" {
  name         = "CDEBITE_INGESTION"
  login_name   = "CDEBITE_INGESTION"
  comment      = "Service user for CDEBite Airflow ingestion"
  disabled     = "false"
  display_name = "CDEBITE_INGESTION"

  default_warehouse              = snowflake_warehouse.cdebite_wh.name
  default_secondary_roles_option = "NONE"
  default_role                   = snowflake_account_role.cdebite_ingestion_role.name
  default_namespace              = snowflake_schema.raw.fully_qualified_name

  rsa_public_key = "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAnhaAzvypKhRw/rwdQEeE1jbOY4Hu/K4ON6efpIJZqtjjJLGcAKcw6/q/QqXgOuKkmIMo8cYHIYfKn/DcHzBzJ6xQzxzrQ9d799ntOwYuMIV1DQhJfIAM6xaNUi32ZKs6TAV84+AIOyhkIxpdTQs3q2c5t1BP1/qh1Tqek7rm7zvtzAaAZxc1NuTXekkxUNBQnjuU2bxyzJPXeth9LAz49sr8i4Ez2yvKrQk6PwuSLTzYOlr/60uryi7d7NB19T7icxUUHVPpwEdFOfH3EBcueAfZcA7f25lBPKsSlPrF/Jjk1UCspJ0hVoARRADZyQH6jiNdggX2f7Qu7meg+UKKDQIDAQAB"
}


resource "snowflake_service_user" "cdebite_dbt" {
  name         = "CDEBITE_DBT"
  login_name   = "CDEBITE_DBT"
  comment      = "Service user for CDEBite dbt transformation"
  disabled     = "false"
  display_name = "CDEBITE_DBT"

  default_warehouse              = snowflake_warehouse.cdebite_wh.name
  default_secondary_roles_option = "NONE"
  default_role                   = snowflake_account_role.cdebite_dbt_role.name
  default_namespace              = snowflake_schema.staging.fully_qualified_name

  rsa_public_key = "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAtpROhmRCHIOs19UgPl9lVFmS05YfAWb39Scd+MrkPWLt1tYg2chwASOBNZwr1Qdt7sJrx6ZWob22Z4A8gPCViyajFhWIXZ7Msn4UaOGZxE6KsVvaECqjVbbbyVdXUzX1NCzMZTB7mjCWFiMsP6uSmiIUJNqe2V126/U9Y+P25rbM1Snkakn2dS6Dvme+BfEQBatGHJGFmzUT0KNVvdqosSMVW4bbS4rSM/DtH7VK3czeBHjmK0Sm/whZN8yPgUGE0vqH1eEPTMOf6mHrmfnX0ipyhMA1AoC0GTID6VwPACUIw5tRmqmu1H5L9leaFw+aCq+9UGNybaJ+bx+YP1o7EwIDAQAB"
}

resource "snowflake_grant_account_role" "ingestion_role_to_user" {
  role_name = snowflake_account_role.cdebite_ingestion_role.name
  user_name = snowflake_service_user.cdebite_ingestion.name
}

resource "snowflake_grant_account_role" "dbt_role_to_user" {
  role_name = snowflake_account_role.cdebite_dbt_role.name
  user_name = snowflake_service_user.cdebite_dbt.name
}

resource "snowflake_grant_account_role" "ingestion_role_to_sysadmin" {
  role_name        = snowflake_account_role.cdebite_ingestion_role.name
  parent_role_name = "SYSADMIN"
}

resource "snowflake_grant_account_role" "dbt_role_to_sysadmin" {
  role_name        = snowflake_account_role.cdebite_dbt_role.name
  parent_role_name = "SYSADMIN"
}