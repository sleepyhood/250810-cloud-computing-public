import os, pytest
from app import create_app

@pytest.fixture(scope="module")
def client():
    os.environ["APP_ENV"] = "dev"
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as c:
        yield c

def test_health_ok(client):
    rv = client.get("/health")
    assert rv.status_code == 200 and rv.get_json()["status"] == "ok"

def test_predict_single_ok(client):
    # 모델 파일이 없는 환경에서는 이 테스트가 실패할 수 있습니다.
    # 실습 환경에서는 Week11 아티팩트를 models/ 에 위치시켜 주세요.
    rv = client.post("/predict", json={"text":"좋았어요"})
    js = rv.get_json()
    assert rv.status_code == 200 and "label" in js and "score" in js
