
"""Gemini-powered safety warnings for PhishGuard."""

import re
import time

import streamlit as st
from google import genai
from google.genai import types

from src import config


MODEL = config.GEMINI_MODEL
PROMPT_VERSION = "v5"

_cache: dict = {}


EXPLAIN = {
    "having_IP_Address": "it uses a number address instead of a normal website name",
    "URL_Length": "the link is unusually long",
    "Shortining_Service": "it is a shortened link that hides the real destination",
    "having_At_Symbol": "it contains an '@' symbol, which can hide the real website",
    "double_slash_redirecting": "it has an unusual double slash that may redirect visitors",
    "Prefix_Suffix": "the main website name contains a dash",
    "having_Sub_Domain": "it has additional parts before the main website name",
    "SSLfinal_State": "it does not use a secure HTTPS connection",
    "port": "it uses an unusual network port",
    "HTTPS_token": "the word 'https' appears inside the website name",
}


def _verdict_kind(verdict: str) -> str:
    """Identify the classifier verdict."""

    value = str(verdict).strip().lower()

    if "not sure" in value or "uncertain" in value:
        return "uncertain"

    if "phishing" in value or "phish" in value:
        return "phishing"

    if "safe" in value:
        return "safe"

    return "uncertain"


def _get_feature_reasons(
    top_3_features: list[dict],
) -> list[str]:
    """Get explanations for suspicious features."""

    reasons = []

    for feature in top_3_features:
        name = feature.get("name", "")
        value = int(feature.get("value", 1))

        if value != 1 and name in EXPLAIN:
            reasons.append(EXPLAIN[name])

    return reasons


def _feature_sentence(
    top_3_features: list[dict],
) -> str:
    """Create a sentence from verified feature results."""

    reasons = _get_feature_reasons(top_3_features)

    if not reasons:
        return "The listed checks did not detect these warning signs."

    if len(reasons) == 1:
        return f"The detected warning sign is that {reasons[0]}."

    return (
        "The detected warning signs are that "
        + ", and that ".join(reasons[:-1])
        + ", and that "
        + reasons[-1]
        + "."
    )


def build_prompt(
    url: str,
    verdict: str,
    confidence_score: float,
    top_3_features: list[dict],
) -> str:
    """Ask Gemini for a short explanation of verified features."""

    lines = []

    for feature in top_3_features:
        name = feature["name"]
        value = int(feature["value"])
        explanation = EXPLAIN.get(name, name)

        status = (
            "NORMAL"
            if value == 1
            else "SUSPICIOUS"
        )

        lines.append(f"- {explanation}: {status}")

    return f"""
You are a cybersecurity assistant.

Explain these verified URL features in simple English.

URL: {url!r}

Classifier verdict: {verdict}
Confidence: {confidence_score:.0%}

Verified features:
{chr(10).join(lines)}

Rules:
- Do not decide whether the link is safe or phishing.
- Do not change or repeat the classifier verdict.
- Do not invent any feature.
- Do not describe normal features as suspicious.
- Explain only the suspicious features.
- If there are no suspicious features, say no listed warning signs were detected.
- Do not repeat the URL.
- Write one short sentence only.
- Do not include headings or bullet points.
"""


def _final_warning(
    verdict: str,
    confidence_score: float,
    top_3_features: list[dict],
) -> str:
    """
    Build the final warning using Python-controlled verdict wording.
    Gemini cannot change the classifier verdict.
    """

    kind = _verdict_kind(verdict)
    feature_sentence = _feature_sentence(top_3_features)

    if kind == "phishing":
        return (
            "The checker classified this link as phishing. "
            + feature_sentence
            + " Do not open it or enter personal information; "
            "contact the organization through its official website."
        )

    if kind == "uncertain":
        return (
            "The checker is not sure whether this link is safe. "
            + feature_sentence
            + " Treat it cautiously and verify it with the sender "
            "through another trusted method."
        )

    return (
        "The checker classified this link as safe, but this does "
        "not guarantee that it is completely safe. "
        + feature_sentence
        + " Verify unexpected links before opening them."
    )


def fallback_warning(
    url: str,
    verdict: str,
    confidence_score: float,
    top_3_features: list[dict],
) -> str:
    """Return the built-in warning if Gemini is unavailable."""

    return _final_warning(
        verdict,
        confidence_score,
        top_3_features,
    )


def generate_warning(
    url: str,
    verdict: str,
    confidence_score: float,
    top_3_features: list[dict],
    use_cache: bool = True,
) -> dict:
    """
    Generate a feature explanation using Gemini.

    Python always controls the final verdict wording.
    Gemini cannot change Safe, Not sure, or Phishing.
    """

    key = (
        url,
        verdict,
        confidence_score,
        PROMPT_VERSION,
        MODEL,
        tuple(
            (f["name"], int(f["value"]))
            for f in top_3_features
        ),
    )

    if use_cache and key in _cache:
        return {
            "text": _cache[key],
            "source": "gemini",
            "latency_s": 0.0,
            "error": None,
            "cached": True,
        }

    t0 = time.perf_counter()

    try:
        api_key = str(
            st.secrets["GEMINI_API_KEY"]
        ).strip()

        if not api_key:
            raise ValueError("GEMINI_API_KEY is empty.")

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=30000
            ),
        )

        response = client.models.generate_content(
            model=MODEL,
            contents=build_prompt(
                url,
                verdict,
                confidence_score,
                top_3_features,
            ),
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=100,
            ),
        )

        explanation = (
            response.text or ""
        ).strip()

        if not explanation:
            raise ValueError(
                "Gemini returned an empty response."
            )

        # Build the final result with Python-controlled verdict.
        final_text = _final_warning(
            verdict,
            confidence_score,
            top_3_features,
        )

        # Cache only successfully generated Gemini explanations.
        _cache[key] = final_text

        return {
            "text": final_text,
            "source": "gemini",
            "latency_s": time.perf_counter() - t0,
            "error": None,
            "cached": False,
        }

    except Exception as e:
        return {
            "text": fallback_warning(
                url,
                verdict,
                confidence_score,
                top_3_features,
            ),
            "source": "fallback",
            "latency_s": time.perf_counter() - t0,
            "error": f"{type(e).__name__}: {e}",
            "cached": False,
        }
