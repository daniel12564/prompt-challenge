# AWS Deployment Plan for Django Prompt Service

This document outlines a robust, scalable, and secure architecture for deploying the Django Prompt Service on Amazon Web Services (AWS). The architecture is designed to be serverless where possible (using AWS Fargate), highly available, and cost-effective.

## 1. Architecture Diagram

![Architecture Diagram](arch_diagram.png)

## 2. Core AWS Services

### 2.1. Compute: AWS ECS with Fargate
-   Fargate is a serverless compute engine for containers. It allows us to run our Docker container (`web`) without managing EC2 instances. AWS handles the underlying infrastructure.
-   **Setup:**
    -   Define an **ECS Cluster**.
    -   Create **Task Definition**: for the `web` service (running `daphne`).
    -   Create **ECS Service** based on ther task definitions. The `web` service will be connected to the Application Load Balancer.
    -   **Auto Scaling:** Configure the service to scale based on CPU/Memory utilization to handle variable loads.

### 2.2. Database: AWS RDS for PostgreSQL
-   A fully managed relational database service. It automates backups, provides high availability with Multi-AZ deployments, and simplifies scaling.
-   **Setup:**
    -   Provision a PostgreSQL instance on RDS.
    -   Place it in a **private subnet** within our VPC for security. Only the ECS tasks will have network access to it.
    -   Use **AWS Secrets Manager** to store the database credentials and inject them securely into the ECS tasks at runtime, instead of using environment variables directly.

### 2.3. Caching & Message Broker: AWS ElastiCache for Redis
-   A managed Redis service for Django's caching backend and for the Django Channels channel layer.
-   **Setup:**
    -   Provision a Redis cluster in ElastiCache.
    -   Like RDS, place it in a **private subnet**.
    -   Use **AWS Secrets Manager** to store the redis URL and inject it securely into the ECS tasks at runtime, instead of using environment variables directly.

### 2.4. Networking: VPC & Application Load Balancer (ALB)
-   **VPC (Virtual Private Cloud):** Creates a logically isolated section of the AWS Cloud.
    -   **Public Subnets:** For the ALB.
    -   **Private Subnets:** For ECS tasks, RDS, and ElastiCache to prevent direct public access.
    -   **NAT Gateway:** Allows services in private subnets to access the internet (e.g., for calling the OpenAI API) without being publicly exposed.
-   **ALB:**
    -   Distributes incoming HTTP/HTTPS traffic across multiple `web` container instances.
    -   Handles **SSL termination** using AWS Certificate Manager (ACM).
    -   Supports **WebSockets** natively, which is essential for our application.

### 2.5. Container Registry: Amazon ECR (Elastic Container Registry)
-   A fully-managed Docker container registry that makes it easy to store, manage, and deploy Docker container images. It's deeply integrated with ECS.
-   **Setup:** Create a private ECR repository to store the application's Docker image.


## 3. CI/CD Pipeline with GitHub Actions

The `cd.yml` workflow would be modified to manage the deployment pipeline.

## 4. Logging and Monitoring

-   **Logging:** Configure Django to output structured (JSON) logs. ECS tasks running on Fargate can be configured to send their `stdout`/`stderr` streams directly to **AWS CloudWatch Logs**. This centralizes all application logs.
- Another option for the logs, metrics, and traces is send them to a 3rd party services like Graphana, Prometheus or Datadog via an additional Opentelemtry collector service. An additional ECS service running Prometheus could be set up too.

## 5. Vector Database: ChromaDB in Production

-   **Option 1 (Self-Hosted on ECS/EC2):**
    -   Run the official ChromaDB Docker image as a separate service in ECS or on a dedicated EC2 instance.
-   **Option 2 (Managed Vector Database):**
    -   **Recommended for production.** Offload the management to a specialized service, for example **Pinecone**.
