from multi_agent.user_agent import UserAgent
from multi_agent.l1.l1_agent import L1Agent
from llm_wrapper import llm  # your LLM abstraction

class Orchestrator:
    def __init__(self):
        self.l1_agent = L1Agent(llm)
        self.user_agent = UserAgent(self.l1_agent)

    def handle_user_query(self, query: str):
        return self.user_agent.handle(query)