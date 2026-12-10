import re
from urllib.parse import urlparse

URL_SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy"}
SUSPICIOUS_TLDS = {".xyz", ".top", ".tk", ".ml", ".ga", ".cf", ".gq", ".click", ".zip"}
BAIT_WORDS = ["login", "verify", "secure", "update", "kyc", "bank", "wallet", "reward", "prize", "free"]


def analyze_url(raw: str) -> dict:
    text = raw.strip()
    findings = []

    # Add a scheme if missing, so we can read the host
    candidate = text if "://" in text else "http://" + text
    parsed = urlparse(candidate)
    host = (parsed.hostname or "").lower()

    if not host or "." not in host:
        findings.append("Does not look like a normal web address")
        return {"url": text, "host": host, "risk_level": "Medium", "findings": findings}

    if parsed.scheme == "http":
        findings.append("Uses unencrypted http (no padlock protection)")

    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host):
        findings.append("Uses a raw IP address instead of a domain name")

    if host in URL_SHORTENERS:
        findings.append("Uses a URL shortener, which hides the real destination")

    if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
        findings.append("Uses a domain extension often seen in scam sites")

    if "@" in text:
        findings.append("Contains '@', which can hide the real destination")

    if host.count(".") >= 4:
        findings.append("Has many subdomains, a common disguise trick")

    bait = [word for word in BAIT_WORDS if word in text.lower()]
    if bait:
        findings.append("Contains urgent or bait words: " + ", ".join(bait))

    if len(findings) >= 3:
        risk_level = "High"
    elif findings:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {"url": text, "host": host, "risk_level": risk_level, "findings": findings}