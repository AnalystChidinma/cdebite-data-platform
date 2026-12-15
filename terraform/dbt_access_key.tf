resource "aws_iam_access_key" "cdebite_dbt_access_key" {
  user    = aws_iam_user.cdebite_dbt_user.name
  pgp_key = var.pgp_public_key
}

