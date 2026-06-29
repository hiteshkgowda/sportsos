# Terraform

**Owner:** DevOps
**Purpose:** Infrastructure-as-Code for cloud deployments (AWS, later phase).

## Status

Placeholder — populated in the Scale phase (architecture.md §10).

## Planned structure

```
terraform/
├── environments/
│   ├── staging/
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── terraform.tfvars.example
│   └── production/
│       ├── main.tf
│       ├── variables.tf
│       └── terraform.tfvars.example
│
└── modules/
    ├── vpc/          # VPC, subnets, security groups
    ├── rds/          # PostgreSQL (RDS Aurora Serverless v2)
    ├── elasticache/  # Redis (ElastiCache)
    ├── ecs/          # ECS Fargate (API + Celery workers)
    ├── s3/           # Object storage (media)
    ├── cloudfront/   # CDN for frontend + media
    └── iam/          # IAM roles with least-privilege
```

## Conventions (when populated)

- One `terraform.tfvars.example` per environment — never commit real `.tfvars`.
- State stored in S3 backend with DynamoDB locking.
- All resources are tagged with `project=sportsos`, `environment=<env>`.
- Scope isolation (ADR-0003) maps to resource-level IAM policies and VPC segmentation.
