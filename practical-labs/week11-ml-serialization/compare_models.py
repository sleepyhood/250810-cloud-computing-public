# compare_models.py
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, f1_score, classification_report
from sklearn.base import clone
from data_load import get_splits
from pipeline import pipe_lr  # ← pipeline.py에서 학습된 모델 임포트

X_train, X_val, y_train, y_val = get_splits()


def eval_model(pipe, name):
    y_pred = pipe.predict(X_val)
    acc = accuracy_score(y_val, y_pred)
    f1w = f1_score(y_val, y_pred, average="weighted")
    f1m = f1_score(y_val, y_pred, average="macro")
    print(f"[{name}] acc={acc:.4f} f1w={f1w:.4f} f1m={f1m:.4f}")
    print(classification_report(y_val, y_pred, digits=4))


# LogisticRegression (이미 학습됨: pipe_lr)
eval_model(pipe_lr, "LogReg")

# LinearSVC로 교체 후 학습
svc = LinearSVC(C=1.0)
pipe_svc = clone(pipe_lr).set_params(clf=svc)  # tfidf 설정 재사용
pipe_svc.fit(X_train, y_train)
eval_model(pipe_svc, "LinearSVC")
