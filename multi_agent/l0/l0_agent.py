# -*- coding: utf-8 -*-

from multi_agent.l0.knowledge_base import KnowledgeBase
from multi_agent.l0.memory import L0Memory


class L0Agent:
    """
    L0Agent – knowledge-first self-service agent.
    NO infrastructure dependencies.
    """

    def __init__(self, llm, kb_path: str):
        self.llm = llm
        self.kb = KnowledgeBase(kb_path)
        self.memory = L0Memory()

    def handle(self, user_query: str) -> dict:
        kb_text = self.kb.get_text()
        memory_hits = self.memory.search(user_query)

        prompt = f"""
You are an L0 support agent.

User question:
{user_query}

Knowledge base:
{kb_text}

Past memory:
{memory_hits}

Rules:
- Answer ONLY if high confidence.
- Otherwise escalate.

Respond in JSON with:
decision: answer | escalate
answer or reason.
"""

        llm_output = self.llm(prompt)
        normalized = llm_output.lower()

        if "decision" in normalized and "answer" in normalized:
            result = {
                "decision": "answer",
                "response": llm_output,
                "confidence": 0.8,
            }
        else:
            result = {
                "decision": "escalate",
                "reason": llm_output,
                "context": {
                    "user_query": user_query,
                    "l0_reasoning": llm_output,
                    "kb_used": True,
                    "memory_matches": memory_hits,
                },
            }

        self.memory.add({
            "query": user_query,
            "decision": result["decision"],
            "response": llm_output,
        })

        return result