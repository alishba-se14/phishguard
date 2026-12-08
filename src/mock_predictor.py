"""Mock predictor used before integrating the teammate's trained model in Phase 7."""

from src import config
from src.validation import extract_url_features

# Relative risk weights per URL feature (used only in mock mode)
_FEATURE_WEIGHTS = {
    "having_IP_Address": 0.22,
    "having_At_Symbol": 0.20,
    "Shortining_Service": 0.16,
    "double_slash_redirecting": 0.14,
    "Prefix_Suffix": 0.12,
    "HTTPS_token": 0.12,
    "having_Sub_Domain": 0.10,
    "URL_Length": 0.08,
    "SSLfinal_State": 0.08,
    "port": 0.08,
}

_FRIENDLY_NAMES = {
    "having_IP_Address": "IP address as host",
    "URL_Length": "Link length",
    "Shortining_Service": "Link shortener",
    "having_At_Symbol": "@ symbol in link",
    "double_slash_redirecting": "Extra // redirect",
    "Prefix_Suffix": "Dash in domain",
    "having_Sub_Domain": "Subdomain depth",
    "SSLfinal_State": "HTTPS in link",
    "port": "Non-standard port",
    "HTTPS_token": "HTTPS word inside host",
}


def predict_url(url: str) -> dict:
    """Predict phishing risk from URL text features using config thresholds.

    Returns a dictionary matching the integration contract:
      - verdict: "Phishing", "Safe", or "Not sure"
      - confidence: float in [0.0, 1.0]
      - top_features: list of top 3 feature strings
      - is_mock: True
    """
    features = extract_url_features(url)

    total_weight = sum(_FEATURE_WEIGHTS.values())
    risk_points = 0.0
    contributions: list[tuple[float, str, int]] = []

    for name, value in features.items():
        weight = _FEATURE_WEIGHTS.get(name, 0.05)
        if value == -1:
            risk_points += weight
            contributions.append((weight * 2.0, name, value))
        elif value == 0:
            risk_points += weight * 0.5
            contributions.append((weight * 1.2, name, value))
        else:
            contributions.append((weight * 0.6, name, value))

    phishing_score = min(max(risk_points / total_weight, 0.02), 0.98)

    if phishing_score >= config.PHISHING_THRESHOLD:
        verdict = "Phishing"
        confidence = round(phishing_score, 2)
    elif phishing_score <= config.SAFE_THRESHOLD:
        verdict = "Safe"
        confidence = round(1.0 - phishing_score, 2)
    else:
        verdict = "Not sure"
        confidence = round(1.0 - abs(phishing_score - 0.5) * 2.0, 2)

    contributions.sort(key=lambda item: item[0], reverse=True)
    top_features = [_FRIENDLY_NAMES.get(name, name) for _, name, _ in contributions[:3]]

    return {
        "verdict": verdict,
        "confidence": confidence,
        "top_features": top_features,
        "is_mock": True,
    }


def build_basic_warning(verdict: str, top_features: list[str]) -> str:
    """Create a plain summary before the Phase 6 Gemini explainer is connected."""
    signals = ", ".join(top_features) if top_features else "URL structure"
    if verdict == "Phishing":
        return (
            f"This link shows risky patterns ({signals}). "
            "Do not enter passwords or personal details unless you verify it directly."
        )
    if verdict == "Safe":
        return (
            f"No obvious warning patterns were found when checking {signals}. "
            "Still make sure the domain matches the site you expect before signing in."
        )
    return (
        f"This link has mixed signals ({signals}). "
        "Confirm the sender or visit the official website directly before clicking."
    )