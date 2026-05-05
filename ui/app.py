# -*- coding: utf-8 -*-

import sys
from pathlib import Path
import streamlit as st

# --------------------------------------------------
# Ensure project root is on PYTHONPATH
# --------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT_DIR))

from azure_chat_llm import AzureChatLLM
from multi_agent.l0.l0_agent import L0Agent
from multi_agent.l1.l1_agent import L1Agent

# --------------------------------------------------
# Session metrics
# --------------------------------------------------
if "total_requests" not in st.session_state:
    st.session_state.total_requests = 0
if "mcp_used_requests" not in st.session_state:
    st.session_state.mcp_used_requests = 0

# --------------------------------------------------
# Page config & styling
# --------------------------------------------------
st.set_page_config(
    page_title="Banking Support Assistant",
    page_icon="🏦",
    layout="centered"
)

st.markdown("""
<style>
.issue-box { background:#ffffff; border-left:6px solid #0B5ED7; padding:1.2rem; border-radius:8px; }
.response-box { background:#ffffff; border-left:6px solid #198754; padding:1.2rem; border-radius:8px; }
.escalation-box { background:#fff3cd; border-left:6px solid #ffc107; padding:1.2rem; border-radius:8px; }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Initialize agents ONLY (no MCP here)
# --------------------------------------------------
@st.cache_resource
def init_agents():
    llm = AzureChatLLM()
    l0 = L0Agent(llm, "knowledge_base/it_support_kb.md")
    l1 = L1Agent(llm)
    return l0, l1

l0_agent, l1_agent = init_agents()

# --------------------------------------------------
# UI
# --------------------------------------------------
st.title("🏦 Banking Support Assistant")
st.caption("Tier‑0 self‑service (L0) → Tier‑1 diagnostics (L1, on demand)")
st.divider()

user_query = st.text_area("Describe your issue", height=120)
submit = st.button("Submit")

if submit:
    if not user_query.strip():
        st.warning("Please enter an issue description.")
        st.stop()

    st.session_state.total_requests += 1

    st.markdown("### Your request")
    st.markdown(f"<div class='issue-box'>{user_query}</div>", unsafe_allow_html=True)

    # ---------------- L0 ----------------
    with st.spinner("L0 agent analysing..."):
        l0_result = l0_agent.handle(user_query)

    if l0_result["decision"] == "answer":
        st.success("Resolved at L0")
        st.markdown(
            f"<div class='response-box'>{l0_result['response']}</div>",
            unsafe_allow_html=True
        )
        st.progress(int(l0_result["confidence"] * 100))
    else:
        st.markdown(
            "<div class='escalation-box'>Escalated to L1 for technical diagnostics.</div>",
            unsafe_allow_html=True
        )

        with st.expander("L0 escalation context"):
            st.write(l0_result["reason"])
            st.write("KB used:", l0_result["context"]["kb_used"])
            st.write("Memory matches:", l0_result["context"]["memory_matches"])

        # ---------------- L1 ----------------
        with st.spinner("L1 diagnostics running (MCP may start)..."):
            l1_result = l1_agent.diagnose_from_escalation(l0_result["context"])

        if l1_result.get("mcp_was_used"):
            st.session_state.mcp_used_requests += 1

        st.markdown("### L1 Diagnosis")
        st.markdown(
            f"<div class='response-box'>{l1_result['technical_analysis']}</div>",
            unsafe_allow_html=True
        )
        st.progress(int(l1_result["confidence"] * 100))

        mcp = l1_result["mcp_control"]

        if mcp["status"] in ("running", "started"):
            st.success("🟢 MCP active")
        else:
            st.error("🔴 MCP unavailable")

        if mcp.get("shutdown", {}).get("status") == "stopped":
            st.caption("🔁 MCP shut down after diagnostics")

# --------------------------------------------------
# Metrics
# --------------------------------------------------
if st.session_state.total_requests > 0:
    pct = (
        100
        * (st.session_state.total_requests - st.session_state.mcp_used_requests)
        / st.session_state.total_requests
    )

    st.divider()
    st.subheader("System Metrics")
    st.metric("Requests resolved without MCP", f"{pct:.1f} %")