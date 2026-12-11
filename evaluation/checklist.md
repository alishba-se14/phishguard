# PhishGuard End-to-End & Success Criteria Checklist

## Proposal Success Criteria

| # | Success criterion | Result | Pass/Fail |
|---|---|---|---|
| 1 | Deployed model F1 at least 0.85, phishing recall at least 0.90, and beats the baseline (from `reports/test_metrics.json` and `reports/model_comparison.csv`) | F1 = 0.86125, recall = 0.9374; Random Forest validation F1 = 0.8846 vs Logistic Regression = 0.8673 and Decision Tree = 0.8838. | Pass |
| 2 | Result and warning appear in under 5 seconds | Recorded live response times: Google = 4.7 seconds, account-verification URL = 4.0 seconds, and phishing URL = 3.9 seconds. A related phishing URL took 8.6 seconds. | Partially verified |
| 3 | At least 3 outside testers complete the task without help | Three outside users completed the task without help. All took less than 3 seconds. Two clearly understood the verdict and warning; one showed partial understanding. | Pass |
| 4 | At least 16 of 20 test warnings judged accurate and clear | 10 out of 20 warnings were judged accurate and clear, below the target of 16 out of 20. | Fail |
| 5 | Invalid input or LLM failure shows a clear message or fallback, never a crash | Invalid text, empty input, and a 2,100-character input produced clear validation messages. Built-in fallback warnings were also observed during earlier Gemini connection problems. | Pass with limitation |

## Section 4.3 End-to-End Cases

| # | Case | Exact input | Pass/Fail | Notes |
|---|---|---|---|---|
| 1 | Legitimate URL | `https://www.google.com` | Pass | SAFE verdict, 100% confidence. Response time: 4.7 seconds. |
| 2 | Obvious phishing URL | `http://paypal-secure-login.verify-account.example-bank.com.xyz/update@confirm` | Pass | Likely PHISHING (100% confidence). Response time: 3.9 seconds. Warning identified missing HTTPS, additional subdomain parts, and a dash in the main website name. |
| 3 | Edge case | `bit.ly/3xYzAbC` | Pass with observation | Looks SAFE (85% confidence), response time: 0.8 seconds. Warning identified the shortened link and advised verifying its destination. However, the high SAFE confidence may be misleading because the actual destination is hidden. |
| 4 | Invalid text | `hello how are you`, empty box, 2,100-character string | Pass | Text input displayed: "A link cannot contain spaces. Please paste only the link." Empty input displayed: "Please paste a link first." The 2,100-character input displayed: "That does not look like a web link." |
| 5 | API off (local) | `GEMINI_API_KEY = "INVALID"` + `https://www.google.com` | Partially verified | During earlier Gemini connection problems, PhishGuard displayed its built-in fallback warning. The application has a fallback mechanism, but the exact API-off test using an invalid key was not performed. |