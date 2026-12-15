resource "aws_iam_user" "cdebite_dbt_user" {
  name = "cdebite-dbt"

  tags = {
    team        = var.team
    environment = var.environment
    managed_by  = var.managed_by
    service     = "IAM"
  }
}

resource "aws_iam_policy" "cdebite_dbt_policy" {
  name = "cdebite-dbt-policy"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = [
          "ssm:GetParameter"
        ]
        Effect   = "Allow"
        Resource = "arn:aws:ssm:eu-central-1:522814708069:parameter/cdebite/production/snowflake/dbt/private_key"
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

resource "aws_iam_user_policy_attachment" "cdebite_dbt" {
  user       = aws_iam_user.cdebite_dbt_user.name
  policy_arn = aws_iam_policy.cdebite_dbt_policy.arn
}

