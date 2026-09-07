# app/main.py
# from fastapi import FastAPI
# from .routers import predict

# app = FastAPI(title="Sentiment API")
# app.include_router(predict.router)

# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from services.model_loader import load_pipeline  # ⬅ 추가
import os

app = FastAPI(title="Sentiment API (Week13)")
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
    app.state.pipeline = load_pipeline(MODEL_PATH)


# 헬스/버전 엔드포인트 (그대로 유지)
@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/version")
def version():
    return {"app": "week13-fastapi", "version": "1.0.0"}


# 라우터는 맨 아래에서 import(순환 의존 방지용)
from .routers import predict  # noqa: E402

app.include_router(predict.router)
