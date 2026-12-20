from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, HttpUrl
from services.detector import analyze_offer

router = APIRouter()

class AnalyzeRequest(BaseModel):
    text: str = Field(default="", max_length=30000)
    url: str = Field(default="", max_length=2000)

@router.post("/analyze")
def analyze(data: AnalyzeRequest):
    if not data.text.strip() and not data.url.strip():
        raise HTTPException(status_code=400, detail="Paste offer text or enter a job URL.")
    return analyze_offer(data.text, data.url)
