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

#--------------------------------------------------
from multi_agent.sentiment.sentiment_agent import SentimentAgent
#--------------------------------------------------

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
    #l0 = L0Agent(llm, "knowledge_base/it_support_kb.md")
    from pathlib import Path

    KB_PATH = Path(__file__).resolve().parent.parent / "knowledge_base" / "it_support_kb.md"
# --------------------------------------------------    
#  Creation de l-agent anti fraude
# --------------------------------------------------
    from multi_agent.fraud.fraud_agent import FraudAgent
    from multi_agent.compliance.compliance_agent import ComplianceAgent

    fraud = FraudAgent(llm)
    l0 = L0Agent(llm, KB_PATH)
    l1 = L1Agent(llm)
    sentiment = SentimentAgent(llm)
    compliance = ComplianceAgent(llm)
    return fraud, sentiment, compliance, l0, l1

fraud_agent,sentiment_agent, compliance_agent, l0_agent, l1_agent = init_agents()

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

        # ---------------- Fraud ----------------
    with st.spinner("Vérification sécurité..."):
        fraud_result = fraud_agent.analyze(user_query)
        if fraud_result["is_fraud"]:
            st.error("🚨 Alerte sécurité — Message suspect détecté. Traitement bloqué.")
            st.warning(f"Raison : {fraud_result['reason']}")
            st.stop()

    # ---------------- Sentiment ----------------
    with st.spinner("Analyse du sentiment..."):
        sentiment_result = sentiment_agent.analyze(user_query)

    SENTIMENT_ICON = {"positive": "😊", "neutral": "😐", "frustrated": "😟", "angry": "😠"}
    URGENCY_COLOR  = {"low": "🟢", "medium": "🟡", "high": "🔴"}

    col1, col2 = st.columns(2)
    col1.metric("Sentiment", f"{SENTIMENT_ICON.get(sentiment_result['sentiment'], '')} {sentiment_result['sentiment']}")
    col2.metric("Urgence",   f"{URGENCY_COLOR.get(sentiment_result['urgency_level'], '')} {sentiment_result['urgency_level']}")

    # ---------------- L0 ----------------
        # ---------------- L0 ----------------
    with st.spinner("L0 agent analysing..."):
        l0_result = l0_agent.handle(user_query, tone_hint=sentiment_result["tone_hint"])

    if l0_result["decision"] == "answer":
        # Compliance check sur la réponse L0
        with st.spinner("Vérification conformité..."):
            compliance_result = compliance_agent.check(l0_result["response"], user_query)

        RISK_COLOR = {"low": "🟢", "medium": "🟡", "high": "🔴"}
        st.caption(f"{RISK_COLOR.get(compliance_result['risk_level'], '')} Conformité : {'✅ OK' if compliance_result['is_compliant'] else '⚠️ Corrigée'}")

        st.success("Resolved at L0")
        st.markdown(
            f"<div class='response-box'>{compliance_result['corrected_response']}</div>",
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

        # Compliance check sur la réponse L1
        with st.spinner("Vérification conformité L1..."):
            compliance_result = compliance_agent.check(l1_result["technical_analysis"], user_query)

        if l1_result.get("mcp_was_used"):
            st.session_state.mcp_used_requests += 1

        st.markdown("### L1 Diagnosis")
        st.caption(f"{RISK_COLOR.get(compliance_result['risk_level'], '')} Conformité : {'✅ OK' if compliance_result['is_compliant'] else '⚠️ Corrigée'}")
        st.markdown(
            f"<div class='response-box'>{compliance_result['corrected_response']}</div>",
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