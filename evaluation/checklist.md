# PhishGuard End-to-End & Success Criteria Checklist

## Proposal Success Criteria

| # | Success Criterion | Result | Pass/Fail |
|---|---|---|---|
| 1 | Deployed model F1 at least 0.85, phishing recall at least 0.90, and beats the baseline. | F1 = 0.86125, recall = 0.9374. Random Forest validation F1 = 0.8846 vs Logistic Regression = 0.8673 and Decision Tree = 0.8838. | Pass |
| 2 | Result and warning appear in under 5 seconds. | Recorded live times: Google = 4.7 seconds, account-verification URL = 4.0 seconds, phishing URL = 3.9 seconds. A related phishing URL took 8.6 seconds. | Partially verified |
| 3 | At least 3 outside testers complete the task without help. | Three outside users completed the task without help, all in less than 3 seconds. Two clearly understood the verdict and warning; one showed partial understanding. | Pass |
| 4 | At least 16 of 20 test warnings judged accurate and clear. | 10 out of 20 warnings were judged accurate and clear, below the target. | Fail |
| 5 | Invalid input or LLM failure shows a clear message or fallback, never a crash. | Invalid text, empty input, and a 2,100-character input produced clear validation messages. The built-in fallback warning was displayed when Gemini was unavailable. | Pass |

## Section 4.3 – End-to-End Test Cases

| # | Case | Exact Input | Pass/Fail | Notes |
|---|---|---|---|---|
| 1 | Legitimate URL | `https://www.google.com` | Pass | SAFE verdict, 100% confidence. Response time: 4.7 seconds. |
| 2 | Obvious phishing URL | `http://paypal-secure-login.verify-account.example-bank.com.xyz/update@confirm` | Pass | PHISHING verdict, 100% confidence. Response time: 3.9 seconds. Warning identified missing HTTPS, additional subdomain parts, and a dash in the main website name. |
| 3 | Edge case – shortened URL | `bit.ly/3xYzAbC` | Pass with observation | SAFE verdict, 85% confidence. Response time: 0.8 seconds. Warning identified the shortened link and advised verifying its destination. The actual destination remained hidden. |
| 4 | Invalid inputs | `hello how are you`, empty input, and a 2,100-character string | Pass | Clear validation messages were displayed. Invalid inputs were rejected. |
| 5 | Gemini unavailable / fallback | Gemini unavailable during earlier testing; `https://www.google.com` used for checking | Pass | The application displayed its built-in fallback warning instead of crashing. |

## Evaluation Notes

- The N8 warning accuracy result was below the required target.
- Response time was not consistently below five seconds.
- The shortened URL result should be treated cautiously because the destination was hidden.
- The Gemini fallback test confirmed that the application could still provide a warning when Gemini was unavailable.
- All five end-to-end test cases were completed.