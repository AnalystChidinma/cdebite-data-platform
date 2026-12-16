import json


def get_ssm_parameter(ssm_client, parameter_name):
    """Retrieve parameter value from AWS SSM Parameter Store."""

    response = ssm_client.get_parameter(
        Name=parameter_name,
        WithDecryption=True
    )

    return response["Parameter"]["Value"]


def get_ssm_json_parameter(ssm_client, parameter_name):
    """Retrieve and deserialize a JSON parameter from AWS SSM."""

    parameter_value = get_ssm_parameter(
        ssm_client,
        parameter_name
    )

    return json.loads(parameter_value)

def upload_parquet_to_s3(s3_client, dataframe, bucket_name, object_key):
    """Convert a DataFrame to Parquet and upload it to S3."""

    parquet_data = dataframe.to_parquet(
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    s3_client.put_object(
        Bucket=bucket_name,
        Key=object_key,
        Body=parquet_data
    )