#!/bin/bash
# =============================================================================
# Local Testing Script for WAPP Ticket Analyzer
# =============================================================================
#
# This script provides curl commands to test the ticket analysis system locally.
#
# Prerequisites:
#   1. Start the server: python src/main.py
#   2. Ensure AWS credentials are configured for Bedrock access
#
# Usage:
#   ./scripts/test_local.sh [test_name]
#
# Available tests:
#   health    - Check health endpoint
#   simple    - Simple architecture ticket
#   complex   - Complex microservices ticket
#   security  - Security-focused ticket
#   all       - Run all tests
# =============================================================================

set -e

BASE_URL="${BASE_URL:-http://localhost:8080}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# =============================================================================
# Test: Health Check
# =============================================================================
test_health() {
    print_header "Test: Health Check (GET /ping)"
    
    curl -s -X GET "${BASE_URL}/ping" \
        -H "Content-Type: application/json" | jq '.'
    
    echo ""
}

# =============================================================================
# Test: Simple Architecture Ticket
# =============================================================================
test_simple() {
    print_header "Test: Simple Architecture Ticket"
    
    curl -s -X POST "${BASE_URL}/invocations" \
        -H "Content-Type: application/json" \
        -d '{
            "ticket": {
                "id": "ARCH-001",
                "title": "Simple Web Application on AWS",
                "description": "Deploy a static website with a backend API. The frontend will be hosted on S3 with CloudFront CDN. Backend API runs on Lambda with API Gateway.",
                "requirements": [
                    "Handle 1,000 daily active users",
                    "99.9% uptime",
                    "HTTPS required",
                    "Low operational overhead"
                ],
                "proposed_services": ["S3", "CloudFront", "Lambda", "API Gateway", "DynamoDB"]
            }
        }' | jq '.'
    
    echo ""
}

# =============================================================================
# Test: Complex Microservices Ticket
# =============================================================================
test_complex() {
    print_header "Test: Complex Microservices Architecture"
    
    curl -s -X POST "${BASE_URL}/invocations" \
        -H "Content-Type: application/json" \
        -d '{
            "ticket": {
                "id": "ARCH-002",
                "title": "Payment Processing Microservices Migration",
                "description": "Migrating our monolithic payment system to microservices architecture on AWS EKS. The system handles credit card processing, fraud detection, and transaction logging. Currently processes 50,000 transactions per day with plans to scale to 500,000.",
                "requirements": [
                    "Handle 10,000 TPS at peak",
                    "99.99% uptime SLA",
                    "PCI-DSS Level 1 compliance",
                    "End-to-end encryption",
                    "Auto-scaling capabilities",
                    "Multi-region failover",
                    "Real-time fraud detection",
                    "Audit logging for 7 years"
                ],
                "proposed_services": [
                    "EKS",
                    "RDS Aurora PostgreSQL",
                    "ElastiCache Redis",
                    "API Gateway",
                    "Lambda",
                    "SQS",
                    "SNS",
                    "KMS",
                    "Secrets Manager",
                    "CloudWatch",
                    "X-Ray"
                ]
            }
        }' | jq '.'
    
    echo ""
}

# =============================================================================
# Test: Security-Focused Ticket
# =============================================================================
test_security() {
    print_header "Test: Security-Focused Architecture"
    
    curl -s -X POST "${BASE_URL}/invocations" \
        -H "Content-Type: application/json" \
        -d '{
            "ticket": {
                "id": "ARCH-003",
                "title": "Healthcare Data Platform",
                "description": "Building a data platform for processing and storing patient health records. The system will receive data from multiple hospital systems, perform analytics, and provide a dashboard for healthcare providers.",
                "requirements": [
                    "HIPAA compliance",
                    "PHI data encryption at rest and in transit",
                    "Role-based access control",
                    "Audit trail for all data access",
                    "Data retention for 10 years",
                    "Disaster recovery with RPO < 1 hour",
                    "Support for 500 concurrent users"
                ],
                "proposed_services": [
                    "VPC with private subnets",
                    "ECS Fargate",
                    "Aurora MySQL",
                    "S3 with encryption",
                    "AWS HealthLake",
                    "Cognito",
                    "WAF",
                    "CloudTrail",
                    "Config"
                ]
            }
        }' | jq '.'
    
    echo ""
}

# =============================================================================
# Test: Direct Prompt
# =============================================================================
test_prompt() {
    print_header "Test: Direct Prompt Analysis"
    
    curl -s -X POST "${BASE_URL}/invocations" \
        -H "Content-Type: application/json" \
        -d '{
            "prompt": "We are building a real-time analytics dashboard that processes clickstream data from our e-commerce website. Expected volume is 1 million events per hour. We plan to use Kinesis Data Streams, Lambda for processing, and store results in Redshift. The dashboard will be built with QuickSight. What are the potential issues with this architecture?"
        }' | jq '.'
    
    echo ""
}

# =============================================================================
# Main
# =============================================================================
main() {
    case "${1:-all}" in
        health)
            test_health
            ;;
        simple)
            test_simple
            ;;
        complex)
            test_complex
            ;;
        security)
            test_security
            ;;
        prompt)
            test_prompt
            ;;
        all)
            test_health
            test_simple
            test_complex
            test_security
            test_prompt
            ;;
        *)
            echo "Usage: $0 [health|simple|complex|security|prompt|all]"
            exit 1
            ;;
    esac
    
    print_success "Tests completed!"
}

main "$@"
