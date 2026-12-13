\# PhishGuard Weekly Log



CS-451 Artificial Intelligence, Track B. Alishba Mehmood (team lead, data and modelling) and Nawaira Bashir (evaluation and application). Dates are the Monday each week starts. Commit dates below are the actual GitHub dates.



| Week | Date | Attendance | Tasks Completed | Problems Encountered | Plan for Next Week |

|---|---|---|---|---|---|

| 11 | 23 Nov 2026 | Alishba, Nawaira | Set up Python 3.11, Git, virtual environment and packages. Created the repository, folder structure, .gitignore and requirements.txt. Downloaded the UCI dataset and wrote the data README (CC BY 4.0). Prepared screen design, URL feature rules and Gemini API secrets. | Windows security policy blocked pip and pandas (fixed with python -m pip and Smart App Control off). Network (DNS) errors on first installs. | Data split, EDA, baseline. URL validation and feature extraction. |

| 12 | 30 Nov 2026 | Alishba, Nawaira | Loaded data, kept 10 URL-only features, stratified 70/15/15 split (seed 42). EDA: 44.3% phishing, 0 missing, 5,206 duplicates. Trained Logistic Regression baseline, Decision Tree and Random Forest. Built URL validation, 10-feature extractor, mock predictor, Streamlit app and Gemini warnings with fallback. | Handling invalid URLs; reliable warning generation. | Tune models. Integrate the trained model. |

| 13 | 7 Dec 2026 | Alishba, Nawaira | Tuned models on validation data (Random Forest F1 0.8846 vs baseline 0.8673; overfitting gap about 0.012). Integrated the trained model into the app, connected it to Gemini warnings, fixed UI and CSS issues. | Some warnings did not match the displayed verdict. | Threshold and final test. Prompt evaluation and user tests. |

| 14 | 14 Dec 2026 | Alishba, Nawaira | Chose threshold 0.25 on validation (recall 0.865 to 0.946). Final test, run once: precision 0.797, recall 0.937, F1 0.861. Saved the model and wrote predict\_url. 20-prompt test (40 generations): 10/20 accurate and clear. Three outside user tests; response times and Gemini usage recorded. | Warning accuracy below the 16/20 target. One 45 s response. One user partly understood. predict\_url accepted text with spaces (guard added). | Error analysis, deployment checks, final records. |

| 15 | 21 Dec 2026 | Alishba, Nawaira | Error analysis of 15 errors (5 of 12 recent phishing-style links caught). Deployed on Streamlit Community Cloud with secrets and tested the live app. Updated README, checklist, user-test report, prompt log and troubleshooting guide. | API-off test unverified. Shortened links need caution. Phishing links using https are often classified Safe. | Final report, slides and demo video. Review limitations. |



\## Commit record (GitHub, main)



\- \*\*Week 11:\*\* c20eecc Initial commit (6 Dec); 466d847 Update README.md (6 Dec); 680e33f Day 1: folder structure, requirements, gitignore (7 Dec); ec3da38 Merge pull request #1 (8 Dec).

\- \*\*Week 12:\*\* c91fa1d Add central config and site content JSON; 669ca54 Add theme CSS, navigation, and Check link page design; 58e6447 Ensure 3D floating logo renders visibly on Check link page; ba45b4e Add URL validation, feature check, and unit tests; 6d55d7f Add check flow, recent checks and LLM warning (all 8 Dec).

\- \*\*Week 13:\*\* 44667b8 Align url\_features, mock\_predict, llm\_warning, validation, docs and tests with manual (8 Dec); 7e6c73b Remove old explainer and mock files (8 Dec); 9b7c49a Merge pull request #2 (8 Dec); c4c9459 Integrate real predict\_url, replace mock (9 Dec).

\- \*\*Week 14:\*\* 57c82f6 Alishba/ml pipeline (#3), squash merge of the data, training, final test, predict\_url and error analysis work (8 Dec).

\- \*\*Week 15:\*\* 1bf8875 Fix CSS padlock/tick rendering and finalize Phase 8 deployment docs; 156ecf2 Fix expander icon font and Normal feature labels; 323b7f6 Merge pull request #4 (all 9 Dec).

