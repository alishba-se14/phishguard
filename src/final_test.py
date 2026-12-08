import json
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from src.data_prep import get_splits
from src.url_features import FEATURE_COLUMNS

BEST_RF = {"n_estimators": 200, "max_depth": None, "min_samples_leaf": 1}  # REPLACE with your chosen row

s = get_splits(FEATURE_COLUMNS)
X_fit = pd.concat([s["X_train"], s["X_val"]])
y_fit = pd.concat([s["y_train"], s["y_val"]])
rf = RandomForestClassifier(random_state=42, n_jobs=-1, **BEST_RF).fit(X_fit, y_fit)

pred = (rf.predict_proba(s["X_test"])[:, 1] >= 0.25).astype(int)
metrics = {
    "precision": precision_score(s["y_test"], pred),
    "recall": recall_score(s["y_test"], pred),
    "f1": f1_score(s["y_test"], pred),
    "confusion_[tn,fp,fn,tp]": confusion_matrix(s["y_test"], pred).ravel().tolist(),
    "params": BEST_RF, "seed": 42,
}
json.dump(metrics, open("reports/test_metrics.json", "w"), indent=2)
print(metrics)
joblib.dump(rf, "models/phishguard_rf.pkl", compress=3)
