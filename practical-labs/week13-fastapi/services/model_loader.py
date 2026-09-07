# services/model_loader.py
import os
from pathlib import Path
import pickle
import joblib
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = os.getenv("MODEL_PATH", "models/best_model.pkl")


def _is_plain_pickle(p: Path) -> bool:
    # pickle protocol 4/5 header: b"\x80\x04" or b"\x80\x05"
    with open(p, "rb") as f:
        magic = f.read(2)
    return magic in (b"\x80\x04", b"\x80\x05")


def load_pipeline(path: str) -> Pipeline:
    p = Path(path)
    if not p.is_absolute():
        p = BASE_DIR / p
    if not p.exists():
        raise FileNotFoundError(f"Model file not found: {p}")

    # 1) joblib로 먼저 (joblib로 저장된 .pkl/.joblib 모두 처리)
    try:
        model = joblib.load(p)
    except Exception as e_joblib:
        # 2) 파일 헤더가 '진짜 pickle'일 때만 pickle로 시도
        if _is_plain_pickle(p):
            with open(p, "rb") as f:
                try:
                    model = pickle.load(f)
                except Exception as e_pickle:
                    raise RuntimeError(f"pickle.load 실패: {e_pickle}") from e_pickle
        else:
            # joblib로 저장된 파일을 pickle로 읽으려는 상황 방지
            raise RuntimeError(f"joblib.load 실패: {e_joblib}") from e_joblib

    if not isinstance(model, Pipeline):
        raise RuntimeError(f"Expected sklearn Pipeline, got {type(model)}")

    # warm-up
    try:
        model.predict(["워밍업"])
    except Exception:
        pass
    return model


PIPELINE = load_pipeline(MODEL_PATH)
