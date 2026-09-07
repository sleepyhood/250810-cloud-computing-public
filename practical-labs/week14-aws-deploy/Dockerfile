# syntax=docker/dockerfile:1

FROM python:3.12-slim

# 파이썬 실행/로그 동작을 안정화하기 위한 기본 환경 변수
# - PYTHONDONTWRITEBYTECODE=1 : .pyc 파일 생성 비활성화
# - PYTHONUNBUFFERED=1       : 표준 출력 버퍼링 비활성화(로그가 지연 없이 출력)
# - PIP_NO_CACHE_DIR=1       : pip 캐시 미사용(이미지 용량 감소)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# 컨테이너 내부 작업 디렉터리
WORKDIR /app

# (선택) KoNLPy 등 JVM 의존 라이브러리를 위한 JRE 설치
# 필요 없으면 이 블록은 제거해도 됩니다.
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     openjdk-17-jre-headless \
#     && rm -rf /var/lib/apt/lists/*

# (필수) KoNLPy/JPype용 JVM 설치
ARG DEBIAN_FRONTEND=noninteractive
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
    ca-certificates \
    openjdk-21-jre-headless; \
    rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"
# 의존성 설치


# 의존성 레이어 캐시 효율을 위해 requirements만 먼저 복사 후 설치
COPY requirements.txt .
RUN python -m pip install --upgrade pip \
    && pip install -r requirements.txt

# 애플리케이션 소스 복사
# ※ .dockerignore에 .venv, __pycache__, .git 등 불필요 항목을 추가해 빌드 컨텍스트를 줄이세요.
COPY . .

# 보안을 위해 비루트 사용자 생성 후 전환
RUN useradd -m -u 10001 appuser
USER appuser

# 애플리케이션이 사용하는 포트(문서화 목적)
EXPOSE 8000


COPY models/best_model.pkl models/best_model.pkl
COPY . .

# 기본 실행 커맨드
# 1) 개별 스크립트를 실행하는 앱이라면 예시:
# CMD ["python", "tokenizer.py"]
#
# 2) FastAPI 애플리케이션이라면(권장):
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
