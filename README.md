# 🛡️ PhishGuard

Paste a suspicious link and get a **Phishing/Safe** verdict with a short, plain-English reason before you click.

**Live app:** <add link here>

## Features
- Phishing/Safe prediction with a confidence score
- Two-sentence warning that explains why
- Never opens or fetches your link
- Clear messages for bad input, and a fallback warning if the AI is down

## Tech
Python, scikit-learn (Random Forest), Streamlit, Google Gemini

## Run locally
```powershell
git clone https://github.com/<username>/phishguard.git
cd phishguard
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```
Add your key in `.streamlit/secrets.toml`: `GEMINI_API_KEY = "your-key"`

## Dataset
UCI Phishing Websites (Mohammad & McCluskey, 2012), CC BY 4.0.

## Team
Alishba Mehmood, Nawaira Bashir. CS-451 AI, IIU Islamabad.

> Results can be wrong. Do not use for financial or legal decisions.
