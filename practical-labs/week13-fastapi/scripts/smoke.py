import requests, json, sys

base = "http://127.0.0.1:8000"
def post(path, payload):
    r = requests.post(base + path, json=payload, timeout=5)
    print(path, r.status_code, json.dumps(r.json(), ensure_ascii=False))

print("== 단건 ==")
post("/predict", {"text":"최고의 영화!"})

print("== 배치 ==")
post("/predict/batch", {"texts":["최고야","별로야","그럭저럭"]})
