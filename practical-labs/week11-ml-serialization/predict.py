# predict.py
import argparse, sys, joblib, csv, os


def load_model(path="models/best_model.pkl"):
    return joblib.load(path)


def score_fn(model, X):
    if hasattr(model, "predict_proba"):
        import numpy as np

        proba = model.predict_proba(X)
        return proba[:, 1].tolist()
    elif hasattr(model, "decision_function"):
        df = model.decision_function(X)
        return df.tolist()
    else:
        return [None] * len(X)


# predict.py (일부만 교체)

import argparse, sys, joblib, csv, os


def read_lines(fp, enc=None):
    """텍스트 파일 한 줄씩 읽되, 인코딩 자동 폴백."""
    tried = []
    encodings = [enc] if enc else ["utf-8", "utf-8-sig", "cp949", "euc-kr", "latin1"]
    for e in encodings:
        try:
            with open(fp, encoding=e, errors="strict") as f:
                for i, line in enumerate(f):
                    t = line.strip()
                    if t:
                        yield i, t
            return
        except UnicodeDecodeError:
            tried.append(e)
            continue
    # 최후 폴백: 손상 문자 대체
    with open(fp, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            t = line.strip()
            if t:
                yield i, t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="models/best_model.pkl")
    ap.add_argument("--text", type=str, help="단일 문장 입력")
    ap.add_argument("--file", type=str, help="라인별 텍스트 파일")
    ap.add_argument("--out", type=str, help="CSV 저장 경로")
    ap.add_argument("--proba", action="store_true", help="점수 출력")
    ap.add_argument(
        "--encoding", type=str, help="입력 파일 인코딩(예: utf-8, cp949)"
    )  # ← 추가
    args = ap.parse_args()

    if not args.text and not args.file:
        ap.error("하나 이상의 입력(--text 또는 --file)이 필요합니다.")

    pipe = load_model(args.model)

    items = []
    if args.text:
        items.append((0, args.text.strip()))
    if args.file:
        items.extend(read_lines(args.file, enc=args.encoding))  # ← enc 전달

    texts = [t for _, t in items]
    labels = pipe.predict(texts).tolist()
    scores = score_fn(pipe, texts) if args.proba else [None] * len(texts)

    rows = [
        {"id": i, "text": t, "label": int(y), "score": s}
        for (i, t), y, s in zip(items, labels, scores)
    ]

    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id", "text", "label", "score"])
            w.writeheader()
            w.writerows(rows)
        print(f"Saved -> {args.out}")
    else:
        for r in rows:
            print(r)


if __name__ == "__main__":
    main()
# End of predict.py
