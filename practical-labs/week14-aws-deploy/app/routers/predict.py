import time
import uuid
import logging
from fastapi import Request, Depends, APIRouter
from ..schemas.predict import PredictIn, PredictOut, PredictBatchIn, PredictBatchOut
from services.predict_service import predict_many
from preprocess.text import normalize

router = APIRouter()

# --- 로거 설정(중복 설정 방지)
logger = logging.getLogger("predict")
if not logger.handlers:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )


def get_pipeline(request: Request):
    return request.app.state.pipeline


@router.post("/predict", response_model=PredictOut)
def predict_one(payload: PredictIn, pipe=Depends(get_pipeline)):
    req_id = uuid.uuid4().hex[:8]

    raw = payload.text if payload and hasattr(payload, "text") else None
    logger.info(
        "[predict %s] received len=%s preview=%r",
        req_id,
        (len(raw) if raw is not None else None),
        (raw[:120] if raw else raw),
    )

    # 1) 정규화: 예외/빈문자열 폴백(원문 사용)
    t_norm0 = time.perf_counter()
    try:
        s = normalize(raw)
        if not s or not str(s).strip():
            logger.warning("[predict %s] normalize -> EMPTY; fallback to RAW", req_id)
            s = raw
        else:
            logger.info(
                "[predict %s] normalize ok len=%d delta=%s",
                req_id,
                len(s),
                (len(raw) - len(s)) if raw is not None else None,
            )
    except Exception as e:
        logger.exception("[predict %s] normalize FAILED: %s", req_id, e)
        s = raw
    t_norm = (time.perf_counter() - t_norm0) * 1000

    # 2) (선택) HF 토크나이저 길이 디버그
    tok_len = None
    try:
        tok = getattr(pipe, "tokenizer", None)
        if tok:
            enc = tok(
                s if (s and len(s) > 0) else " ", return_tensors="pt", truncation=True
            )
            tok_len = int(enc["input_ids"].shape[1])
            print(
                f"[predict {req_id}] tok_len={tok_len} ids_head={enc['input_ids'][0, :8].tolist()}",
                flush=True,
            )
        else:
            logger.info(
                "[predict %s] pipeline has no .tokenizer (type=%s)", req_id, type(pipe)
            )
    except Exception as e:
        logger.exception("[predict %s] tokenizer debug FAILED: %s", req_id, e)

    # 3) (핵심) scikit-learn 벡터 0-특징 여부 디버그
    try:
        from scipy.sparse import issparse

        vec = None
        if hasattr(pipe, "named_steps"):
            ns = getattr(pipe, "named_steps", {})
            vec = (
                ns.get("vectorizer")
                or ns.get("tfidf")
                or ns.get("countvec")
                or ns.get("featurizer")
            )
        else:
            vec = getattr(pipe, "vectorizer", None) or getattr(pipe, "tfidf", None)

        if vec is not None and hasattr(vec, "transform"):
            X = vec.transform([s])
            if issparse(X):
                nnz = int(X.nnz)
                shape = tuple(X.shape)
            else:
                nnz = int((X != 0).sum())
                shape = (len(X), len(X[0]) if len(X) else 0)
            print(f"[predict {req_id}] sk_vec shape={shape} nnz={nnz}", flush=True)
        else:
            # 파이프가 HF거나, 벡터라이저가 없을 수도 있음(정상)
            pass
    except Exception as e:
        logger.exception("[predict %s] sklearn vectorizer debug FAILED: %s", req_id, e)

    # 4) 추론
    t0 = time.perf_counter()
    result = predict_many([s], pipe=pipe)[0]  # ← 반드시 주입된 pipe 사용
    infer_ms = (time.perf_counter() - t0) * 1000
    result["elapsed_ms"] = round(infer_ms, 2)

    # 5) 요약 로그
    logger.info(
        "[predict %s] raw_len=%s norm_len=%s tok_len=%s label=%s score=%s t_norm=%.2fms t_infer=%.2fms",
        req_id,
        (len(raw) if raw is not None else None),
        len(s) if s is not None else None,
        tok_len,
        result.get("label"),
        result.get("score"),
        t_norm,
        infer_ms,
    )
    return result


@router.post("/predict/batch", response_model=PredictBatchOut)
def predict_batch(payload: PredictBatchIn, pipe=Depends(get_pipeline)):
    req_id = uuid.uuid4().hex[:8]
    n_items = (
        len(payload.texts)
        if payload and hasattr(payload, "texts") and payload.texts
        else 0
    )
    logger.info("[predict-batch %s] received %d items", req_id, n_items)

    items = []
    for i, s in enumerate(payload.texts or []):
        try:
            ns = normalize(s)
            if not ns or not str(ns).strip():
                logger.warning(
                    "[predict-batch %s] idx=%d normalize -> EMPTY; fallback to RAW",
                    req_id,
                    i,
                )
                ns = s
        except Exception as e:
            logger.exception(
                "[predict-batch %s] normalize FAILED at idx=%d: %s", req_id, i, e
            )
            ns = s
        if i < 3:  # 앞 몇 개만 미리보기
            logger.info(
                "[predict-batch %s] idx=%d raw_len=%d norm_len=%d preview=%r",
                req_id,
                i,
                len(s),
                len(ns),
                ns[:80],
            )
        items.append(ns)

    t0 = time.perf_counter()
    results = predict_many(items, pipe=pipe)
    total_ms = max((time.perf_counter() - t0) * 1000, 0.01)
    per = round(total_ms / max(len(results), 1), 2)
    for r in results:
        r["elapsed_ms"] = per

    logger.info("[predict-batch %s] total=%.2fms per=%.2fms", req_id, total_ms, per)
    return {"results": results}
