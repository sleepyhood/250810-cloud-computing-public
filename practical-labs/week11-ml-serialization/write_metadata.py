# write_metadata.py
import json, platform, joblib, sklearn, datetime
from pathlib import Path

path = Path("artifacts/metadata.json")
mdl = joblib.load("models/best_model.pkl")
tfidf = mdl.named_steps["tfidf"]
clf = mdl.named_steps["clf"]


def to_jsonable(d):
    out = {}
    for k, v in d.items():
        try:
            json.dumps(v)
            out[k] = v
        except TypeError:
            out[k] = str(v)
    return out


metadata = {
    "project": "nsmc-sentiment",
    "model_file": "models/best_model.pkl",
    "created_at": datetime.datetime.utcnow().isoformat() + "Z",
    "random_state": 42,
    "vectorizer_params": to_jsonable(tfidf.get_params()),
    "classifier_name": type(clf).__name__,
    "classifier_params": to_jsonable(clf.get_params()),
    "library": {
        "python": platform.python_version(),
        "sklearn": sklearn.__version__,
        "joblib": joblib.__version__,
        # "konlpy": konlpy.__version__  # 사용 시 추가
    },
}
path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
print(f"metadata saved -> {path}")
