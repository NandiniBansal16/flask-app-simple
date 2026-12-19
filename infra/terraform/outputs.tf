output "ecr_repository_url" {
  description = "URL of the ECR repository for pushing container images."
  value       = aws_ecr_repository.app.repository_url
}

output "ecs_cluster_name" {
  description = "Name of the ECS cluster."
  value       = aws_ecs_cluster.app.name
}

output "ecs_service_name" {
  description = "Name of the ECS service."
  value       = aws_ecs_service.app.name
}

output "cloudwatch_log_group" {
  description = "CloudWatch Logs group storing container stdout/stderr."
  value       = aws_cloudwatch_log_group.app.name
}
