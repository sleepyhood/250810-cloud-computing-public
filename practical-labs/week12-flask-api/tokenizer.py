import re
from konlpy.tag import Okt

okt = Okt()

URL_PAT = re.compile(r"https?://\S+|www\.\S+")
EMAIL_PAT = re.compile(r"\S+@\S+")
USER_PAT = re.compile(r"@[A-Za-z0-9_]+")
NUM_PAT = re.compile(r"\d+")
REPEAT_PAT = re.compile(r"(.)\1{2,}")  # ㅋㅋㅋ, 와아아

STOPWORDS = {
    "하다",
    "되다",
    "이다",
    "저",
    "것",
    "수",
    "들",
    "를",
    "은",
    "는",
    "에",
    "가",
    "의",
    "과",
    "도",
    "로",
    "으로",
}


def normalize(text: str) -> str:
    text = URL_PAT.sub(" <URL> ", text)
    text = EMAIL_PAT.sub(" <EMAIL> ", text)
    text = USER_PAT.sub(" <USER> ", text)
    text = NUM_PAT.sub(" <NUM> ", text)
    text = REPEAT_PAT.sub(r"\1\1", text)
    return text.strip()


def tokenize_ko(text: str):
    t = normalize(text)
    morphs = okt.pos(t, norm=True, stem=True)
    keep = {"Noun", "Adjective", "Adverb"}
    return [w for w, p in morphs if p in keep and w not in STOPWORDS]
