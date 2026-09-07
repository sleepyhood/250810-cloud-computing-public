# save_model.py
import os, joblib, pickle
from pipeline import pipe_lr  # 여기서 이미 학습된 파이프라인을 가져옴

os.makedirs("models", exist_ok=True)
os.makedirs("artifacts", exist_ok=True)

# 예: 11.4에서 성능이 더 좋은 파이프라인을 pipe_best로 선택
# LocReg 정확도가 높으면 -> pipe_lr
# LinearSVC 정확도가 높으면 -> pipe_svc
pipe_best = pipe_lr  # 또는 pipe_svc

# joblib 권장
joblib.dump(pipe_best, "models/best_model.pkl", compress=3)

# 대안: pickle
# import pickle
# with open("models/best_model.pkl", "wb") as f:
#     pickle.dump(pipe_best, f, protocol=pickle.HIGHEST_PROTOCOL)

print("saved to models/best_model.pkl")
