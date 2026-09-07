from typing import List, Dict
from services.model_loader import PIPELINE

LABEL_MAP = {0: "부정", 1: "긍정"}


def predict_many(texts: List[str], pipe=None) -> List[Dict]:
    model = pipe or PIPELINE
    margins = model.decision_function(texts)
    # LinearSVC: decision_function -> margin; 양수=1
    ys = (margins >= 0).astype(int).tolist()
    return [
        {"label": LABEL_MAP[y], "score": float(abs(m))} for y, m in zip(ys, margins)
    ]
