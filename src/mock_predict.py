"""MOCK. Same contract as src/predict.py. Replace the import in app.py at integration."""

from src import config
from src.url_features import FEATURE_COLUMNS, extract_features


def _top_triggered_features(feats: dict, k: int = 3) -> list[dict]:
    """Return exactly k {"name", "value"} dicts, suspicious features first."""
    chosen = [col for col in FEATURE_COLUMNS if feats[col] != 1][:k]
    chosen += [col for col in FEATURE_COLUMNS if col not in chosen][: k - len(chosen)]
    return [{"name": col, "value": feats[col]} for col in chosen]


def predict_url(url: str) -> dict:
    """Never raises. Matches Section 4.1 return contract."""
    try:
        feats = extract_features(url)
        bad_count = sum(1 for val in feats.values() if val == -1)
        neutral_count = sum(1 for val in feats.values() if val == 0)

        if bad_count >= 2:
            p_phish = 0.93
        elif bad_count == 1 or neutral_count >= 1:
            p_phish = 0.56
        else:
            p_phish = 0.08

        verdict = "Phishing" if p_phish >= config.PHISHING_THRESHOLD else "Safe"
        return {
            "ok": True,
            "error": None,
            "url": url,
            "verdict": verdict,
            "confidence": round(max(p_phish, 1.0 - p_phish), 4),
            "phishing_probability": round(p_phish, 4),
            "features": feats,
            "top_features": _top_triggered_features(feats, k=3),
        }
    except ValueError as e:
        return {"ok": False, "error": str(e), "url": url}
    except Exception:
        return {"ok": False, "error": "Something went wrong while checking this link.", "url": url}