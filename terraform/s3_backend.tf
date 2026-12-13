terraform {
  backend "s3" {
    bucket       = "cdebite-terraform-state"
    key          = "production/terraform.tfstate"
    use_lockfile = true
    region       = "eu-central-1"
    profile      = "cdebite-infra"
  }
}
