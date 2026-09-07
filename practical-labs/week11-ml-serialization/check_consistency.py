# check_consistency.py
import json, hashlib, joblib, re

RE_DTYPE = re.compile(r"<class 'numpy\.(\w+)'>")
RE_FUNC = re.compile(r"<function\s+(\w+)\s+at\s+0x[0-9A-Fa-f]+>")


def normalize_repr_str(s: str):
    # "<class 'numpy.float64'>" -> "float64"
    m = RE_DTYPE.fullmatch(s)
    if m:
        return m.group(1)
    # "<function tokenize_ko at 0x...>" -> "tokenize_ko"
    m = RE_FUNC.fullmatch(s)
    if m:
        return m.group(1)
    return s


def canon(v):
    import numpy as np

    if isinstance(v, (str, int, float, bool)) or v is None:
        # repr 문자열이면 표준형으로 교정
        return normalize_repr_str(v) if isinstance(v, str) else v
    if isinstance(v, (list, tuple)):
        return [canon(x) for x in v]
    if isinstance(v, dict):
        return {k: canon(v[k]) for k in sorted(v)}
    # numpy dtype · 타입 객체
    try:
        return np.dtype(v).name
    except Exception:
        pass
    # 함수/클래스
    if callable(v):
        mod = getattr(v, "__module__", "")
        name = getattr(v, "__name__", str(v))
        return f"{mod}.{name}".strip(".")
    if isinstance(v, type):
        return v.__name__
    return str(v)


KEYS = [
    "analyzer",
    "tokenizer",
    "token_pattern",
    "ngram_range",
    "min_df",
    "max_df",
    "max_features",
    "sublinear_tf",
    "norm",
    "use_idf",
    "lowercase",
    "binary",
    "dtype",
]


def pick(d):
    out = {k: canon(d.get(k)) for k in KEYS if k in d}
    # tokenizer가 있으면 token_pattern은 무시(의미 없음)
    if out.get("tokenizer"):
        out.pop("token_pattern", None)
        # 토크나이저 표기를 고정(모듈경로가 있으면 그대로, 없으면 심볼명)
        t = out["tokenizer"]
        if isinstance(t, str):
            # "tokenizer.tokenize_ko" 또는 "tokenize_ko" 모두 허용 → "tokenize_ko@v1"로 표준화
            out["tokenizer"] = "tokenize_ko@v1" if "tokenize_ko" in t else t
    return out


def jhash(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


# 1) 모델 파라미터
mdl = joblib.load("models/best_model.pkl")
lp = pick(mdl.named_steps["tfidf"].get_params())

# 2) 메타데이터 파라미터(문자열 repr 포함) → 같은 규칙으로 정규화
meta = json.load(open("artifacts/metadata.json", encoding="utf-8"))
mp = pick(meta["vectorizer_params"])

lh, mh = jhash(lp), jhash(mp)
print("vectorizer_hash_loaded :", lh)
print("vectorizer_hash_meta   :", mh)
print("match:", lh == mh)
if lh != mh:
    print("\n[DIFF]")
    allk = sorted(set(lp) | set(mp))
    for k in allk:
        if lp.get(k) != mp.get(k):
            print(f"{k:12s}: {lp.get(k)!r} != {mp.get(k)!r}")
    raise SystemExit("전처리 설정이 메타데이터와 일치하지 않습니다.")
