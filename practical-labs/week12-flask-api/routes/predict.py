from flask import Blueprint, request, jsonify
from services.model_loader import PIPELINE
from tokenizer import normalize

bp = Blueprint("predict", __name__)
LABEL = {0: "부정", 1: "긍정"}
MAX_LEN = 300


@bp.post("/predict")
def predict_one():
    # 415 가드: JSON 헤더 강제
    if request.mimetype != "application/json":
        return (
            jsonify(
                error={
                    "code": "UNSUPPORTED_MEDIA_TYPE",
                    "message": "Use application/json",
                }
            ),
            415,
        )

    payload = request.get_json(force=True, silent=False)
    if not isinstance(payload, dict):
        return jsonify(error="Body must be a JSON object"), 400

    text = str(payload.get("text", "")).strip()
    if not text or len(text) > MAX_LEN:
        return jsonify(error="invalid 'text'"), 422

    x = normalize(text)
    # LinearSVC 가정: decision_function 사용
    m = float(PIPELINE.decision_function([x])[0])
    y = 1 if m >= 0 else 0
    return jsonify(label=LABEL[y], score=abs(m)), 200
