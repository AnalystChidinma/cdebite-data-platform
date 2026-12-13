resource "aws_s3_bucket" "cdebite_bucket" {
  bucket        = "cdebite-s3-data-lake"
  force_destroy = false

  tags = {
    Team        = var.team
    Environment = var.environment
    Managed_by  = var.managed_by
    service     = "S3"
    region      = var.region

  }
}

resource "aws_s3_bucket_versioning" "versioning_cdebite_s3_bucket" {
  bucket = aws_s3_bucket.cdebite_bucket.id
  versioning_configuration {
    status = "Enabled"
  }
}