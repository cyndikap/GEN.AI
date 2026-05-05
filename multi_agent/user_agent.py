# multi_agent/user_agent.py

from typing import Dict, Any
from multi_agent.l1.l1_agent  import L1Agent


class UserAgent:
    """
    User Agent:
    - Entry point for user queries
    - Delegates to L1Agent for diagnosis
    - Could be extended for multi-turn conversations
    """

    def __init__(self, l1_agent: L1Agent):
        self.l1_agent = l1_agent

    def handle(self, query: str) -> Dict[str, Any]:
        """
        Handle user query by delegating to L1Agent
        """
        return self.l1_agent.diagnose(query)
