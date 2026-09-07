import re

# 가벼운 정규화만 사용 (슬라이드 준수)
URL = re.compile(r'https?://\S+')
SPACE = re.compile(r'\s+')

def normalize(text: str) -> str:
    s = (text or "").strip()
    s = URL.sub(" URL ", s)
    return SPACE.sub(" ", s)

# (옵션) Week11에서 형태소 기반 파이프라인을 사용한 경우를 위한 스텁
try:
    from kiwipiepy import Kiwi
    _kiwi = Kiwi()
    def tok_kiwi(text: str):
        return [w.form for w in _kiwi.tokenize(text)]
except Exception:
    def tok_kiwi(text: str):
        # 라이브러리 미설치 시에도 호출 안전
        return text.split()
