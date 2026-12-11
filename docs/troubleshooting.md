# PhishGuard Quick Troubleshooting Guide

This document describes common development, model integration, API, and deployment problems, their likely causes, and suggested solutions.

| Problem | Likely Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'src'` | Command executed from the wrong directory or script not run from the project root. | Open the terminal in the `phishguard` folder and run commands using the appropriate `python -m src...` format. |
| `ModuleNotFoundError` for a package | Required package is missing or the virtual environment is not active. | Activate `.venv` and install the required packages using `pip install -r requirements.txt`. |
| Model fails to load or gives a version warning | Different scikit-learn versions between development environments. | Check that both environments use compatible versions listed in `requirements.txt`. Retrain only if necessary before final evaluation. |
| `KeyError: 'GEMINI_API_KEY'` | Missing API secret or Streamlit started from the wrong directory. | Create `.streamlit/secrets.toml` with the correct API key and start Streamlit from the project root. The application should use its fallback warning if Gemini is unavailable. |
| Warnings always come from the built-in template | Invalid API key, exhausted quota, API connection issue, or incorrect model name. | Check the API key in Google AI Studio, verify the selected model, and check quota availability. |
| Inconsistent or misleading warning | Generated warning does not match the application's displayed verdict or detected features. | Ensure warning generation uses the confidence-adjusted application verdict and relevant detected features. |
| `AssertionError` in `data_prep.py` | Column names do not match the dataset's actual columns. | Print `list(df.columns)` and correct `FEATURE_COLUMNS` to match the dataset. |
| Git push rejected | Local branch is behind its remote branch or has conflicting changes. | Fetch or pull the appropriate branch, resolve conflicts if needed, and push again. |
| Streamlit Cloud build fails | Missing package or incompatible package version in `requirements.txt`. | Compare the deployment dependencies with the project's requirements and correct missing or incompatible versions. |

## Project-Specific Observations

- Gemini connection and quota problems can cause the application to use built-in fallback warnings.
- Some warning outputs showed inconsistencies with the displayed verdict during evaluation.
- Response times varied across tests, with one warning generation taking 45 seconds during the 20-prompt evaluation.
- The shortened URL test produced a high SAFE confidence even though the warning identified the hidden destination as a risk.

These observations are documented to support future debugging and improvement.