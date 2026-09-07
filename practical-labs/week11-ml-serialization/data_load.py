# data_load.py
import pandas as pd
from sklearn.model_selection import train_test_split


def load_nsmc(train_path="nsmc/ratings_train.txt"):
    df = pd.read_csv(train_path, sep="\t").dropna().drop_duplicates()
    df["document"] = df["document"].astype(str).str.strip()
    df = df[df["document"].str.len() > 0]
    return df[["document", "label"]]


def get_splits(test_size=0.2, seed=42):
    df = load_nsmc()
    return train_test_split(
        df["document"],
        df["label"],
        test_size=test_size,
        stratify=df["label"],
        random_state=seed,
    )


if __name__ == "__main__":
    X_train, X_val, y_train, y_val = get_splits()
    print(X_train.shape, X_val.shape)
