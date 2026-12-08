import joblib
import pandas as pd
from src.data_prep import get_splits
from src.predict import predict_url
from src.url_features import FEATURE_COLUMNS

s = get_splits(FEATURE_COLUMNS)
rf = joblib.load("models/phishguard_rf.pkl")
X, y = s["X_test"], s["y_test"]
pred = (rf.predict_proba(X)[:, 1] >= 0.25).astype(int)
wrong = X[pred != y].copy()
wrong["true_label"] = y[pred != y]
wrong["predicted"] = pred[pred != y]
wrong["error_type"] = wrong.apply(
    lambda r: "missed phishing (FN)" if r.true_label == 1 else "false alarm (FP)", axis=1)
wrong.index.name = "dataset_row_id"
wrong.head(15).to_csv("reports/misclassified_test_rows.csv")
print(wrong["error_type"].value_counts())

links = pd.read_csv("data/recent_links.csv")
links["result"] = links["url"].apply(predict_url)
links["predicted"] = links["result"].apply(lambda r: int(r.get("verdict") == "Phishing") if r["ok"] else -1)
links["probability"] = links["result"].apply(lambda r: r.get("phishing_probability"))
links.drop(columns="result").to_csv("reports/recent_links_check.csv", index=False)
print(links[links["predicted"] != links["label"]].drop(columns="result"))