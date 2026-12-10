import re

# Each category is a group of phrases that scammers commonly use
RULES = {
    "urgency": ["immediately", "urgent", "within 24 hours", "today only", "last warning", "expire"],
    "authority_impersonation": ["bank", "rbi", "police", "income tax", "customs", "government", "support team"],
    "account_threat": ["blocked", "suspended", "frozen", "arrest", "legal action", "penalty", "fir"],
    "kyc_or_verification": ["kyc", "pan card", "aadhaar", "verify your account", "update your details"],
    "payment_pressure": ["pay", "fee", "deposit", "transfer", "upi", "refund"],
    "sensitive_info_request": ["otp", "pin", "password", "cvv", "card number"],
    "suspicious_link": ["http://", "https://", "bit.ly", "tinyurl", "click here"],
}


def _has_phrase(text: str, phrase: str) -> bool:
    # Match whole words only, so "pan" does not match "panel"
    pattern = r"\b" + re.escape(phrase) + r"\b"
    return re.search(pattern, text) is not None


def analyze_chat_evidence(message: str) -> dict:
    lower = message.lower()
    findings = []

    for category, phrases in RULES.items():
        matched = [p for p in phrases if _has_phrase(lower, p)]
        if matched:
            findings.append({"category": category, "matched_phrases": matched})

    hits = len(findings)
    if hits >= 4:
        risk_level = "High"
    elif hits >= 2:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "risk_level": risk_level,
        "category_count": hits,
        "findings": findings,
    }