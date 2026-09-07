import time
from fastapi import Request, Depends
from fastapi import APIRouter
from ..schemas.predict import PredictIn, PredictOut, PredictBatchIn, PredictBatchOut
from services.predict_service import predict_many
from preprocess.text import normalize

router = APIRouter()


def get_pipeline(request: Request):
    return request.app.state.pipeline


@router.post("/predict", response_model=PredictOut)
def predict_one(payload: PredictIn, pipe=Depends(get_pipeline)):
    s = normalize(payload.text)
    t0 = time.perf_counter()
    result = predict_many([s], pipe=pipe)[0]
    dt = (time.perf_counter() - t0) * 1000
    result["elapsed_ms"] = round(dt, 2)
    return result


@router.post("/predict/batch", response_model=PredictBatchOut)
def predict_batch(payload: PredictBatchIn, pipe=Depends(get_pipeline)):
    items = [normalize(s) for s in payload.texts]
    t0 = time.perf_counter()
    results = predict_many(items, pipe=pipe)
    dt = max((time.perf_counter() - t0) * 1000, 0.01)
    per = round(dt / max(len(results), 1), 2)
    for r in results:
        r["elapsed_ms"] = per
    return {"results": results}
