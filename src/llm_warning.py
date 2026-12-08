import time
import streamlit as st
from google import genai
from google.genai import types

from src import config

MODEL = config.GEMINI_MODEL
PROMPT_VERSION = "v1"
_cache: dict = {}

EXPLAIN = {
    "having_IP_Address": "it uses a number address instead of a normal website name",
    "URL_Length": "the link is unusually long",
    "Shortining_Service": "it is a shortened link that hides the real destination",
    "having_At_Symbol": "it contains an '@' symbol, which can hide the real website",
    "double_slash_redirecting": "it has a hidden '//' that can send you somewhere else",
    "Prefix_Suffix": "the site name contains a dash, a trick used to imitate real brands",
    "having_Sub_Domain": "it has many extra parts before the main website name",
    "SSLfinal_State": "it does not use a secure https connection",
    "port": "it uses an unusual network port",
    "HTTPS_token": "the word 'https' is inside the site name to look safe",
}


def build_prompt(url: str, verdict: str, confidence_score: float, top_3_features: list[dict]) -> str:
    lines = [
        f"- {EXPLAIN.get(f['name'], f['name'])} ({'suspicious sign' if f['value'] != 1 else 'normal'})"
        for f in top_3_features
    ]
    return (
        "You write short safety warnings for people with no technical knowledge.\n"
        f"A link checker analysed this link: {url}\n"
        f"Verdict: {verdict} (confidence {confidence_score:.0%}).\n"
        "Facts found in the link text:\n" + "\n".join(lines) + "\n\n"
        "Rules:\n"
        "1. Write EXACTLY two sentences in simple English, no jargon.\n"
        "2. Sentence 1: explain the verdict using only the facts above.\n"
        "3. Sentence 2: tell the person what to do next.\n"
        "4. Never invent facts and never say you are certain.\n"
        "5. Do not repeat the link. Do not use bullet points or formatting."
    )


def fallback_warning(url: str, verdict: str, confidence_score: float, top_3_features: list[dict]) -> str:
    reasons = [EXPLAIN[f["name"]] for f in top_3_features if f["value"] != 1 and f["name"] in EXPLAIN][:2]
    if verdict == "Phishing":
        why = " and ".join(reasons) if reasons else "several parts of its structure match common phishing patterns"
        return (
            f"This link looks suspicious because {why}. "
            "Do not click it or enter any password or payment details, and contact the company through its official app or website if you are unsure."
        )
    return (
        "This link looks normal, but no checker is perfect. "
        "Only continue if you were expecting it, and never share passwords or card details unless you are sure of the site."
    )


def generate_warning(
    url: str,
    verdict: str,
    confidence_score: float,
    top_3_features: list[dict],
    use_cache: bool = True,
) -> dict:
    key = (url, verdict, tuple((f["name"], f["value"]) for f in top_3_features))
    if use_cache and key in _cache:
        return {"text": _cache[key], "source": "cache", "latency_s": 0.0, "error": None}

    t0 = time.perf_counter()
    try:
        client = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"],
            http_options=types.HttpOptions(timeout=8000),
        )
        resp = client.models.generate_content(
            model=MODEL,
            contents=build_prompt(url, verdict, confidence_score, top_3_features),
        )
        text = (resp.text or "").strip()
        if not text:
            raise ValueError("Empty response")
        _cache[key] = text
        return {
            "text": text,
            "source": "llm",
            "latency_s": time.perf_counter() - t0,
            "error": None,
        }
    except Exception as e:
        return {
            "text": fallback_warning(url, verdict, confidence_score, top_3_features),
            "source": "fallback",
            "latency_s": time.perf_counter() - t0,
            "error": type(e).__name__,
        }