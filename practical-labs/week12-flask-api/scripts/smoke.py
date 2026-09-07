# scripts/smoke.py
import os, json, sys, requests

BASE = os.getenv("BASE_URL", "http://127.0.0.1:8000")


def show(title, resp):
    print(f"== {title} ==")
    print("Status:", resp.status_code)
    try:
        print(json.dumps(resp.json(), ensure_ascii=False, indent=2))
    except Exception:
        print(resp.text)


def get(path):
    return requests.get(f"{BASE}{path}", timeout=3)


def post(path, payload):
    return requests.post(f"{BASE}{path}", json=payload, timeout=3)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows 한글 출력 안전장치
    except Exception:
        pass

    show("/health", get("/health"))
    show(
        "/predict (single)", post("/predict", {"text": "재밌어요"})
    )  # 필요시 "awesome" 등 영어로 대체
    show(
        "/predict/batch (ok)",
        post("/predict/batch", {"texts": ["지루해요", "최고였음"]}),
    )
    show("/predict/batch (error)", post("/predict/batch", {"texts": [123, None]}))


if __name__ == "__main__":
    main()
