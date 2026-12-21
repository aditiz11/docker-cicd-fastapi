# Application URL
output "application_url" {
  description = "Public URL of the FastAPI application"
  value       = "http://${aws_lb.app.dns_name}"
}

# Load balancer DNS name
output "load_balancer_dns" {
  description = "DNS name of the Application Load Balancer"
  value       = aws_lb.app.dns_name
}

# ECR repository URL
output "ecr_repository_url" {
  description = "Private ECR repository URL"
  value       = aws_ecr_repository.app.repository_url
}

# ECS cluster name
output "ecs_cluster_name" {
  description = "ECS cluster name"
  value       = aws_ecs_cluster.main.name
}

# DynamoDB table name
output "dynamodb_table_name" {
  description = "DynamoDB table name"
  value       = aws_dynamodb_table.tasks.name
}