variable "aws_region" {
  description = "AWS region to deploy ECS resources into."
  type        = string
  default     = "ap-south-1"
}

variable "app_name" {
  description = "Base name for ECR, ECS, IAM, and CloudWatch resources."
  type        = string
  default     = "flask-app-simple"
}

variable "environment" {
  description = "Deployment environment label (dev, staging, production)."
  type        = string
  default     = "production"
}

variable "container_port" {
  description = "Container port exposed by Gunicorn."
  type        = number
  default     = 8080
}

variable "cpu" {
  description = "Fargate task CPU units."
  type        = number
  default     = 256
}

variable "memory" {
  description = "Fargate task memory in MiB."
  type        = number
  default     = 512
}

variable "desired_count" {
  description = "Desired number of running ECS tasks."
  type        = number
  default     = 2
}

variable "vpc_id" {
  description = "VPC ID where the ECS service security group will be created."
  type        = string
}

variable "subnet_ids" {
  description = "List of subnet IDs for Fargate tasks."
  type        = list(string)
}

variable "log_retention_days" {
  description = "CloudWatch Logs retention period in days."
  type        = number
  default     = 14
}
