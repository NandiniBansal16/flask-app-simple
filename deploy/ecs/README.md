# AWS ECS Fargate Deployment

Templates for deploying `flask-app-simple` on AWS ECS Fargate behind an Application Load Balancer (ALB).

## Placeholders to Replace

Before registering the templates, replace:

- `<ACCOUNT_ID>` — Your 12-digit AWS account ID
- `<AWS_REGION>` — Target AWS region (for example, `us-east-1` or `ap-south-1`)
- `<SUBNET_ID_1>`, `<SUBNET_ID_2>` — VPC subnets for the ECS service
- `<SECURITY_GROUP_ID>` — Security group allowing inbound TCP `8080` from the ALB
- `<TARGET_GROUP_ARN>` — ALB target group ARN with health check path `/health`

## Deploy Commands

```bash
# 1. Create CloudWatch log group (one-time)
aws logs create-log-group --log-group-name /ecs/flask-app-simple --region <AWS_REGION>

# 2. Register task definition
aws ecs register-task-definition --cli-input-json file://deploy/ecs/task-definition.json

# 3. Create service (first time)
aws ecs create-service --cli-input-json file://deploy/ecs/service.json

# 4. Update an existing service with a new revision
aws ecs update-service \
  --cluster flask-app-cluster \
  --service flask-app-simple-service \
  --force-new-deployment
```
