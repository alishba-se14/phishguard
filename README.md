# 🛡️ PhishGuard

Paste a suspicious link and get a **Phishing/Safe** verdict with a short, plain-English reason before you click.

**Live app:** <add-your-streamlit-cloud-url>

## Features
- Phishing/Safe prediction with a confidence score and top 3 link signals
- Two-sentence plain-English warning (with a built-in fallback if AI is unavailable)
- Never opens or fetches your link
- Clear validation messages for invalid input and recent checks history

# PhishGuard

A phishing URL detection application that uses a trained Random Forest model and Google Gemini to provide understandable security warnings.

## Live Application

Try PhishGuard here: https://phishguard-hlcp2khefgz3dqdpw647qd.streamlit.app/

## Tech
Python 3.11, scikit-learn (Random Forest), Streamlit, Google Gemini (`google-genai`)

## Run locally
```powershell
git clone https://github.com/alishba-se14/phishguard.git
cd phishguard
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py