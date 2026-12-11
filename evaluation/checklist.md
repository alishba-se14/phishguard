# PhishGuard End-to-End & Success Criteria Checklist

## Proposal Success Criteria

| # | Success criterion | Result | Pass/Fail |
|---|---|---|---|
| 1 | Deployed model F1 at least 0.85, phishing recall at least 0.90, and beats the baseline (from `reports/test_metrics.json` and `reports/model_comparison.csv`) | | |
| 2 | Result and warning appear in under 5 seconds | | |
| 3 | At least 3 outside testers complete the task without help | | |
| 4 | At least 16 of 20 test warnings judged accurate and clear | | |
| 5 | Invalid input or LLM failure shows a clear message or fallback, never a crash | | |

## Section 4.3 End-to-End Cases

| # | Case | Exact input | Pass/Fail | Notes |
|---|---|---|---|---|
| 1 | Legitimate URL | `https://www.google.com` | | |
| 2 | Obvious phishing URL | `http://paypal-secure-login.verify-account.example-bank.com.xyz/update@confirm` | | |
| 3 | Edge case | `bit.ly/3xYzAbC` | | |
| 4 | Invalid text | `hello how are you`, empty box, 2,100-char string | | |
| 5 | API off (local) | `GEMINI_API_KEY = "INVALID"` + `https://www.google.com` | | |