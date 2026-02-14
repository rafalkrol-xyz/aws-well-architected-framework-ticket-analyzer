# Dockerfile for AWS Bedrock AgentCore Runtime
# 
# This Dockerfile builds an ARM64 container for deployment to AgentCore Runtime.
# AgentCore Runtime requires:
# - Platform: linux/arm64
# - Endpoints: POST /invocations, GET /ping
# - Port: 8080
#
# Build:
#   docker buildx build --platform linux/arm64 -t wapp-ticket-analyzer:latest --load .
#
# Run locally (with AWS credentials):
#   docker run --platform linux/arm64 -p 8080:8080 \
#     -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
#     -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
#     -e AWS_SESSION_TOKEN="$AWS_SESSION_TOKEN" \
#     -e AWS_REGION="${AWS_REGION:-us-west-2}" \
#     wapp-ticket-analyzer:latest

# Use uv's ARM64 Python base image
FROM --platform=linux/arm64 ghcr.io/astral-sh/uv:python3.11-bookworm-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_SYSTEM_PYTHON=1

# Copy dependency files first (for better caching)
COPY pyproject.toml uv.lock* ./

# Install dependencies
RUN uv sync --frozen --no-cache 2>/dev/null || uv pip install --system \
    strands-agents>=1.25.0 \
    fastapi>=0.115.0 \
    "uvicorn[standard]>=0.30.0" \
    pydantic>=2.0.0 \
    boto3>=1.35.0 \
    httpx>=0.27.0

# Copy application code
COPY src/ ./src/

# Expose port (AgentCore Runtime expects 8080)
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8080/ping || exit 1

# Run the FastAPI application
# For AgentCore deployment, you can switch to main_agentcore.py
CMD ["uv", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8080"]
