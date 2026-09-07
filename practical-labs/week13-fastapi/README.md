# 13주차 실습: FastAPI 기반 감성 분류 API

> **바로 실행** 가능한 스타터 프로젝트입니다. (Week11 산출물 없이도 동작하는 **샘플 모델** 포함)  
> 실습에서는 **Week11의 `best_model.pkl`, `meta.json`** 으로 교체해 보세요.

## 빠른 시작 (Quickstart)

```bash
# 1) 가상환경
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 2) 의존성 설치
pip install -r requirements.txt

# 3) (선택) .env 확인
#   기본값: MODEL_PATH=models/best_model.pkl, PORT=8000
#   그대로 두면 샘플 모델로 실행됩니다.
cp .env.example .env  # Windows PowerShell: copy .env.example .env

# 4) 서버 실행
uvicorn app.main:app --reload

# 5) 문서(스웨거)
#   http://127.0.0.1:8000/docs  또는  http://127.0.0.1:8000/redoc
```

## API 엔드포인트

- `POST /predict` — 단건 예측
- `POST /predict/batch` — 배치 예측
- `GET /health` — 헬스 체크
- `GET /version` — 앱 정보

### 예시 요청

```bash
# 단건
curl -s -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"최고의 영화!"}'

# 배치
curl -s -X POST http://127.0.0.1:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{"texts":["최고야","별로야"]}'
```

## 폴더 구조

```
Week13_FastAPI_Student_Starter/
├─ app/
│  ├─ main.py
│  ├─ routers/
│  │  └─ predict.py
│  └─ schemas/
│     └─ predict.py
├─ services/
│  ├─ model_loader.py
│  └─ predict_service.py
├─ preprocess/
│  └─ text.py
├─ models/
│  ├─ best_model.pkl     # 샘플 파이프라인(바로 실행용)
│  └─ meta.json
├─ scripts/
│  └─ smoke.py
├─ .env.example
├─ requirements.txt
└─ README.md
```

## Week11 산출물로 교체하기 (권장)

1. `models/best_model.pkl`을 **Week11의 모델 파일**로 교체
2. `models/meta.json`의 라벨 맵을 과제에 맞게 수정 (예: `{"0":"부정","1":"긍정"}`)
3. 필요하면 `.env`의 `MODEL_PATH`를 교체한 파일명으로 변경

> 교체 후 `uvicorn`을 재시작하세요.

## 트러블슈팅

- **422 오류**: JSON 스키마에 맞는 키인지 확인 (`text` 또는 `texts`)
- **415 오류**: `Content-Type: application/json` 헤더 필요
- **포트 충돌**: `uvicorn app.main:app --reload --port 9000`
- **Windows 한글/이모지 깨짐**: 터미널 인코딩을 UTF-8로 변경 권장
