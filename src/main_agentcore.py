"""
AgentCore Runtime Entry Point

This module provides the entry point for deployment to AWS Bedrock AgentCore Runtime
using the bedrock-agentcore SDK.

Usage:
    python src/main_agentcore.py
    
Note: Requires bedrock-agentcore package:
    pip install bedrock-agentcore
"""

import os
import sys
import json
from typing import Any

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from bedrock_agentcore.runtime import BedrockAgentCoreApp
    AGENTCORE_AVAILABLE = True
except ImportError:
    AGENTCORE_AVAILABLE = False
    print("Warning: bedrock-agentcore not installed. Using fallback mode.")

from src.agents.orchestrator import process_ticket


# =============================================================================
# AgentCore Application
# =============================================================================

if AGENTCORE_AVAILABLE:
    app = BedrockAgentCoreApp()

    @app.entrypoint
    def invoke(payload: dict[str, Any]) -> dict[str, Any]:
        """
        Main entry point for AgentCore Runtime invocations.
        
        Args:
            payload: Dictionary containing ticket data or prompt
            
        Returns:
            Analysis results dictionary
        """
        # Handle different payload formats
        if "ticket" in payload:
            result = process_ticket(payload)
        elif "prompt" in payload:
            # Convert prompt to ticket format
            ticket_payload = {
                "ticket": {
                    "id": "PROMPT-AGENTCORE",
                    "title": "Direct Prompt Analysis",
                    "description": payload["prompt"],
                    "requirements": payload.get("requirements", []),
                    "proposed_services": payload.get("proposed_services", [])
                }
            }
            result = process_ticket(ticket_payload)
        else:
            # Treat entire payload as ticket data
            result = process_ticket({"ticket": payload})
        
        return result


    if __name__ == "__main__":
        app.run()

else:
    # Fallback: Run the FastAPI server
    if __name__ == "__main__":
        print("bedrock-agentcore not available. Starting FastAPI server instead.")
        from src.main import run_server
        run_server()
