import json
from pathlib import Path
from typing import Any


REPORT_DIR = Path("ml/reports")
DEMO_REPORT_DIR = Path("ml/demo_reports")


def list_model_reports(report_dir: Path = REPORT_DIR) -> list[dict[str, Any]]:
    """Read model training report JSON files in newest-first order."""
    reports = _read_reports(report_dir, is_demo=False)
    demo_reports = _read_reports(DEMO_REPORT_DIR, is_demo=True)

    return reports + demo_reports


def _read_reports(report_dir: Path, is_demo: bool) -> list[dict[str, Any]]:
    if not report_dir.exists():
        return []

    reports = []
    for report_path in sorted(report_dir.glob("*.json"), key=lambda path: path.stat().st_mtime, reverse=True):
        try:
            payload = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue

        if "accuracy" not in payload:
            continue

        reports.append(_normalize_report(report_path, payload, is_demo=is_demo))

    return reports


def _normalize_report(report_path: Path, payload: dict[str, Any], is_demo: bool) -> dict[str, Any]:
    return {
        "file_name": report_path.name,
        "is_demo": is_demo,
        "target": payload.get("target", "unknown"),
        "model_type": payload.get("model_type", "random_forest"),
        "model_label": payload.get("model_label", "RandomForestClassifier"),
        "threshold": payload.get("threshold"),
        "sample_rate": payload.get("sample_rate"),
        "subjects_used": payload.get("subjects_used"),
        "rows": payload.get("rows"),
        "feature_count": payload.get("feature_count"),
        "accuracy": payload.get("accuracy"),
        "confusion_matrix": payload.get("confusion_matrix", []),
        "model_path": payload.get("model_path"),
        "feature_table_path": payload.get("feature_table_path"),
        "report_path": payload.get("report_path", str(report_path)),
        "classification_report": payload.get("classification_report", {}),
        "note": payload.get("note"),
    }
