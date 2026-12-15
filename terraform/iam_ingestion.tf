resource "aws_iam_user" "cdebite_user" {
  name = "cdebite-ingestion"

  tags = {
    team        = var.team
    environment = var.environment
    managed_by  = var.managed_by
    service     = "IAM"
  }
}

resource "aws_iam_policy" "cdebite_ingestion_policy" {
  name        = "cdebite-ingestion-policy"
  description = "Allows CDEBite ingestion pipelines to access raw data and application parameters"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = [
          "s3:ListBucket",
          "s3:GetBucketLocation",
        ]
        Effect   = "Allow"
        Resource = "arn:aws:s3:::cdebite-s3-data-lake"
      },
      {
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:AbortMultipartUpload",
        ]
        Effect   = "Allow"
        Resource = "arn:aws:s3:::cdebite-s3-data-lake/raw/*"
      },
      {
        Action = [
          "ssm:GetParameter",
          "ssm:GetParameters",
        ]
        Effect = "Allow"
        Resource = [
          "arn:aws:ssm:eu-central-1:522814708069:parameter/cdebite/production/google_sheets/service_account",
          "arn:aws:ssm:eu-central-1:522814708069:parameter/cdebite/production/snowflake/ingestion/private_key"
        ]
      },
    ]
  })

  tags = {
    team        = var.team
    environment = var.environment
    managed_by  = var.managed_by
    service     = "IAM"
  }
}

resource "aws_iam_user_policy_attachment" "cdebite_ingestion" {
  user       = aws_iam_user.cdebite_user.name
  policy_arn = aws_iam_policy.cdebite_ingestion_policy.arn
}
