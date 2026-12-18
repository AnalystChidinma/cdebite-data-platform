resource "snowflake_grant_privileges_to_account_role" "ingestion_warehouse_usage" {
  privileges        = ["USAGE"]
  account_role_name = snowflake_account_role.cdebite_ingestion_role.name

  on_account_object {
    object_type = "WAREHOUSE"
    object_name = snowflake_warehouse.cdebite_wh.name
  }
}

resource "snowflake_grant_privileges_to_account_role" "ingestion_database_usage" {
  privileges        = ["USAGE"]
  account_role_name = snowflake_account_role.cdebite_ingestion_role.name

  on_account_object {
    object_type = "DATABASE"
    object_name = snowflake_database.cdebite_db.name
  }
}


resource "snowflake_grant_privileges_to_account_role" "ingestion_raw_schema_usage" {
  privileges        = ["USAGE"]
  account_role_name = snowflake_account_role.cdebite_ingestion_role.name

  on_schema {
    schema_name = snowflake_schema.raw.fully_qualified_name
  }
}


resource "snowflake_grant_privileges_to_account_role" "ingestion_stage_usage" {
  privileges        = ["USAGE"]
  account_role_name = snowflake_account_role.cdebite_ingestion_role.name

  on_schema_object {
    object_type = "STAGE"
    object_name = snowflake_stage_external_s3.cdebite_raw_stage.fully_qualified_name
  }
}


resource "snowflake_grant_privileges_to_account_role" "ingestion_file_format_usage" {
  privileges        = ["USAGE"]
  account_role_name = snowflake_account_role.cdebite_ingestion_role.name

  on_schema_object {
    object_type = "FILE FORMAT"
    object_name = snowflake_file_format_parquet.cdebite_parquet.fully_qualified_name
  }
}

resource "snowflake_grant_privileges_to_account_role" "ingestion_raw_table_privileges" {
  privileges        = ["SELECT", "INSERT"]
  account_role_name = snowflake_account_role.cdebite_ingestion_role.name
  on_schema_object {
    all {
      object_type_plural = "TABLES"
      in_schema          = snowflake_schema.raw.fully_qualified_name
    }
  }
}

resource "snowflake_grant_privileges_to_account_role" "dbt_warehouse_usage" {
  account_role_name = snowflake_account_role.cdebite_dbt_role.name
  privileges        = ["USAGE"]

  on_account_object {
    object_type = "WAREHOUSE"
    object_name = snowflake_warehouse.cdebite_wh.name
  }
}


resource "snowflake_grant_privileges_to_account_role" "dbt_database_usage" {
  account_role_name = snowflake_account_role.cdebite_dbt_role.name
  privileges        = ["USAGE"]

  on_account_object {
    object_type = "DATABASE"
    object_name = snowflake_database.cdebite_db.name
  }
}


resource "snowflake_grant_privileges_to_account_role" "dbt_raw_schema_usage" {
  account_role_name = snowflake_account_role.cdebite_dbt_role.name
  privileges        = ["USAGE"]

  on_schema {
    schema_name = snowflake_schema.raw.fully_qualified_name
  }
}


resource "snowflake_grant_privileges_to_account_role" "dbt_staging_schema_privileges" {
  account_role_name = snowflake_account_role.cdebite_dbt_role.name
  privileges        = ["USAGE", "CREATE TABLE", "CREATE VIEW"]

  on_schema {
    schema_name = snowflake_schema.staging.fully_qualified_name
  }
}


resource "snowflake_grant_privileges_to_account_role" "dbt_intermediate_schema_privileges" {
  account_role_name = snowflake_account_role.cdebite_dbt_role.name
  privileges        = ["USAGE", "CREATE TABLE", "CREATE VIEW"]

  on_schema {
    schema_name = snowflake_schema.intermediate.fully_qualified_name
  }
}


resource "snowflake_grant_privileges_to_account_role" "dbt_marts_schema_privileges" {
  account_role_name = snowflake_account_role.cdebite_dbt_role.name
  privileges        = ["USAGE", "CREATE TABLE", "CREATE VIEW"]

  on_schema {
    schema_name = snowflake_schema.marts.fully_qualified_name
  }
}

resource "snowflake_grant_privileges_to_account_role" "dbt_raw_table_privileges" {
  privileges        = ["SELECT"]
  account_role_name = snowflake_account_role.cdebite_dbt_role.name
  on_schema_object {
    all {
      object_type_plural = "TABLES"
      in_schema          = snowflake_schema.raw.fully_qualified_name
    }
  }

}

resource "snowflake_grant_privileges_to_account_role" "dbt_elementary_schema_privileges" {
  account_role_name = snowflake_account_role.cdebite_dbt_role.name
  privileges        = ["USAGE", "CREATE TABLE", "CREATE VIEW"]

  on_schema {
    schema_name = snowflake_schema.elementary.fully_qualified_name
  }
}
