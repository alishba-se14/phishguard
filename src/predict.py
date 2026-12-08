from pathlib import Path
import joblib
import pandas as pd
from src.url_features import FEATURE_COLUMNS, extract_features

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "phishguard_rf.pkl"
PHISHING_THRESHOLD = 0.25
_model = None

def _get_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model

def top_triggered_features(feats: dict, importances: dict, k: int = 3) -> list[dict]:
    """Suspicious features (value != 1) ranked by global importance.
    If fewer than k are suspicious, fills with the most important normal ones."""
    ranked = sorted(FEATURE_COLUMNS, key=lambda c: importances[c], reverse=True)
    chosen = [c for c in ranked if feats[c] != 1][:k]
    chosen += [c for c in ranked if c not in chosen][: k - len(chosen)]
    return [{"name": c, "value": feats[c]} for c in chosen]

def predict_url(url: str) -> dict:
    """Never raises. See Section 4 for the return contract."""
    try:
        if isinstance(url, str):
            if any(ch.isspace() for ch in url.strip()):
                raise ValueError("A link cannot contain spaces. Please paste only the link.")
            if "." not in url:
                raise ValueError("That does not look like a web link.")
        feats = extract_features(url)
        model = _get_model()
        row = pd.DataFrame([feats], columns=FEATURE_COLUMNS)
        p_phish = float(model.predict_proba(row)[0][list(model.classes_).index(1)])
        verdict = "Phishing" if p_phish >= PHISHING_THRESHOLD else "Safe"
        importances = dict(zip(FEATURE_COLUMNS, model.feature_importances_))
        return {
            "ok": True, "error": None, "url": url, "verdict": verdict,
            "confidence": round(p_phish if verdict == "Phishing" else 1 - p_phish, 4),
            "phishing_probability": round(p_phish, 4),
            "features": feats,
            "top_features": top_triggered_features(feats, importances),
        }
    except ValueError as e:
        return {"ok": False, "error": str(e), "url": url}
    except Exception:
        return {"ok": False, "error": "Something went wrong while checking this link.", "url": url}