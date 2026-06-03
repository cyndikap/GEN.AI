# -*- coding: utf-8 -*-

import os
from dotenv import load_dotenv

load_dotenv()

FRAUD_PATTERNS = [
    "mot de passe", "password", "code otp", "code secret", "pin",
    "numéro de carte", "card number", "cvv", "date d'expiration",
    "je suis conseiller", "je suis agent", "i am your advisor",
    "virement urgent", "urgent transfer", "compte bloqué",
    "cliquez sur ce lien", "click this link", "vérifiez votre compte",
    "verify your account", "suspicion de fraude", "fraud detected"
]


class FraudAgent:
    """
    FraudAgent — détecte les patterns suspects avant traitement L0.
    """

    def __init__(self, llm):
        self.llm = llm

    def analyze(self, user_query: str) -> dict:
        # Vérification rapide par mots-clés
        query_lower = user_query.lower()
        keyword_hit = any(pattern in query_lower for pattern in FRAUD_PATTERNS)

        # Analyse LLM pour les cas ambigus
        llm_output = self.llm(f"""
Tu es un agent de détection de fraude bancaire.

Analyse le message suivant et détermine s'il contient :
- Une tentative de phishing
- Une usurpation d'identité
- Une demande d'informations sensibles (mot de passe, code OTP, numéro de carte)
- Une pression ou urgence artificielle suspecte

Message : {user_query}

Réponds uniquement en JSON :
{{
  "is_fraud": true | false,
  "risk_level": "low" | "medium" | "high",
  "reason": "explication courte"
}}
""")

        is_fraud = keyword_hit or "\"is_fraud\": true" in llm_output.lower()

        risk_level = "low"
        if "\"risk_level\": \"high\"" in llm_output.lower():
            risk_level = "high"
        elif "\"risk_level\": \"medium\"" in llm_output.lower():
            risk_level = "medium"

        return {
            "is_fraud": is_fraud,
            "risk_level": risk_level,
            "reason": llm_output,
            "keyword_triggered": keyword_hit,
        }
