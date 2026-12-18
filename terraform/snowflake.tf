resource "snowflake_database" "cdebite_db" {
  name    = "CDEBITE_DB"
  comment = "Central analytical database for CDEBite"
}

resource "snowflake_schema" "raw" {
  name     = "RAW"
  database = snowflake_database.cdebite_db.name
  comment  = "Raw source data loaded from S3"
}

resource "snowflake_schema" "staging" {
  name     = "STAGING"
  database = snowflake_database.cdebite_db.name
  comment  = "Cleaned and standardised source data"
}

resource "snowflake_schema" "intermediate" {
  name     = "INTERMEDIATE"
  database = snowflake_database.cdebite_db.name
  comment  = "Intermediate business transformations"
}


resource "snowflake_schema" "marts" {
  name     = "MARTS"
  database = snowflake_database.cdebite_db.name
  comment  = "Dimensional models for business analytics"
}

resource "snowflake_schema" "elementary" {
  name     = "ELEMENTARY"
  database = snowflake_database.cdebite_db.name
  comment  = "Data observability, dbt execution metadata and test results"
}

resource "snowflake_warehouse" "cdebite_wh" {
  name                = "CDEBITE_WH"
  warehouse_type      = "STANDARD"
  warehouse_size      = "XSMALL"
  auto_suspend        = 60
  auto_resume         = "true"
  initially_suspended = true

}
