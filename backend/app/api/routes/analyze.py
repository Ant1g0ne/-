from fastapi import APIRouter, HTTPException

from app.schemas.analyze import AnalyzeApiRequest, AnalyzeResponse
from app.services.analysis_service import run_emotion_analysis

router = APIRouter()


@router.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(data: AnalyzeApiRequest):
    try:
        return run_emotion_analysis(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
