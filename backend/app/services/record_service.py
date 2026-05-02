import json
from pathlib import Path
from typing import Any


RECORDS_PATH = Path("storage/analysis_records.json")
MAX_RECORDS = 200


def list_analysis_records(records_path: Path = RECORDS_PATH) -> list[dict[str, Any]]:
    if not records_path.exists():
        return []

    try:
        payload = json.loads(records_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    records = payload.get("records", []) if isinstance(payload, dict) else []
    return records if isinstance(records, list) else []


def save_analysis_record(record: dict[str, Any], records_path: Path = RECORDS_PATH) -> dict[str, Any]:
    if not isinstance(record, dict):
        raise ValueError("分析记录格式无效")

    record_id = record.get("id")
    if not record_id:
        raise ValueError("分析记录缺少 id")

    records = list_analysis_records(records_path)
    deduped_records = [item for item in records if item.get("id") != record_id]
    next_records = [record, *deduped_records][:MAX_RECORDS]
    _write_records(next_records, records_path)

    return record


def clear_analysis_records(records_path: Path = RECORDS_PATH) -> None:
    _write_records([], records_path)


def _write_records(records: list[dict[str, Any]], records_path: Path) -> None:
    records_path.parent.mkdir(parents=True, exist_ok=True)
    records_path.write_text(
        json.dumps({"records": records}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
