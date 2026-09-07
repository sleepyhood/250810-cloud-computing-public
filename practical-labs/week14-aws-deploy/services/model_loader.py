# services/model_loader.py
import os
from pathlib import Path
import pickle, joblib
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = os.getenv("MODEL_PATH", "models/best_model.pkl")


def _is_plain_pickle(p: Path) -> bool:
    with open(p, "rb") as f:
        magic = f.read(2)
    return magic in (b"\x80\x04", b"\x80\x05")


def load_pipeline(path: str) -> Pipeline:
    p = Path(path)
    if not p.is_absolute():
        p = BASE_DIR / p
    if not p.exists():
        raise FileNotFoundError(f"Model file not found: {p}")

    try:
        model = joblib.load(p)
    except Exception as e_joblib:
        if _is_plain_pickle(p):
            with open(p, "rb") as f:
                model = pickle.load(f)
        else:
            raise RuntimeError(f"joblib.load 실패: {e_joblib}") from e_joblib

    if not isinstance(model, Pipeline):
        raise RuntimeError(f"Expected sklearn Pipeline, got {type(model)}")

    # 워밍업(옵션)
    try:
        model.predict(["warmup"])
    except Exception:
        pass
    return model


# PIPELINE = load_pipeline(MODEL_PATH)
