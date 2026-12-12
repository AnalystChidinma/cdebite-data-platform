
import json

import boto3
import psycopg


AWS_PROFILE = "cdebite"
AWS_REGION = "eu-central-1"
PARAMETER_NAME = "/production/supabase/database/credentials"


def get_database_credentials():
    session = boto3.Session(
        profile_name=AWS_PROFILE,
        region_name=AWS_REGION,
    )

    ssm_client = session.client("ssm")

    response = ssm_client.get_parameter(
        Name=PARAMETER_NAME,
        WithDecryption=True,
    )

    return json.loads(response["Parameter"]["Value"])


def get_postgres_connection():
    credentials = get_database_credentials()

    return psycopg.connect(
        host=credentials["host"],
        dbname=credentials["database_name"],
        user=credentials["username"],
        password=credentials["password"],
        port=5432,
        sslmode="require",
        connect_timeout=10,
    )


def main():
    with get_postgres_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
            result = cursor.fetchone()

            if result == (1,):
                print("PostgreSQL connection successful.")


if __name__ == "__main__":
    main()
