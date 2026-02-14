"""
Orchestrator Agent

The main agent that receives incoming ticket requests and routes them to
the appropriate specialized agent. Uses the "Agents as Tools" pattern from
Strands Agents SDK.

This orchestrator:
1. Receives ticket payloads from external systems (simulated Jira/ClickUp)
2. Determines the type of analysis needed
3. Delegates to the Well-Architected Analysis Agent
4. Returns structured analysis results
"""

from strands import Agent
from typing import Any
import json

from .well_architected_agent import well_architected_analysis


# System prompt for the Orchestrator Agent
ORCHESTRATOR_SYSTEM_PROMPT = """You are an intelligent ticket routing and analysis orchestrator.

Your role is to:
1. Receive architecture tickets from external systems (Jira, ClickUp, etc.)
2. Extract relevant information from the ticket
3. Route the ticket to the appropriate analysis tool
4. Return the analysis results in a structured format

## Available Tools

- **well_architected_analysis**: Analyzes architecture proposals against the AWS Well-Architected Framework's six pillars (Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, Sustainability)

## Instructions

When you receive a ticket:
1. Parse the ticket data to understand the architecture being proposed
2. Call the well_architected_analysis tool with the ticket information
3. Return the analysis results to the user

Always use the well_architected_analysis tool for any architecture-related tickets.
Format the ticket data as a JSON string when calling the tool.
"""


def create_orchestrator_agent() -> Agent:
    """
    Create and return the orchestrator agent with the Well-Architected
    analysis tool attached.
    
    Returns:
        Configured Agent instance ready to process tickets
    """
    return Agent(
        system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
        tools=[well_architected_analysis],
    )


def process_ticket(payload: dict[str, Any]) -> dict[str, Any]:
    """
    Process an incoming ticket payload.
    
    This is the main entry point for ticket processing. It creates an
    orchestrator agent and processes the ticket through it.
    
    Args:
        payload: Dictionary containing the ticket data. Expected structure:
            {
                "ticket": {
                    "id": "ARCH-001",
                    "title": "...",
                    "description": "...",
                    "requirements": [...],
                    "proposed_services": [...]
                }
            }
            
    Returns:
        Dictionary containing the analysis results
    """
    try:
        # Extract ticket from payload
        ticket = payload.get("ticket", payload)
        
        # Create the orchestrator agent
        orchestrator = create_orchestrator_agent()
        
        # Build the prompt for the orchestrator
        prompt = f"""Please analyze the following architecture ticket:

{json.dumps(ticket, indent=2)}

Use the well_architected_analysis tool to evaluate this architecture against the AWS Well-Architected Framework."""

        # Process through the orchestrator
        result = orchestrator(prompt)
        
        # Extract the response
        response_text = str(result.message) if hasattr(result, 'message') else str(result)
        
        # Try to parse any JSON in the response
        try:
            # Look for JSON in the response
            import re
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                analysis_data = json.loads(json_match.group())
            else:
                analysis_data = {"raw_analysis": response_text}
        except json.JSONDecodeError:
            analysis_data = {"raw_analysis": response_text}
        
        return {
            "status": "success",
            "ticket_id": ticket.get("id", "UNKNOWN"),
            "analysis": analysis_data
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "ticket_id": payload.get("ticket", {}).get("id", "UNKNOWN")
        }


async def process_ticket_async(payload: dict[str, Any]) -> dict[str, Any]:
    """
    Async version of process_ticket for use with FastAPI.
    
    Args:
        payload: Dictionary containing the ticket data
        
    Returns:
        Dictionary containing the analysis results
    """
    # For now, delegate to sync version
    # In production, this would use async agent invocation
    return process_ticket(payload)
