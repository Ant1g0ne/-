from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.record_service import (
    clear_analysis_records,
    list_analysis_records,
    save_analysis_record,
)

router = APIRouter()


class AnalysisRecordPayload(BaseModel):
    record: dict[str, Any]


@router.get("/api/analysis-records")
def get_analysis_records():
    return {"records": list_analysis_records()}


@router.post("/api/analysis-records")
def create_analysis_record(payload: AnalysisRecordPayload):
    try:
        record = save_analysis_record(payload.record)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"record": record}


@router.delete("/api/analysis-records")
def delete_analysis_records():
    clear_analysis_records()
    return {"message": "分析记录已清空"}
