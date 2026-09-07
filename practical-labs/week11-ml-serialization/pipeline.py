# pipeline.py
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from data_load import get_splits
from tokenizer import tokenize_ko  # ← 이제 모듈이 존재하므로 OK

X_train, X_val, y_train, y_val = get_splits()

tfidf = TfidfVectorizer(
    tokenizer=tokenize_ko,
    ngram_range=(1, 2),
    min_df=2,
    max_features=30000,
    sublinear_tf=True,
    norm="l2",
    use_idf=True,
)
logreg = LogisticRegression(C=2.0, max_iter=200, solver="liblinear")

pipe_lr = Pipeline([("tfidf", tfidf), ("clf", logreg)])
pipe_lr.fit(X_train, y_train)  # ← 이제 변수 정의 완료
