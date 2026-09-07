from dataclasses import dataclass
from dotenv import load_dotenv
import os
load_dotenv()

@dataclass
class Config:
    APP_ENV: str = os.getenv("APP_ENV", "dev")
    # Week11 아티팩트가 .pkl 기준이므로 기본값을 .pkl로 설정
    MODEL_PATH: str = os.getenv("MODEL_PATH", "models/nsmc_linsvc.pkl")
    PORT: int = int(os.getenv("PORT", 5000))

class DevConfig(Config):
    DEBUG: bool = True

class ProdConfig(Config):
    DEBUG: bool = False
