# PhishGuard - Gemini Testing

## Purpose
We are testing whether Gemini gives correct and understandable warnings about suspicious URLs.

## Test Results

| No. | Test URL | First Test | Second Test | Same Result? | Notes |
| 1 | https://www.google.com | Accurate and clear | Accurate and clear | Yes | Gemini generated both warnings; 4.1s and 5.5s |
| 2 | https://www.wikipedia.org | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings matched normal features; 2.6s and 2.7s |
| 3 | https://github.com | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings matched normal features; 45.0s and 2.8s; first response exceeded 5-second target |
| 4 | https://www.python.org | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings matched normal features; 2.5s and 2.3s |
| 5 | https://www.microsoft.com | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings gave consistent safety advice; 0.7s and 1.0s |
| 6 | https://www.apple.com | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings gave consistent safety advice; 0.8s and 0.8s |
| 7 | https://www.amazon.com | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings gave consistent safety advice; 0.8s and 0.9s |
| 8 | https://www.mozilla.org | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings gave consistent safety advice; 3.3s and 0.9s |
| 9 | https://www.cloudflare.com | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings gave consistent safety advice; 1.2s and 0.9s |
| 10 | https://www.openai.com | Accurate and clear | Accurate and clear | Yes | Both Gemini warnings gave consistent safety advice; 1.5s and 2.0s |
| 11 | http://192.0.2.1/login | Clear and accurate feature explanation | Clear and accurate feature explanation | Yes | Gemini identified three suspicious features in both warnings; classifier unexpectedly returned SAFE at 87% confidence; 1.1s and 0.8s. Flagged for model review. |
| 12 | http://secure-login.example/verify | Clear and understandable | Clear and understandable | Yes | Gemini explained missing HTTPS and suspicious dash; classifier returned Not sure at 30%; 1.2s and 0.8s. Reserved test domain. |
| 13 | http://paypal-account-check.example/login | Feature explanation clear, but verdict wording misleading | Feature explanation clear, but verdict wording misleading | Yes | Gemini identified missing HTTPS and suspicious dash; however, warning says classified as phishing while app verdict is Not sure (30%); 0.7s and 0.8s. Reserved test domain. |
| 14 | http://bank-update.example/confirm | Feature explanation clear, but verdict wording misleading | Feature explanation clear, but verdict wording misleading | Yes | Gemini identified missing HTTPS and suspicious dash; warning says phishing while app verdict is Not sure (30%); 0.8s and 1.0s. Reserved test domain. |
| 15 | http://free-prize.example/winner | Feature explanation clear, but verdict wording misleading | Feature explanation clear, but verdict wording misleading | Yes | Gemini identified missing HTTPS and suspicious dash; warning calls it a phishing attempt while app verdict is Not sure (30%); 1.1s and 1.5s. Reserved test domain. |
| 16 | http://192.0.2.55/account/login | Accurate and clear | Inaccurate: fallback warning contradicts suspicious features | No | First response used Gemini (0.8s); second used fallback (0.9s). Three suspicious features were present, but fallback claimed no warning signs were identified. Flagged for correction. |
| 17 | http://login.example@192.0.2.10 | Inconsistent: warning acknowledges suspicious features but describes link as mostly safe | Inaccurate: says no warning signs were identified despite listing three suspicious features | No | Both Gemini responses identified missing HTTPS, extra domain parts and IP address, but gave misleading safety wording; 1.0s and 1.7s. Reserved test address. |
| 18 | http://account-verification.example/update | Feature explanation clear, but verdict wording misleading | Feature explanation clear, but verdict wording misleading | Yes | Gemini identified missing HTTPS and suspicious dash; warning says classified as phishing while app verdict is Not sure (30%); 0.8s and 0.7s. Reserved test domain. |
| 19 | http://secure-payment.example/signin | Feature explanation clear, but verdict wording misleading | Feature explanation clear, but verdict wording misleading | Yes | Gemini identified missing HTTPS and suspicious dash; both warnings describe the link as phishing while app verdict is Not sure (30%); 0.8s and 0.7s. Reserved test domain. |
| 20 | http://192.0.2.100/secure/account | Clear feature explanation, but classifier verdict conflicts with three suspicious features | Clear feature explanation, but classifier verdict conflicts with three suspicious features | Yes | Gemini identified missing HTTPS, additional domain parts and IP address in both warnings, but classifier returned SAFE at 87% confidence; 0.8s and 0.9s. Reserved test address. Flagged for model review. |

## Final Results
- Correct and clear warnings: 10 / 20
- Consistent results: 18 / 20
- Average response time: 3.58 seconds
- Errors or fallback messages: 1 fallback message (among 40 generations)
## Gemini Usage and Free-Tier Evaluation

- Configured Gemini model: Gemini 3.5 Flash Lite
- Pricing tier: Free tier
- Requests per minute limit: 15
- Peak requests per minute: 8
- Tokens per minute limit: 250,000
- Peak tokens per minute: 248,440
- Requests per day limit: 500
- Peak requests per day: 44
- Total warning generations tested: 40
- Gemini responses: 39
- Fallback responses: 1
- First-run average response time: 3.58 seconds
- Slowest first-run response: 45 seconds
- First-run tests under 5 seconds: 19/20

One fallback response occurred during the second run of test case 16. Its exact cause was not recorded.

The application was tested using Gemini's free tier. Usage limits are subject to change.