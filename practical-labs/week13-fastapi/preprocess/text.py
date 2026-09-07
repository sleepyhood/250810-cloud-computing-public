import re

URL = re.compile(r'https?://\S+')
SPACE = re.compile(r'\s+')

def normalize(text: str) -> str:
    s = (text or "").strip()
    s = URL.sub(" URL ", s)
    return SPACE.sub(" ", s)
