import pandas as pd
from src.data_prep import get_splits, load_dataset
from src.url_features import FEATURE_COLUMNS

df = load_dataset()
s = get_splits(FEATURE_COLUMNS)
train = s["X_train"].copy()
train["phishing"] = s["y_train"]          # 1 = phishing, 0 = legitimate

lines = []
lines.append(f"All data: {df.shape[0]} rows, {df.shape[1]} columns")
lines.append(f"Missing values: {int(df.isna().sum().sum())}")
lines.append(f"Duplicate rows: {int(df.duplicated().sum())}")
lines.append("Class share in all data (Result: -1 phishing, 1 legitimate):")
lines.append(df["Result"].value_counts(normalize=True).round(3).to_string())
lines.append("\nTraining rows only. Share of phishing for each value of each URL-only column:")
for col in FEATURE_COLUMNS:
    share = train.groupby(col)["phishing"].mean().round(3)
    lines.append(f"\n{col}\n{share.to_string()}")
lines.append("\nCorrelation of each URL-only column with phishing (training rows):")
lines.append(train.corr()["phishing"].drop("phishing").round(3).to_string())

text = "\n".join(lines)
print(text)
with open("reports/eda_summary.txt", "w") as f:
    f.write(text)
