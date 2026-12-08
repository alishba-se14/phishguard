# PhishGuard URL-Only Feature Rules

Only these 10 columns from the UCI Phishing Websites dataset can be computed from the link text alone, because the app never opens or fetches the submitted link.

| # | Exact column name | How we compute it from the URL text | -1 (phishing-like) | 0 | 1 (normal) |
|---|---|---|---|---|---|
| 1 | `having_IP_Address` | host is a number like `185.23.4.9` | IP used | not used | normal name |
| 2 | `URL_Length` | length of the full URL text | more than 75 | 54 to 75 | fewer than 54 |
| 3 | `Shortining_Service` | host is in our shortener list | shortener | not used | not a shortener |
| 4 | `having_At_Symbol` | `@` appears in the URL | present | not used | absent |
| 5 | `double_slash_redirecting` | last `//` sits after character position 7 | yes | not used | no |
| 6 | `Prefix_Suffix` | a `-` appears in the host name | present | not used | absent |
| 7 | `having_Sub_Domain` | dots in host after removing a leading `www.` | 3 or more | 2 | 1 or fewer |
| 8 | `SSLfinal_State` | **approximation:** URL scheme only | not https | not used | https |
| 9 | `port` | explicit port other than 80 or 443 | unusual port | not used | none or standard |
| 10 | `HTTPS_token` | the word `https` inside the host name | present | not used | absent |

**Honest limit to write in the report:** in the real dataset, `SSLfinal_State` also checks the certificate issuer and age. We can only see whether the link starts with `https`, so column 8 is an approximation. If recall on your recent-links check collapses, remove `SSLfinal_State` from `FEATURE_COLUMNS` and retrain. Nothing else changes.