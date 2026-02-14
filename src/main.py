"""
Main Entry Point for Ticket Analysis System

This module provides two modes of operation:
1. Local development: FastAPI server with /invocations and /ping endpoints
2. AgentCore Runtime: Using bedrock-agentcore SDK (when deployed)

Usage:
    Local development:
        python src/main.py
        
    Or with uvicorn:
        uvicorn src.main:app --host 0.0.0.0 --port 8080
"""

import os
import sys
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.orchestrator import process_ticket


# =============================================================================
# Pydantic Models
# =============================================================================

class TicketData(BaseModel):
    """Model for ticket information."""
    id: str = "UNKNOWN"
    title: str = ""
    description: str = ""
    requirements: list[str] = []
    proposed_services: list[str] = []


class InvocationRequest(BaseModel):
    """Request model for /invocations endpoint."""
    ticket: TicketData | None = None
    prompt: str | None = None  # Alternative: direct prompt


class InvocationResponse(BaseModel):
    """Response model for /invocations endpoint."""
    status: str
    ticket_id: str
    analysis: dict[str, Any]
    timestamp: str


class HealthResponse(BaseModel):
    """Response model for /ping endpoint."""
    status: str
    timestamp: str
    version: str


# =============================================================================
# FastAPI Application
# =============================================================================

app = FastAPI(
    title="WAPP Ticket Analyzer",
    description="AWS Well-Architected Framework ticket analysis system using Strands Agents",
    version="0.1.0"
)


@app.get("/ping", response_model=HealthResponse)
async def ping() -> HealthResponse:
    """
    Health check endpoint (required for AgentCore Runtime).
    
    Returns:
        HealthResponse with current status
    """
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(timezone.utc).isoformat(),
        version="0.1.0"
    )


@app.post("/invocations", response_model=InvocationResponse)
async def invoke(request: InvocationRequest) -> InvocationResponse:
    """
    Main invocation endpoint for ticket analysis (required for AgentCore Runtime).
    
    Accepts ticket data and returns Well-Architected Framework analysis.
    
    Args:
        request: InvocationRequest containing ticket data or prompt
        
    Returns:
        InvocationResponse with analysis results
    """
    try:
        # Build payload from request
        if request.ticket:
            payload = {"ticket": request.ticket.model_dump()}
        elif request.prompt:
            # Handle direct prompt input
            payload = {
                "ticket": {
                    "id": "PROMPT-" + datetime.now().strftime("%Y%m%d%H%M%S"),
                    "title": "Direct Prompt Analysis",
                    "description": request.prompt,
                    "requirements": [],
                    "proposed_services": []
                }
            }
        else:
            raise HTTPException(
                status_code=400,
                detail="Request must contain either 'ticket' or 'prompt' field"
            )
        
        # Process the ticket through the orchestrator
        result = process_ticket(payload)
        
        return InvocationResponse(
            status=result.get("status", "unknown"),
            ticket_id=result.get("ticket_id", "UNKNOWN"),
            analysis=result.get("analysis", {}),
            timestamp=datetime.now(timezone.utc).isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "WAPP Ticket Analyzer",
        "version": "0.1.0",
        "description": "AWS Well-Architected Framework ticket analysis system",
        "endpoints": {
            "POST /invocations": "Submit ticket for analysis",
            "GET /ping": "Health check",
        },
        "documentation": "/docs"
    }


# =============================================================================
# Entry Point
# =============================================================================

def run_server(host: str = "0.0.0.0", port: int = 8080):
    """Run the FastAPI server."""
    print(f"Starting WAPP Ticket Analyzer on {host}:{port}")
    print(f"API Documentation: http://{host}:{port}/docs")
    print(f"Health Check: http://{host}:{port}/ping")
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()
