# check_repro.py
import joblib, numpy as np

pipe_loaded = joblib.load("models/best_model.pkl")
samples = ["와... 진짜 재밌다 최고의 영화!", "별로였어요. 후반부 전개가 지루함."]

pred1 = pipe_loaded.predict(samples)
pred2 = pipe_loaded.predict(samples)

print("pred1:", pred1)
print("pred2:", pred2)
print("identical:", np.array_equal(pred1, pred2))
