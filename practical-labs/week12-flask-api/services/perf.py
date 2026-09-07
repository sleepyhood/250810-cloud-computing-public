from functools import lru_cache
from services.model_loader import PIPELINE
from tokenizer import normalize


@lru_cache(maxsize=4096)
def normalize_cached(s: str) -> str:
    return normalize(s)


def warmup():
    X = [normalize_cached(t) for t in ["좋다", "별로", "최고!"]]
    _ = PIPELINE.decision_function(X)


if __name__ == "__main__":
    warmup()
    print("warmup ok")
