from pathlib import Path
import pandas as pd
from scipy.io import arff
from sklearn.model_selection import train_test_split
from src.url_features import FEATURE_COLUMNS

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "Training Dataset.arff"
CSV = ROOT / "data" / "phishing_full.csv"
SEED = 42

def load_dataset() -> pd.DataFrame:
    """Returns all 31 columns as ints (-1/0/1). Caches to data/phishing_full.csv."""
    if CSV.exists():
        return pd.read_csv(CSV)
    data, _ = arff.loadarff(RAW)
    df = pd.DataFrame(data).map(lambda v: int(v.decode() if isinstance(v, bytes) else v))
    assert df.shape == (11055, 31), f"Unexpected shape {df.shape}"
    missing = [c for c in FEATURE_COLUMNS if c not in df.columns]
    assert not missing, f"Column names don't match dataset: {missing}"
    df.to_csv(CSV, index=False)
    return df

def full_columns() -> list[str]:
    return [c for c in load_dataset().columns if c != "Result"]

def get_splits(columns: list[str]) -> dict:
    """70/15/15 stratified split, fixed seed. y: 1 = phishing, 0 = legitimate."""
    df = load_dataset()
    X = df[columns]
    y = (df["Result"] == -1).astype(int)
    X_tv, X_test, y_tv, y_test = train_test_split(
        X, y, test_size=0.15, stratify=y, random_state=SEED)
    X_train, X_val, y_train, y_val = train_test_split(
        X_tv, y_tv, test_size=0.15 / 0.85, stratify=y_tv, random_state=SEED)
    return dict(X_train=X_train, X_val=X_val, X_test=X_test,
                y_train=y_train, y_val=y_val, y_test=y_test)
