# tests/conftest.py
import os, sys

# 프로젝트 루트(= app.py가 있는 폴더)를 sys.path 맨 앞에 추가
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as c:
        yield c
