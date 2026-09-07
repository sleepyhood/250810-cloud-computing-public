from pydantic import BaseModel, Field
from typing import List

class PredictIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=300)

class PredictOut(BaseModel):
    label: str
    score: float
    elapsed_ms: float

class PredictBatchIn(BaseModel):
    texts: List[str] = Field(..., min_items=1, max_items=100)

class PredictBatchOut(BaseModel):
    results: List[PredictOut]
