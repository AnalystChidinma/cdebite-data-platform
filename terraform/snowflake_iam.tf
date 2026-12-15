resource "aws_iam_role" "snowflake_role" {
  name = "cdebite-snowflake-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::740021355567:user/cyzf2000-s"
        }
        Condition = {
          StringEquals = {
            "sts:ExternalId" = "NC58936_SFCRole=331_IlcmGJFDwgDIpY2oB7zV5uhJb40="
          }
        }
      }
    ]
  })

  tags = {
    team        = var.team
    environment = var.environment
    managed_by  = var.managed_by
    service     = "IAM"
  }
}

resource "aws_iam_policy" "snowflake_policy" {
  name        = "cdebite-snowflake-policy"
  description = "Allows Snowflake to read raw data from S3"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:GetObjectVersion"
        ]
        Resource = "arn:aws:s3:::cdebite-s3-data-lake/raw/*"
      },
      {
        Effect = "Allow"
        Action = [
          "s3:ListBucket"
        ]
        Resource = "arn:aws:s3:::cdebite-s3-data-lake"
        Condition = {
          StringLike = {
            "s3:prefix" = ["raw/*"]
          }
        }
      },
      {
        Effect   = "Allow"
        Action   = "s3:GetBucketLocation"
        Resource = "arn:aws:s3:::cdebite-s3-data-lake"
      }
    ]
  })

  tags = {
    team        = var.team
    environment = var.environment
    managed_by  = var.managed_by
    service     = "IAM"
  }
}


resource "aws_iam_role_policy_attachment" "snowflake_attachment" {
  role       = aws_iam_role.snowflake_role.name
  policy_arn = aws_iam_policy.snowflake_policy.arn
}



