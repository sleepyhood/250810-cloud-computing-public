# AWS Cloud Computing & ML Inference API Pipeline (15-Week Curriculum)

> **고등교육기관(대학) 대상 AWS 클라우드 컴퓨팅 및 머신러닝 추론 서빙 15주차 실습 커리큘럼**  
> 기획 · 교안 및 스크립트 집필 · 실습 스타터 킷 개발 · 강의 녹화 완수

[![AWS](https://img.shields.io/badge/AWS-Cloud_Infra-232F3E?logo=amazon-aws&logoColor=white)](https://aws.amazon.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Container-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org/)

---

> [!NOTE]
> **저작권 및 비밀유지(NDA) 준수 안내**  
> 본 저장소는 수탁 교육 기관과의 저작권 및 비밀유지 협약(NDA)을 준수하기 위해 **고객사명(학교명), 평가 문항 및 시험 문제, 공식 강의 영상 원본을 제외**하고, 엔지니어링 역량 증빙을 위해 **직접 독자 설계한 인프라 아키텍처 다이어그램, 15주차 실습 커리큘럼 로드맵 요약, 오픈소스 실습용 스타터 코드**만을 독립적으로 재구성한 클린룸(Clean-room) 공개 저장소입니다.

---

## 1. 종합 시스템 아키텍처 (End-to-End Infrastructure)

비전공자 및 학부생이 따라올 수 있도록 단순 인스턴스 생성을 넘어, **VPC 서브넷 격리, 보안 그룹 포트 제어, IAM 최소 권한 원칙, 컨테이너 기반 마이크로서비스 서빙**까지 유기적으로 학습할 수 있도록 설계된 표준 프로덕션 인프라 아키텍처입니다.

```mermaid
flowchart TB
    subgraph ClientZone ["클라이언트 영역 (Client Layer)"]
        Browser["웹 브라우저 / Swagger UI (/docs)"]
        Curl["HTTP Client (curl / Client Apps)"]
    end

    subgraph AWS ["AWS Cloud (ap-northeast-2 서울 리전)"]
        subgraph VPC ["Custom VPC (10.0.0.0/16)"]
            IGW["Internet Gateway (인터넷 게이트웨이)"]
            
            subgraph PublicSubnet ["Public Subnet (10.0.1.0/24)"]
                SG["Security Group\n(Inbound: 80, 8000, 22)"]
                
                subgraph EC2 ["EC2 인스턴스 (Ubuntu 22.04 LTS)"]
                    subgraph Docker ["Docker Container (가상 격리 환경)"]
                        Nginx["Nginx Reverse Proxy (선택)"]
                        ASGI["Uvicorn ASGI Server"]
                        FastAPI["FastAPI App\n(/predict, /health)"]
                        Pipeline["NLP 직렬화 모델 파이프라인\n(TfidfVectorizer + LogisticRegression)"]
                    end
                end
            end

            subgraph PrivateSubnet ["Private Subnet (10.0.2.0/24)"]
                RDS[("Amazon RDS (MySQL)\nAPI 호출 로그 및 메타데이터 저장")]
            end
        end

        S3[("Amazon S3 Bucket\n모델 아티팩트 (best_model.pkl, meta.json)")]
        IAM["IAM Role (Instance Profile)\nAmazonS3ReadOnlyAccess"]
    end

    Browser -->|HTTP:8000 / JSON| IGW
    Curl -->|HTTP:8000 / JSON| IGW
    IGW --> SG
    SG --> Nginx
    Nginx --> ASGI
    ASGI --> FastAPI
    FastAPI --> Pipeline
    IAM -.->|인증 정보 없이 안전한 접근| EC2
    Pipeline -.->|컨테이너 시작 시 모델 동기화| S3
    FastAPI -.->|트래픽 로그 비동기 기록| RDS
```

---

## 2. 15주차 종합 실습 커리큘럼 로드맵

학부 15주 정규 학기 동안 **인프라 기초 ➔ 관리형 서비스 ➔ ML 모델 서빙 ➔ 컨테이너 배포**의 4단계로 체계화된 로드맵입니다.

| 단계 | 주차 | 핵심 학습 주제 | 주요 기술 스택 | 실습 과제 및 엔지니어링 산출물 |
| :--- | :---: | :--- | :--- | :--- |
| **Phase 1<br>클라우드 기초 & 인프라** | **1주차** | 클라우드 패러다임과 서버 아키텍처 | Server Architecture | On-Premise vs Cloud 장단점 및 TCO 비용 비교 |
| | **2주차** | 클라우드 서비스 모델 비교 (IaaS / PaaS / SaaS) | Cloud Service Models | 서비스 모델별 책임 공유 모델(Shared Responsibility) 분석 |
| | **3주차** | CSP 비교 및 AWS 콘솔 인터페이스 탐색 | AWS Management Console | AWS 글로벌 인프라(리전/AZ) 구조 및 루트 계정 MFA 보안 |
| | **4주차** | AWS Global Infra & IAM 거버넌스 | AWS IAM, Least-Privilege | IAM 사용자·그룹 생성 및 세분화된 JSON 정책(Policy) 할당 |
| | **5주차** | 가상 컴퓨팅 인프라 (EC2) 구축 | Amazon EC2, Ubuntu, SSH | 키페어 발급, 보안 그룹(Inbound) 설정, SSH 원격 쉘 제어 |
| | **6주차** | 객체 스토리지 (S3) 및 웹 호스팅 | Amazon S3, Bucket Policy | S3 버킷 권한 제어, 정적 웹사이트 호스팅 파이프라인 |
| **Phase 2<br>데이터 & 서버리스** | **7주차** | 클라우드 데이터베이스 (RDS vs DynamoDB) | Amazon RDS (MySQL), DynamoDB | VPC 내부 EC2 인스턴스에서 RDS 데이터베이스 접속 실습 |
| | **8주차** | 중간 평가 및 인프라 설계 리뷰 | Architecture Review | 중간 실습 역량 점검 및 인프라 구성 검증 |
| | **9주차** | 이벤트 기반 서버리스 아키텍처 (Lambda) | AWS Lambda, S3 Event Trigger | S3 객체 업로드 시 자동 실행되는 트리거 함수 구현 |
| | **10주차** | 글로벌 엣지 캐싱 및 가속 (CloudFront) | Amazon CloudFront (CDN) | S3 오리진 연동 엣지 캐싱 및 캐시 무효화(Invalidation) |
| **Phase 3<br>AI 모델 서빙 & API** | **11주차** | 머신러닝 파이프라인 직렬화 (Serialization) | Scikit-learn, TF-IDF, Pickle | NSMC 한국어 감성 분석 모델 학습 및 `best_model.pkl` 직렬화 |
| | **12주차** | 마이크로서비스 프로토타입 (Flask) | Flask, RESTful API | 단일 텍스트 입력 기반 감성 예측 `/predict` API 구현 |
| | **13주차** | 비동기 고성능 REST API 개발 (FastAPI) | FastAPI, Pydantic, Swagger | Pydantic 입출력 검증, `/predict/batch`, 자동 대화형 문서화 |
| **Phase 4<br>컨테이너 배포 & 결산** | **14주차** | 컨테이너 패키징 및 클라우드 배포 | Docker, Uvicorn, Nginx, EC2 | 경량 Dockerfile 빌드, EC2 프로덕션 포트 바인딩 및 서빙 |
| | **15주차** | 기말 종합 프로젝트 평가 & 아키텍처 결산 | End-to-End Evaluation | 클라이언트-VPC-EC2-S3-RDS 종합 파이프라인 완수 |

---

## 3. 공개 실습 저장소 구성 (`practical-labs/`)

본 저장소에는 각 주차별 핵심 인프라 및 API 실습을 바로 재현해 볼 수 있는 독립된 스타터 킷이 포함되어 있습니다.

```text
practical-labs/
├── week06-s3-hosting/       # S3 버킷 권한 및 정적 웹 호스팅 실습
├── week09-lambda-trigger/   # S3/DynamoDB 이벤트 연동 서버리스 Lambda 핸들러
├── week10-cloudfront-cdn/   # S3 오리진 연결 CloudFront CDN 엣지 캐싱 및 캐시 무효화
├── week11-ml-serialization/ # Scikit-learn TF-IDF 감성 분석 파이프라인 직렬화 (Pickle)
├── week12-flask-api/        # Flask 기반 동기식 REST API 프로토타입 (/predict)
├── week13-fastapi/          # FastAPI 비동기 고성능 REST API & Swagger UI 자동화
└── week14-aws-deploy/       # Docker 컨테이너 패키징 및 AWS EC2 배포 파이프라인
```

### 핵심 실습 빠른 시작 (Week 13 & 14 FastAPI / Docker)

실습 디렉터리(`practical-labs/week13-fastapi` 또는 `practical-labs/week14-aws-deploy`)로 이동하여 실행합니다:

```bash
# 1. 가상환경 구성
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 2. 의존성 설치
pip install -r requirements.txt

# 3. 로컬 Uvicorn 개발 서버 실행
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 4. 브라우저에서 대화형 Swagger API 문서 확인
# http://127.0.0.1:8000/docs
```

### Docker 컨테이너 프로덕션 빌드 및 배포

```bash
# Docker 이미지 빌드
docker build -t sentiment-inference-api:latest .

# 컨테이너 실행 (백그라운드, 8000 포트 바인딩)
docker run -d -p 8000:8000 --name ml-api sentiment-inference-api:latest

# API 상태 확인
curl -s http://127.0.0.1:8000/health
# {"status":"healthy","model_version":"1.0.0"}
```

---

## 4. 엔지니어링 핵심 설계 포인트

1. **보안 분리와 최소 권한 (Least Privilege)**:
   - EC2 인스턴스에 AWS Secret Key를 직접 하드코딩하지 않고, **IAM Role(인스턴스 프로파일)**을 부여하여 S3 아티팩트에 안전하게 접근하도록 설계.
2. **개발 환경의 독립성 보장**:
   - Week 11 머신러닝 훈련 산출물이 없더라도 실습을 진행할 수 있도록, 경량 Dummy Fallback 모델을 내장하여 **실습 중단(Block) 현상을 원천 방지**.
3. **타입 안전성과 자동 문서화**:
   - Pydantic 스키마를 통해 런타임 이전 데이터 유효성을 엄격히 검증하고, Swagger UI(`/docs`)를 통해 프론트엔드 연동 용이성 확보.
