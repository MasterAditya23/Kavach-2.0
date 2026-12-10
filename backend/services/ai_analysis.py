import json

from services.gemini import ask_gemini

PROMPT_TEMPLATE = """
You are a fraud-analysis assistant helping Indian users stay safe.
You are given EVIDENCE that was already extracted by reliable tools.
Do NOT invent facts that are not in the evidence.
Explain what the evidence means and recommend a safe action.

Input type: {input_type}
Evidence (JSON):
{evidence}

Return ONLY a JSON object with these keys:
- "risk_level": "Low", "Medium" or "High"
- "category": a short label such as "Phishing", "Bank KYC scam", "Suspicious app" or "Likely safe"
- "explanation": 2 to 3 simple sentences in plain English
- "recommended_action": one clear sentence telling the user what to do
"""


def explain_evidence(input_type: str, evidence: dict) -> dict:
    """Ask Gemini to explain the evidence. Falls back to rules if Gemini fails."""
    prompt = PROMPT_TEMPLATE.format(
        input_type=input_type,
        evidence=json.dumps(evidence, ensure_ascii=False, indent=2),
    )
    try:
        raw = ask_gemini(prompt)
        result = json.loads(raw)
        if "risk_level" not in result or "explanation" not in result:
            raise ValueError("Gemini reply is missing required fields")
        result["source"] = "gemini"
        return result
    except Exception:
        return fallback_explanation(evidence)


def fallback_explanation(evidence: dict) -> dict:
    """Rule-based explanation used when Gemini is unavailable."""
    risk = evidence.get("risk_level", "Low")
    count = len(evidence.get("findings", []))

    if count == 0:
        explanation = "Our rule checks found no warning signs. This does not guarantee the content is safe."
    else:
        explanation = (
            f"Our rule checks found {count} warning sign(s). "
            "The AI explanation is unavailable right now, so this summary is rule-based."
        )

    actions = {
        "High": "Do not click, install, pay, or share any details. Verify through the official app or website.",
        "Medium": "Be careful. Confirm the source through official channels before you act.",
        "Low": "No major warning signs found, but stay cautious with unknown senders.",
    }

    return {
        "risk_level": risk,
        "category": "Rule-based result",
        "explanation": explanation,
        "recommended_action": actions.get(risk, "Stay cautious."),
        "source": "fallback",
    }