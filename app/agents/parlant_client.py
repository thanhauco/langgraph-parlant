import httpx
import os
from dotenv import load_dotenv

load_dotenv()

class ParlantClient:
    """
    A simple wrapper for Parlant API.
    In a real scenario, this would interact with a running Parlant server.
    For this reference architecture, we'll simulate the behavior.
    """
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url

    async def get_context(self, session_id: str):
        """
        Fetches session context, memory, and applicable guidelines from Parlant.
        """
        # Simulated response from Parlant
        return {
            "persona": "Helpful Support Agent",
            "guidelines": [
                "Always be polite and professional.",
                "Do not provide legal or financial advice.",
                "If unsure, escalate to a human agent."
            ],
            "memory": {
                "user_name": "John Doe",
                "last_interaction": "2025-12-21"
            }
        }

    async def validate_response(self, session_id: str, response_text: str):
        """
        Validates the generated response against Parlant's guidelines.
        """
        # Simulated validation logic
        forbidden_keywords = ["legal advice", "invest", "stock market"]
        for word in forbidden_keywords:
            if word in response_text.lower():
                return {
                    "valid": False,
                    "reason": f"Response contains forbidden topic: {word}"
                }
        
        return {"valid": True}

    async def update_memory(self, session_id: str, interaction_data: dict):
        """
        Updates Parlant's long-term memory for the session.
        """
        # Simulated update
        return {"status": "success"}
