from flask import Flask, request, jsonify
from dotenv import load_dotenv
import os, time, uuid, logging
from werkzeug.exceptions import BadRequest
from config import DevConfig, ProdConfig
from routes.system import bp as system_bp
from routes.predict import bp as predict_bp
from routes.predict_batch import bp as predict_batch_bp

# Basic logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")

def create_app():
    load_dotenv()
    env = os.getenv("APP_ENV", "dev")
    app = Flask(__name__)
    app.config.from_object(DevConfig if env == "dev" else ProdConfig)
    app.config["APP_VERSION"] = os.getenv("APP_VERSION", "1.0.0")

    # (옵션) 본문 상한 설정으로 413 정책 강화
    app.config.setdefault("MAX_CONTENT_LENGTH", 1 * 1024 * 1024)  # 1MB

    # ---- 관측 훅: 요청 ID/지연(ms) ----
    @app.before_request
    def _start_timer():
        request._rid = uuid.uuid4().hex[:8]
        request._t0 = time.perf_counter()

    @app.after_request
    def _log(resp):
        try:
            ms = int((time.perf_counter() - getattr(request, "_t0", time.perf_counter())) * 1000)
            logger.info({"rid": getattr(request, "_rid", "-"),
                         "path": request.path, "status": resp.status_code, "ms": ms})
            # 요청 ID 에코백
            resp.headers["X-Request-ID"] = getattr(request, "_rid", "-")
        except Exception:
            pass
        return resp

    @app.errorhandler(BadRequest)
    def _bad(_):
        # 잘못된 JSON은 400으로 통일
        return jsonify(error="Invalid JSON"), 400

    # ---- 블루프린트 등록 ----
    app.register_blueprint(system_bp)
    app.register_blueprint(predict_bp)
    app.register_blueprint(predict_batch_bp)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False),
            port=app.config.get("PORT", 5000))
