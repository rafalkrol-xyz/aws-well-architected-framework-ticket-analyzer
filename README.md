# WAPP Ticket Analyzer

⚠️ This project is a vibe-coded Proof of Concept (PoC) done within an hour during a Well-Architected Partner Day event in Munich in Feb 2026 ⚠️

⭐ If this repo gets at least 15 stars, I'll work on making it production-ready ⭐

## Overview

AWS Well-Architected Framework ticket analysis system using
[Strands Agents](https://strandsagents.com/latest/) and
[Amazon Bedrock AgentCore](https://aws.amazon.com/bedrock/agentcore/).

This proof-of-concept demonstrates an AI-powered architecture analysis system that:

1. **Receives tickets** simulating Jira/ClickUp requests via curl
2. **Orchestrator Agent** routes requests using the Strands Agents framework
3. **Specialized Analysis Agent** evaluates architectures against the AWS Well-Architected Framework
4. **Outputs analysis** covering all six pillars with recommendations

### Architecture

```
                        ┌─────────────────────────────────────────────────┐
                        │       AWS Bedrock AgentCore Runtime             │
┌────────────┐          │  ┌───────────────────────────────────────────┐  │
│   curl     │──────────┼─▶│         Orchestrator Agent                │  │
│  (ticket)  │          │  │  - Receives ticket payload                │  │
└────────────┘          │  │  - Routes to specialized agent            │  │
                        │  └─────────────────┬─────────────────────────┘  │
                        │                    │                            │
                        │                    ▼                            │
                        │  ┌───────────────────────────────────────────┐  │
                        │  │    Well-Architected Analysis Agent        │  │
                        │  │  - Evaluates 6 pillars                    │  │
                        │  │  - Returns structured analysis            │  │
                        │  └───────────────────────────────────────────┘  │
                        └─────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- AWS credentials configured (for Bedrock model access)
- uv or pip for dependency management

### Installation

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -r requirements.txt
```

### Run Locally

```bash
# Start the server
python src/main.py

# The server will be available at http://localhost:8080
```

### Test with Curl

```bash
# Health check
curl http://localhost:8080/ping

# Analyze a ticket
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "ticket": {
      "id": "ARCH-001",
      "title": "Payment System Microservices",
      "description": "Migrating monolithic payment system to microservices on AWS EKS",
      "requirements": [
        "Handle 10,000 TPS",
        "99.99% uptime SLA",
        "PCI-DSS compliance"
      ],
      "proposed_services": ["EKS", "RDS", "ElastiCache", "API Gateway"]
    }
  }'
```

### Run Test Suite

```bash
# Make test script executable
chmod +x scripts/test_local.sh

# Run all tests
./scripts/test_local.sh all

# Or run specific tests
./scripts/test_local.sh health
./scripts/test_local.sh simple
./scripts/test_local.sh complex
./scripts/test_local.sh security
```

## Project Structure

```
.
├── pyproject.toml              # Project dependencies
├── requirements.txt            # Pip dependencies
├── Dockerfile                  # AgentCore Runtime container
├── src/
│   ├── __init__.py
│   ├── main.py                 # FastAPI entry point
│   ├── main_agentcore.py       # AgentCore SDK entry point
│   └── agents/
│       ├── __init__.py
│       ├── orchestrator.py     # Main orchestrator agent
│       └── well_architected_agent.py  # Specialized analysis agent
├── scripts/
│   └── test_local.sh           # Local testing with curl
└── deploy/
    └── deploy_agentcore.py     # AgentCore deployment script
```

## API Reference

### POST /invocations

Analyze an architecture ticket against the AWS Well-Architected Framework.

**Request Body:**

```json
{
  "ticket": {
    "id": "ARCH-001",
    "title": "Architecture title",
    "description": "Detailed description of the architecture",
    "requirements": ["requirement 1", "requirement 2"],
    "proposed_services": ["S3", "Lambda", "DynamoDB"]
  }
}
```

Or use a direct prompt:

```json
{
  "prompt": "Analyze this architecture: We plan to use EC2 with RDS for our web application..."
}
```

**Response:**

```json
{
  "status": "success",
  "ticket_id": "ARCH-001",
  "analysis": {
    "summary": "Architecture assessment summary...",
    "pillars": {
      "operational_excellence": "Assessment...",
      "security": "Assessment...",
      "reliability": "Assessment...",
      "performance_efficiency": "Assessment...",
      "cost_optimization": "Assessment...",
      "sustainability": "Assessment..."
    },
    "overall_score": "B+",
    "priority_recommendations": [...]
  },
  "timestamp": "2026-02-11T16:30:00.000Z"
}
```

### GET /ping

Health check endpoint.

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2026-02-11T16:30:00.000Z",
  "version": "0.1.0"
}
```

## AWS Well-Architected Framework Pillars

The analysis agent evaluates architectures against all six pillars:

| Pillar | Focus Areas |
|--------|-------------|
| **Operational Excellence** | Automation, observability, incident response, continuous improvement |
| **Security** | Identity management, data protection, detection, infrastructure protection |
| **Reliability** | Fault tolerance, recovery procedures, scaling, change management |
| **Performance Efficiency** | Right-sizing, monitoring, optimization, technology selection |
| **Cost Optimization** | Resource right-sizing, pricing models, expenditure awareness |
| **Sustainability** | Resource efficiency, managed services, environmental impact |

## Deployment to AWS Bedrock AgentCore

### Prerequisites

1. AWS CLI configured with appropriate permissions
2. Docker or container runtime installed
3. ECR repository access

### IAM Role Setup

Create an IAM role `AgentRuntimeRole` with the following policies:

- `AmazonBedrockFullAccess` (or scoped Bedrock permissions)
- ECR pull permissions
- CloudWatch Logs permissions

### Deploy

```bash
# Build, push, and deploy
python deploy/deploy_agentcore.py --action all

# Or step by step:
python deploy/deploy_agentcore.py --action build
python deploy/deploy_agentcore.py --action push
python deploy/deploy_agentcore.py --action deploy

# Test the deployed agent
python deploy/deploy_agentcore.py --action invoke
```

### Docker Build (Manual)

```bash
# Build for ARM64 (required by AgentCore)
docker buildx build --platform linux/arm64 -t wapp-ticket-analyzer:latest --load .

# Run locally with AWS credentials
docker run --platform linux/arm64 -p 8080:8080 \
  -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
  -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
  -e AWS_SESSION_TOKEN="$AWS_SESSION_TOKEN" \
  -e AWS_REGION="${AWS_REGION:-us-west-2}" \
  wapp-ticket-analyzer:latest
```

## Technology Stack

- **[Strands Agents SDK](https://strandsagents.com/)**: Model-driven AI agent framework
- **[AWS Bedrock](https://aws.amazon.com/bedrock/)**: Foundation model hosting (Claude)
- **[AWS Bedrock AgentCore](https://aws.amazon.com/bedrock/agentcore/)**: Serverless agent deployment
- **[FastAPI](https://fastapi.tiangolo.com/)**: HTTP API framework
- **[Pydantic](https://docs.pydantic.dev/)**: Data validation

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AWS_REGION` | AWS region for Bedrock | `us-west-2` |
| `AWS_ACCESS_KEY_ID` | AWS access key | (from AWS config) |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | (from AWS config) |

### Model Configuration

The default model is Claude on Amazon Bedrock. To change the model, modify the agent initialization in `src/agents/well_architected_agent.py`:

```python
from strands.models import BedrockModel

model = BedrockModel(
    model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
    temperature=0.3
)

agent = Agent(
    system_prompt=SYSTEM_PROMPT,
    model=model
)
```

## Extending the System

### Adding New Specialized Agents

1. Create a new agent in `src/agents/`:

```python
from strands import Agent, tool

@tool
def security_analysis(ticket_data: str) -> str:
    """Perform deep security analysis..."""
    agent = Agent(system_prompt=SECURITY_PROMPT)
    return agent(ticket_data)
```

2. Register it with the orchestrator in `src/agents/orchestrator.py`:

```python
from .security_agent import security_analysis

orchestrator = Agent(
    system_prompt=ORCHESTRATOR_PROMPT,
    tools=[well_architected_analysis, security_analysis]
)
```

## Troubleshooting

### Common Issues

**Import errors (strands not found)**
```bash
pip install strands-agents
```

**AWS credential errors**
```bash
aws configure
# Or set environment variables
export AWS_ACCESS_KEY_ID=...
export AWS_SECRET_ACCESS_KEY=...
```

**Model access denied**
- Ensure you have enabled model access in the AWS Bedrock console
- Check that your IAM role has `bedrock:InvokeModel` permissions

**Port 8080 already in use**
```bash
# Use a different port
uvicorn src.main:app --host 0.0.0.0 --port 8081
```

## License

This project is provided as a proof-of-concept for educational purposes.
