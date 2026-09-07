# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from services.model_loader import load_pipeline
import os
import logging
import sys

# 로그가 꼭 찍히도록 (버퍼링 방지)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("startup")

# (권장) 파이썬 출력 버퍼 비활성화
try:
    sys.stdout.reconfigure(line_buffering=True)
except Exception:
    pass

app = FastAPI(title="Sentiment API with AWS ECR(Week14)")
MODEL_PATH = os.getenv("MODEL_PATH", "models/best_model.pkl")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def load_artifacts():
    logger.info("[startup] loading pipeline... MODEL_PATH=%s", MODEL_PATH)
    try:
        pipe = load_pipeline(MODEL_PATH)
        app.state.pipeline = pipe
        # ↓↓↓ 여기 로그가 App Runner → Logs → Application(Runtime)에 뜹니다
        tok = getattr(pipe, "tokenizer", None)
        logger.info(
            "[startup] pipeline=%s tokenizer=%s", type(pipe), type(tok) if tok else None
        )
        # 필요 시 모델/라벨 수 같은 메타도 출력
        num_labels = getattr(getattr(pipe, "model", None), "num_labels", None)
        logger.info("[startup] num_labels=%s", num_labels)
    except Exception as e:
        logger.exception("[startup][ERROR] pipeline load failed: %s", e)
        # 원인 파악을 위해 실패 시 그대로 크래시시키는 게 낫습니다.
        raise


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/version")
def version():
    return {"app": "week13-fastapi", "version": "1.0.0"}


# 라우터는 맨 아래에서 import(순환 의존 방지)
from .routers import predict  # noqa: E402

app.include_router(predict.router)
