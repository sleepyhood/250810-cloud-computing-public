from flask import Blueprint, jsonify, current_app

bp = Blueprint("system", __name__)

@bp.get("/health")
def health():
    return jsonify(status="ok"), 200

@bp.get("/version")
def version():
    return jsonify(
        service="sentiment-api",
        env=current_app.config.get("APP_ENV", "dev"),
        version=current_app.config.get("APP_VERSION", "1.0.0"),
    ), 200
