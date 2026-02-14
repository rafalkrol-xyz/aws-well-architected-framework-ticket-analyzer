#!/usr/bin/env python3
"""
AWS Bedrock AgentCore Deployment Script

This script handles deployment of the WAPP Ticket Analyzer to AWS Bedrock AgentCore Runtime.

Prerequisites:
    1. AWS CLI configured with appropriate permissions
    2. Docker installed for building container images
    3. ECR repository created (or will be created by this script)

Usage:
    python deploy/deploy_agentcore.py --action [build|push|deploy|all]
    
Actions:
    build   - Build the Docker image
    push    - Push image to ECR
    deploy  - Create/update AgentCore Runtime
    invoke  - Test invoke the deployed agent
    all     - Run build, push, and deploy
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime

# Configuration - Update these for your environment
CONFIG = {
    "image_name": "wapp-ticket-analyzer",
    "image_tag": "latest",
    "ecr_repository": "wapp-ticket-analyzer",
    "agent_runtime_name": "wapp-ticket-analyzer",
    "region": "us-west-2",
    "network_mode": "PUBLIC",
}


def run_command(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess:
    """Run a shell command and handle errors."""
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(
        cmd,
        capture_output=capture,
        text=True,
        check=False
    )
    if result.returncode != 0:
        print(f"Error: Command failed with code {result.returncode}")
        if capture:
            print(f"Stderr: {result.stderr}")
        sys.exit(1)
    return result


def get_aws_account_id() -> str:
    """Get the current AWS account ID."""
    result = run_command(
        ["aws", "sts", "get-caller-identity", "--query", "Account", "--output", "text"],
        capture=True
    )
    return result.stdout.strip()


def get_ecr_uri(account_id: str) -> str:
    """Construct the ECR URI."""
    return f"{account_id}.dkr.ecr.{CONFIG['region']}.amazonaws.com/{CONFIG['ecr_repository']}"


def action_build():
    """Build the Docker image for ARM64."""
    print("\n=== Building Docker Image ===\n")
    
    # Ensure buildx is available
    run_command(["docker", "buildx", "create", "--use"], capture=True)
    
    # Build for ARM64
    run_command([
        "docker", "buildx", "build",
        "--platform", "linux/arm64",
        "-t", f"{CONFIG['image_name']}:{CONFIG['image_tag']}",
        "--load",
        "."
    ])
    
    print("\nImage built successfully!")


def action_push():
    """Push the Docker image to ECR."""
    print("\n=== Pushing to ECR ===\n")
    
    account_id = get_aws_account_id()
    ecr_uri = get_ecr_uri(account_id)
    
    # Create ECR repository if it doesn't exist
    print("Creating ECR repository (if not exists)...")
    subprocess.run([
        "aws", "ecr", "create-repository",
        "--repository-name", CONFIG["ecr_repository"],
        "--region", CONFIG["region"]
    ], capture_output=True)  # Ignore error if exists
    
    # Login to ECR
    print("Logging in to ECR...")
    login_result = subprocess.run([
        "aws", "ecr", "get-login-password",
        "--region", CONFIG["region"]
    ], capture_output=True, text=True, check=True)
    
    subprocess.run([
        "docker", "login",
        "--username", "AWS",
        "--password-stdin",
        f"{account_id}.dkr.ecr.{CONFIG['region']}.amazonaws.com"
    ], input=login_result.stdout, text=True, check=True)
    
    # Tag and push
    full_uri = f"{ecr_uri}:{CONFIG['image_tag']}"
    print(f"Tagging image as {full_uri}...")
    run_command([
        "docker", "tag",
        f"{CONFIG['image_name']}:{CONFIG['image_tag']}",
        full_uri
    ])
    
    print("Pushing image...")
    run_command(["docker", "push", full_uri])
    
    print(f"\nImage pushed to: {full_uri}")
    return full_uri


def action_deploy(container_uri: str | None = None):
    """Deploy to AgentCore Runtime."""
    print("\n=== Deploying to AgentCore Runtime ===\n")
    
    if container_uri is None:
        account_id = get_aws_account_id()
        container_uri = f"{get_ecr_uri(account_id)}:{CONFIG['image_tag']}"
    
    # Check if we need to get/create role ARN
    # For simplicity, we'll construct the expected role ARN
    account_id = get_aws_account_id()
    role_arn = f"arn:aws:iam::{account_id}:role/AgentRuntimeRole"
    
    print(f"Using container URI: {container_uri}")
    print(f"Using role ARN: {role_arn}")
    print(f"Note: Ensure the role '{role_arn}' exists with appropriate permissions.\n")
    
    # Create the deployment script as Python code using boto3
    deploy_code = f'''
import boto3
import json

client = boto3.client('bedrock-agentcore-control', region_name="{CONFIG['region']}")

try:
    response = client.create_agent_runtime(
        agentRuntimeName='{CONFIG['agent_runtime_name']}',
        agentRuntimeArtifact={{
            'containerConfiguration': {{
                'containerUri': '{container_uri}'
            }}
        }},
        networkConfiguration={{"networkMode": "{CONFIG['network_mode']}"}},
        roleArn='{role_arn}'
    )
    
    print("Agent Runtime created successfully!")
    print(f"Agent Runtime ARN: {{response['agentRuntimeArn']}}")
    print(f"Status: {{response['status']}}")
    
except client.exceptions.ConflictException:
    print("Agent Runtime already exists. Updating...")
    # For updates, you would use update_agent_runtime
    response = client.get_agent_runtime(
        agentRuntimeId='{CONFIG['agent_runtime_name']}'
    )
    print(f"Existing Agent Runtime ARN: {{response['agentRuntimeArn']}}")
    
except Exception as e:
    print(f"Deployment failed: {{e}}")
    raise
'''
    
    # Write and execute the deployment
    with open("deploy/_temp_deploy.py", "w") as f:
        f.write(deploy_code)
    
    try:
        run_command(["python", "deploy/_temp_deploy.py"])
    finally:
        import os
        os.remove("deploy/_temp_deploy.py")


def action_invoke():
    """Test invoke the deployed agent."""
    print("\n=== Testing Agent Invocation ===\n")
    
    invoke_code = f'''
import boto3
import json

client = boto3.client('bedrock-agentcore', region_name="{CONFIG['region']}")
account_id = boto3.client('sts').get_caller_identity()['Account']

payload = json.dumps({{
    "ticket": {{
        "id": "TEST-001",
        "title": "Test Architecture",
        "description": "Simple test architecture with EC2 and RDS",
        "requirements": ["High availability", "Low cost"],
        "proposed_services": ["EC2", "RDS", "S3"]
    }}
}})

response = client.invoke_agent_runtime(
    agentRuntimeArn=f"arn:aws:bedrock-agentcore:{CONFIG['region']}:{{account_id}}:runtime/{CONFIG['agent_runtime_name']}",
    runtimeSessionId="test-session-" + "x" * 30,  # Must be 33+ chars
    payload=payload
)

response_body = response['response'].read()
print("Response:")
print(json.dumps(json.loads(response_body), indent=2))
'''
    
    with open("deploy/_temp_invoke.py", "w") as f:
        f.write(invoke_code)
    
    try:
        run_command(["python", "deploy/_temp_invoke.py"])
    finally:
        import os
        os.remove("deploy/_temp_invoke.py")


def main():
    parser = argparse.ArgumentParser(
        description="Deploy WAPP Ticket Analyzer to AWS Bedrock AgentCore"
    )
    parser.add_argument(
        "--action",
        choices=["build", "push", "deploy", "invoke", "all"],
        default="all",
        help="Action to perform"
    )
    parser.add_argument(
        "--region",
        default=CONFIG["region"],
        help="AWS region"
    )
    
    args = parser.parse_args()
    CONFIG["region"] = args.region
    
    print("=" * 60)
    print("WAPP Ticket Analyzer - AgentCore Deployment")
    print("=" * 60)
    print(f"Region: {CONFIG['region']}")
    print(f"Image: {CONFIG['image_name']}:{CONFIG['image_tag']}")
    print(f"Agent Runtime: {CONFIG['agent_runtime_name']}")
    
    if args.action == "build":
        action_build()
    elif args.action == "push":
        action_push()
    elif args.action == "deploy":
        action_deploy()
    elif args.action == "invoke":
        action_invoke()
    elif args.action == "all":
        action_build()
        container_uri = action_push()
        action_deploy(container_uri)
    
    print("\n" + "=" * 60)
    print("Deployment process completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
