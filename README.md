# 🛡️ PhishGuard

# PhishGuard: Phishing Link Checker with Plain-Language Warnings

**Course:** CS-451 Artificial Intelligence, IIU Islamabad. **Instructor:** Dr. Ahmad Mustafa.
**Track:** B (Product Development).
**Team:** Alishba Mehmood (4698-FOC/BSSE/F 23, team lead), Nawaira Bashir (4681-FOC/BSSE/F 23).

**Live demo:** https://lw9chtvsxxpk23ixcvctxp.streamlit.app

## Problem

Non-technical people receive suspicious links by SMS, WhatsApp and email. They cannot tell whether a link is safe or why it looks suspicious. PhishGuard lets the user paste a link, see a Phishing or Safe prediction, and read a two-sentence plain-English reason before clicking. The app never opens or fetches the submitted link.

## How it works

1. `src/validation.py` checks the input (empty, too long, spaces, non-web schemes).
2. `src/url_features.py` computes 10 features from the link text only.
3. `src/predict.py` loads the saved Random Forest (`models/phishguard_rf.pkl`) and returns a verdict, a confidence and the top 3 suspicious features.
4. `src/llm_warning.py` sends those features to Google Gemini (free tier) to write a two-sentence warning. If the LLM fails, a built-in template is used.
5. `app.py` is the Streamlit interface.

## Model summary

- **Intended use:** a quick check of a link by a non-technical user. It is not a guarantee. Do not use it for financial or legal decisions.
- **Training data:** UCI Phishing Websites dataset (Mohammad and McCluskey, 2012), CC BY 4.0. 11,055 rows, 30 pre-computed features, 44.3% phishing. No personal data.
- **Features used by the app:** 10 URL-only features (having_IP_Address, URL_Length, Shortining_Service, having_At_Symbol, double_slash_redirecting, Prefix_Suffix, having_Sub_Domain, SSLfinal_State, port, HTTPS_token).
- **Model:** Random Forest (200 trees, seed 42), decision threshold 0.25 chosen on validation data. Baseline: Logistic Regression.
- **Split:** stratified 70/15/15, seed 42, test set used once.

| Result | Value |
|---|---|
| Test precision | 0.797 |
| Test recall (phishing) | 0.937 |
| Test F1 | 0.861 |
| Test confusion [tn, fp, fn, tp] | [748, 176, 46, 689] |
| Baseline (Logistic Regression, URL-only, validation) F1 / recall | 0.867 / 0.845 |
| Random Forest, all 30 features, validation F1 (comparison only) | 0.965 |

Full tables are in `reports/` (`model_comparison.csv`, `tuning_results.csv`, `test_metrics.json`, `eda_summary.txt`).

## Known limits

- The dataset is from the 2015 era and may not match current phishing links.
- Only 10 URL-only features are used. The 30-feature model is much better, but the app cannot compute those features from a link.
- SSLfinal_State is an approximation: we only check whether the link starts with https.
- The model was trained on the dataset's pre-computed values, while the app computes features with our own text rules. On a small set of 28 recent links, the model caught 5 of 12 phishing-style links (all 16 safe links were correct). Those labels were partly unverified (SMS links and made-up examples).
- The low threshold (0.25) gives more false alarms (176 on the test set) in exchange for fewer missed phishing links (46).
- LLM warnings can be wrong. The app shows a notice about this.

## Setup and run (Windows PowerShell, Python 3.11)

```
git clone https://github.com/alishba-se14/phishguard.git
cd phishguard
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` with your own free key from Google AI Studio (never commit this file):

```
GEMINI_API_KEY = "your-key-here"
```

Run the app:

```
python -m streamlit run app.py
```

Without a key the app still works and shows template warnings.

Run the tests:

```
python -m pip install pytest
python -m pytest tests -q
```

## Reproduce the model

The dataset file is in `data/raw/`. Run from the repository root:

```
python -m src.eda
python -m src.train
```

`src/final_test.py` is the single run on the test set. Do not rerun it after changing anything, because that would be tuning on the test set. `src/error_analysis.py` produces the error logs in `reports/`.

## Repository layout

- `app.py`, `assets/`, `content/`: the Streamlit app
- `src/`: validation, features, prediction, LLM warning, training code
- `models/`: the saved model
- `data/`: dataset README, raw file, recent-links check set
- `reports/`: metrics, comparison tables, error logs
- `docs/`: weekly log and feature rules
- `evaluation/`: LLM test and user test records
- `tests/`: unit tests

## Data credit

Mohammad, R. and McCluskey, L. (2012). Phishing Websites. UCI Machine Learning Repository. Licence: CC BY 4.0. See `data/README.md`.

## AI-use statement

Tools: Claude (Anthropic) and Google Gemini.
- Claude was used for setup guidance, debugging help, drafting and reviewing code, checking numbers, and drafting parts of the report. The team read, ran and tested the code, and can explain it.
- Google Gemini (free tier) is part of the product: it writes the warning text shown to the user.
- All results come from code the team ran. Nothing was invented.