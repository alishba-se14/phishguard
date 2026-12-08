import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import ParameterGrid, StratifiedKFold, cross_validate
from sklearn.tree import DecisionTreeClassifier

from src.data_prep import full_columns, get_splits
from src.url_features import FEATURE_COLUMNS

MODELS = {
    "LogisticRegression": LogisticRegression(max_iter=1000),
    "DecisionTree": DecisionTreeClassifier(random_state=42),
    "RandomForest": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
}
FEATURE_SETS = {"url_only": FEATURE_COLUMNS, "full_30": full_columns()}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

rows = []
for set_name, cols in FEATURE_SETS.items():
    s = get_splits(cols)
    for name, model in MODELS.items():
        cvres = cross_validate(clone(model), s["X_train"], s["y_train"], cv=cv,
                               scoring=["precision", "recall", "f1"])
        m = clone(model).fit(s["X_train"], s["y_train"])
        val_pred, tr_pred = m.predict(s["X_val"]), m.predict(s["X_train"])
        rows.append({
            "feature_set": set_name, "model": name,
            "cv_precision": cvres["test_precision"].mean(),
            "cv_recall": cvres["test_recall"].mean(),
            "cv_f1": cvres["test_f1"].mean(),
            "train_f1": f1_score(s["y_train"], tr_pred),
            "val_precision": precision_score(s["y_val"], val_pred),
            "val_recall": recall_score(s["y_val"], val_pred),
            "val_f1": f1_score(s["y_val"], val_pred),
            "val_confusion_[tn,fp,fn,tp]": confusion_matrix(s["y_val"], val_pred).ravel().tolist(),
        })
out = pd.DataFrame(rows).round(4)
out.to_csv("reports/model_comparison.csv", index=False)
print(out.to_string())

# Tuning on the VALIDATION set (url_only features)
s = get_splits(FEATURE_COLUMNS)
grids = {
    "RandomForest": (RandomForestClassifier, {"n_estimators": [100, 200, 300],
                     "max_depth": [None, 10, 20], "min_samples_leaf": [1, 2, 4]}),
    "DecisionTree": (DecisionTreeClassifier, {"max_depth": [5, 10, 15, None],
                     "min_samples_leaf": [1, 2, 4]}),
}
tune = []
for name, (cls, grid) in grids.items():
    for params in ParameterGrid(grid):
        m = cls(random_state=42, **params).fit(s["X_train"], s["y_train"])
        p = m.predict(s["X_val"])
        tune.append({"model": name, **params,
                     "val_f1": f1_score(s["y_val"], p),
                     "val_recall": recall_score(s["y_val"], p)})
tune = pd.DataFrame(tune).round(4).sort_values(["model", "val_f1"], ascending=[True, False])
tune.to_csv("reports/tuning_results.csv", index=False)
print(tune.groupby("model").head(3).to_string())
