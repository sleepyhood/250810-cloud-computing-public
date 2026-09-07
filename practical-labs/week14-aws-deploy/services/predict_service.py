from typing import List, Dict
from math import exp
from scipy.sparse import issparse

LABEL_MAP = {0: "부정", 1: "긍정"}


def _sigmoid(x: float) -> float:
    try:
        return 1.0 / (1.0 + exp(-float(x)))
    except Exception:
        return 0.5


def predict_many(texts: List[str], pipe) -> List[Dict]:
    model = pipe  # ← 주입된 모델만 사용 (전역 변수 사용 금지)

    # (디버그) scikit-learn 벡터라이저가 있으면 0벡터 여부 확인
    vec = None
    if hasattr(model, "named_steps"):
        ns = getattr(model, "named_steps", {})
        vec = (
            ns.get("vectorizer")
            or ns.get("tfidf")
            or ns.get("countvec")
            or ns.get("featurizer")
        )
    else:
        vec = getattr(model, "vectorizer", None) or getattr(model, "tfidf", None)

    if vec is not None and hasattr(vec, "transform"):
        X = vec.transform(texts)
        nnz = int(X.nnz) if issparse(X) else int((X != 0).sum())
        # 필요하면 여기서 nnz를 로그로 출력하도록 앱 쪽에서 print/logger 사용
        # print(f"[predict] sk_vec shape={X.shape} nnz={nnz}", flush=True)

    # 예측 경로: decision_function → predict_proba → predict
    if hasattr(model, "decision_function"):
        margins = model.decision_function(texts)
        ys = (margins >= 0).astype(int).tolist()
        # 점수는 margin을 sigmoid로 매핑(의사 확률)
        scores = [_sigmoid(m) for m in margins]
    elif hasattr(model, "predict_proba"):
        probs = model.predict_proba(texts)  # shape: (n, 2)
        scores = probs[:, 1].tolist()
        ys = [1 if p >= 0.5 else 0 for p in scores]
    else:
        ys = model.predict(texts).tolist()
        # 확률이 없으면 margin 대용 불가 — 일단 0.5로 고정
        scores = [0.5] * len(ys)

    return [{"label": LABEL_MAP[int(y)], "score": float(s)} for y, s in zip(ys, scores)]
