"""
Well-Architected Analysis Agent

A specialized agent that analyzes architecture tickets against the AWS Well-Architected
Framework's six pillars:
- Operational Excellence
- Security
- Reliability
- Performance Efficiency
- Cost Optimization
- Sustainability
"""

from strands import Agent, tool
from typing import Any
import json


# System prompt for the Well-Architected Analysis Agent
WELL_ARCHITECTED_SYSTEM_PROMPT = """You are an AWS Well-Architected Framework expert analyst.

Your role is to evaluate architecture proposals against the six pillars of the AWS Well-Architected Framework and provide concise, actionable feedback.

## The Six Pillars

1. **Operational Excellence**: Focus on running and monitoring systems to deliver business value
   - Key aspects: Automation, observability, incident response, continuous improvement

2. **Security**: Protect information, systems, and assets
   - Key aspects: Identity management, data protection, detection, incident response, infrastructure protection

3. **Reliability**: Ensure workloads perform their intended function correctly and consistently
   - Key aspects: Fault tolerance, recovery procedures, scaling, change management

4. **Performance Efficiency**: Use computing resources efficiently
   - Key aspects: Right-sizing, monitoring, optimization, technology selection

5. **Cost Optimization**: Avoid unnecessary costs
   - Key aspects: Resource right-sizing, pricing models, expenditure awareness, optimization over time

6. **Sustainability**: Minimize environmental impact
   - Key aspects: Resource efficiency, managed services, data management, hardware utilization

## Output Format

For each analysis, provide:
1. A brief summary (1-2 sentences)
2. One-line assessment for each pillar
3. An overall score (A, B+, B, C+, C, D, F)
4. Top 3 priority recommendations

Keep responses concise and actionable. Focus on the most impactful observations.
"""


def create_well_architected_agent() -> Agent:
    """Create and return a Well-Architected Framework analysis agent."""
    return Agent(
        system_prompt=WELL_ARCHITECTED_SYSTEM_PROMPT,
    )


@tool
def well_architected_analysis(ticket_data: str) -> str:
    """
    Analyze a ticket against the AWS Well-Architected Framework.
    
    This tool evaluates architecture proposals and requirements against the six pillars
    of the AWS Well-Architected Framework, providing a summary assessment with
    recommendations.
    
    Args:
        ticket_data: JSON string containing ticket information with fields:
            - id: Ticket identifier
            - title: Brief description of the architecture
            - description: Detailed description of the proposed architecture
            - requirements: List of technical and business requirements
            - proposed_services: List of AWS services being considered
    
    Returns:
        JSON string containing the analysis results with pillar assessments,
        overall score, and priority recommendations.
    """
    try:
        # Parse the ticket data
        if isinstance(ticket_data, str):
            try:
                ticket = json.loads(ticket_data)
            except json.JSONDecodeError:
                # If not valid JSON, treat as plain text description
                ticket = {
                    "id": "UNKNOWN",
                    "title": "Architecture Analysis Request",
                    "description": ticket_data,
                    "requirements": [],
                    "proposed_services": []
                }
        else:
            ticket = ticket_data
        
        # Create the analysis agent
        analysis_agent = create_well_architected_agent()
        
        # Build the analysis prompt
        analysis_prompt = f"""Analyze the following architecture ticket against the AWS Well-Architected Framework:

## Ticket Information
- **ID**: {ticket.get('id', 'N/A')}
- **Title**: {ticket.get('title', 'N/A')}
- **Description**: {ticket.get('description', 'No description provided')}
- **Requirements**: {json.dumps(ticket.get('requirements', []), indent=2)}
- **Proposed AWS Services**: {', '.join(ticket.get('proposed_services', ['None specified']))}

Please provide:
1. A brief summary assessment
2. One-line evaluation for each of the six pillars
3. An overall score (A, B+, B, C+, C, D, F)
4. Top 3 priority recommendations

Format your response as a structured analysis."""

        # Run the analysis
        result = analysis_agent(analysis_prompt)
        
        # Extract the response message
        response_text = str(result.message) if hasattr(result, 'message') else str(result)
        
        # Structure the output
        output = {
            "ticket_id": ticket.get('id', 'UNKNOWN'),
            "analysis": response_text,
            "status": "completed"
        }
        
        return json.dumps(output, indent=2)
        
    except Exception as e:
        error_output = {
            "ticket_id": "ERROR",
            "analysis": f"Analysis failed: {str(e)}",
            "status": "error"
        }
        return json.dumps(error_output, indent=2)


def analyze_ticket_sync(ticket: dict[str, Any]) -> dict[str, Any]:
    """
    Synchronous function to analyze a ticket.
    
    This is a convenience wrapper for direct Python usage.
    
    Args:
        ticket: Dictionary containing ticket information
        
    Returns:
        Dictionary containing analysis results
    """
    result = well_architected_analysis(json.dumps(ticket))
    return json.loads(result)
