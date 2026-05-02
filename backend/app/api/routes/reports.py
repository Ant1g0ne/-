from fastapi import APIRouter

from app.services.report_service import list_model_reports

router = APIRouter()


@router.get("/api/model-reports")
def get_model_reports():
    return {
        "reports": list_model_reports(),
    }
