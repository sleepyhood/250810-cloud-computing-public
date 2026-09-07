from flask import Blueprint, request, jsonify
from services.predict_service import _predict_many

bp = Blueprint("predict_batch", __name__)
MAX_LEN = 300

@bp.post("/predict/batch")
def predict_batch():
    # 415 가드: JSON 헤더 강제
    if request.mimetype != "application/json":
        return jsonify(error={"code":"UNSUPPORTED_MEDIA_TYPE","message":"Use application/json"}), 415

    payload = request.get_json(force=True, silent=False)
    texts = payload.get("texts")
    if not isinstance(texts, list) or not texts:
        return jsonify(error="'texts' must be non-empty list"), 422

    cleaned = []
    for t in texts:
        if not isinstance(t, str):
            return jsonify(error="each must be str"), 422
        s = t.strip()
        if not s or len(s) > MAX_LEN:
            return jsonify(error=f"each 1~{MAX_LEN} chars"), 422
        cleaned.append(s)

    return jsonify(results=_predict_many(cleaned), size=len(cleaned)), 200
