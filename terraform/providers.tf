provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "Cloud-Task-Manager"
      Environment = "Portfolio"
      ManagedBy   = "Terraform"
    }
  }
}