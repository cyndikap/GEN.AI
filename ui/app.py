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
from multi_agent.sentiment.sentiment_agent import SentimentAgent
from multi_agent.compliance.compliance_agent import ComplianceAgent

# --------------------------------------------------
# Session state
# --------------------------------------------------
if "total_requests" not in st.session_state:
    st.session_state.total_requests = 0
if "mcp_used_requests" not in st.session_state:
    st.session_state.mcp_used_requests = 0
if "messages" not in st.session_state:
    st.session_state.messages = []

# --------------------------------------------------
# Page config
# --------------------------------------------------
st.set_page_config(
    page_title="Banking Support Assistant",
    page_icon="🏦",
)

# --------------------------------------------------
# Initialize agents
# --------------------------------------------------
@st.cache_resource
def init_agents():
    llm = AzureChatLLM()
    from multi_agent.fraud.fraud_agent import FraudAgent

    KB_PATH = Path(__file__).resolve().parent.parent / "knowledge_base" / "it_support_kb.md"

    fraud      = FraudAgent(llm)
    sentiment  = SentimentAgent(llm)
    compliance = ComplianceAgent(llm)
    l0         = L0Agent(llm, KB_PATH)
    l1         = L1Agent(llm)

    return fraud, sentiment, compliance, l0, l1

fraud_agent, sentiment_agent, compliance_agent, l0_agent, l1_agent = init_agents()

# --------------------------------------------------
# Sidebar
# --------------------------------------------------
with st.sidebar:
    logo_path = Path(__file__).resolve().parent / "capgemini_image_logo.jpg"
    if logo_path.exists():
        st.image(str(logo_path), use_container_width=True)

    st.header("🏦 Banking Support Assistant")
    st.divider()
    st.subheader("📊 Métriques")

    if st.session_state.total_requests > 0:
        pct = (
            100
            * (st.session_state.total_requests - st.session_state.mcp_used_requests)
            / st.session_state.total_requests
        )
        st.metric("Requêtes totales", st.session_state.total_requests)
        st.metric("Résolues sans MCP", f"{pct:.1f} %")
    else:
        st.caption("Aucune requête pour le moment.")

# --------------------------------------------------
# Main
# --------------------------------------------------
st.title("Assistant Support Bancaire")

SENTIMENT_ICON = {"positive": "😊", "neutral": "😐", "frustrated": "😟", "angry": "😠"}
URGENCY_COLOR  = {"low": "🟢", "medium": "🟡", "high": "🔴"}
RISK_COLOR     = {"low": "🟢", "medium": "🟡", "high": "🔴"}

# Afficher l'historique conversationnel
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Input
if user_query := st.chat_input("Décrivez votre problème..."):

    with st.chat_message("user"):
        st.markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})

    st.session_state.total_requests += 1

    with st.chat_message("assistant"):

        # ---------------- Fraud ----------------
        with st.spinner("🛡️ Vérification sécurité..."):
            fraud_result = fraud_agent.analyze(user_query)

        if fraud_result["is_fraud"]:
            msg = "🚨 **Alerte sécurité** — Message suspect détecté. Traitement bloqué."
            st.error(msg)
            st.session_state.messages.append({"role": "assistant", "content": msg})
            st.stop()

        # ---------------- Sentiment ----------------
        with st.spinner("🧠 Analyse du sentiment..."):
            sentiment_result = sentiment_agent.analyze(user_query)

        col1, col2 = st.columns(2)
        col1.metric(
            "Sentiment",
            f"{SENTIMENT_ICON.get(sentiment_result['sentiment'], '')} {sentiment_result['sentiment']}"
        )
        col2.metric(
            "Urgence",
            f"{URGENCY_COLOR.get(sentiment_result['urgency_level'], '')} {sentiment_result['urgency_level']}"
        )

        # ---------------- L0 ----------------
        with st.spinner("🤖 Agent L0 en cours..."):
            l0_result = l0_agent.handle(user_query, tone_hint=sentiment_result["tone_hint"])

        if l0_result["decision"] == "answer":

            # ---------------- Compliance L0 ----------------
            with st.spinner("⚖️ Vérification conformité..."):
                compliance_result = compliance_agent.check(l0_result["response"], user_query)

            st.caption(
                f"{RISK_COLOR.get(compliance_result['risk_level'], '')} "
                f"Conformité : {'✅ OK' if compliance_result['is_compliant'] else '⚠️ Corrigée'}"
            )
            st.success("✅ Résolu par L0")
            st.markdown(compliance_result["corrected_response"])
            st.progress(int(l0_result["confidence"] * 100))
            response_text = compliance_result["corrected_response"]

        else:
            st.warning("⚠️ Escalade vers L1 pour diagnostic technique...")

            with st.expander("Contexte d'escalade L0"):
                st.write(l0_result["reason"])
                st.write("KB utilisée :", l0_result["context"]["kb_used"])
                st.write("Mémoire :", l0_result["context"]["memory_matches"])

            # ---------------- L1 ----------------
            with st.spinner("🔧 Diagnostic L1 (MCP peut démarrer)..."):
                l1_result = l1_agent.diagnose_from_escalation(l0_result["context"])

            # ---------------- Compliance L1 ----------------
            with st.spinner("⚖️ Vérification conformité L1..."):
                compliance_result = compliance_agent.check(l1_result["technical_analysis"], user_query)

            if l1_result.get("mcp_was_used"):
                st.session_state.mcp_used_requests += 1

            st.caption(
                f"{RISK_COLOR.get(compliance_result['risk_level'], '')} "
                f"Conformité : {'✅ OK' if compliance_result['is_compliant'] else '⚠️ Corrigée'}"
            )
            st.markdown("### 🔧 Diagnostic L1")
            st.markdown(compliance_result["corrected_response"])
            st.progress(int(l1_result["confidence"] * 100))

            mcp = l1_result["mcp_control"]
            if mcp["status"] in ("running", "started"):
                st.success("🟢 MCP actif")
            else:
                st.error("🔴 MCP indisponible")
            if mcp.get("shutdown", {}).get("status") == "stopped":
                st.caption("🔁 MCP arrêté après diagnostic")

            response_text = compliance_result["corrected_response"]

        # ---------------- Feedback ----------------
        st.feedback("thumbs", key=f"feedback_{st.session_state.total_requests}")
        st.session_state.messages.append({"role": "assistant", "content": response_text})
