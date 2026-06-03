# -*- coding: utf-8 -*-

from typing import Dict, Any
import requests

from rag_layer import LogRAG
from multi_agent.infrastructure.mcp_control_agent import MCPControlAgent


class L1Agent:
    """
    L1Agent – technical diagnostics.
    Owns MCP lifecycle.
    """

    def __init__(self, llm):
        self.llm = llm
        self.rag = LogRAG()
        self.mcp_control = MCPControlAgent()

    def diagnose_from_escalation(self, l0_context: Dict[str, Any]) -> Dict[str, Any]:
        user_query = l0_context["user_query"]

        mcp_status = self.mcp_control.ensure_running()

        if mcp_status["status"] == "failed":
            fallback = self.llm(f"""
User issue: {user_query}

The diagnostic infrastructure is unavailable. Based on the issue description alone,
provide a helpful first-level response and recommended next steps.
Respond in the same language as the user's issue.
""")
            return {
                "summary": "Diagnostics unavailable",
                "technical_analysis": fallback,
                "confidence": 0.4,
                "related_logs": [],
                "mcp_control": mcp_status,
                "mcp_was_used": False,
            }

        try:
            self.rag.incremental_refresh()
            logs = self.rag.search(user_query, top_k=5)
            evidence = True
        except requests.exceptions.RequestException:
            logs = []
            evidence = False

        prompt = f"""
User issue:
{user_query}

Logs:
{logs if evidence else "Unavailable"}

Provide diagnosis and next steps. Respond in the same language as the user's issue.
"""

        analysis = self.llm(prompt)

        shutdown_info = self.mcp_control.shutdown()

        return {
            "summary": "Diagnosis completed" if evidence else "Diagnosis limited",
            "technical_analysis": analysis,
            "confidence": 0.85 if evidence else 0.4,
            "related_logs": [l["log"]["id"] for l in logs],
            "mcp_control": {**mcp_status, "shutdown": shutdown_info},
            "mcp_was_used": True,
        }