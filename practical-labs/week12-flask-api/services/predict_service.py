from services.model_loader import PIPELINE
from tokenizer import normalize

LABEL = {0: "부정", 1: "긍정"}


def _predict_many(texts):
    X = [normalize(s) for s in texts]
    margins = PIPELINE.decision_function(X)
    ys = (margins >= 0).astype(int).tolist()
    return [{"label": LABEL[y], "score": float(abs(m))} for y, m in zip(ys, margins)]
