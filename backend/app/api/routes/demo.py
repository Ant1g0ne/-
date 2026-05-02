from fastapi import APIRouter

from app.schemas.analyze import AnalyzeRequest

router = APIRouter()


@router.get("/api/user/{user_id}")
def get_user(user_id: int):
    return {
        "user_id": user_id,
        "message": f"user {user_id} found",
    }


@router.get("/api/search")
def search_data(keyword: str, limit: int = 10):
    return {
        "keyword": keyword,
        "limit": limit,
        "message": "search success",
    }


@router.post("/api/test-analyze")
def demo_analyze(data: AnalyzeRequest):
    return {
        "file_name": data.file_name,
        "sample_rate": data.sample_rate,
        "duration": data.duration,
        "emotion": "positive",
        "confidence": 0.91,
        "message": "test analyze success",
    }
