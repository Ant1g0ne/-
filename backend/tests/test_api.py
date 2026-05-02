from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from app.services.feature_service import extract_features_from_upload
from app.services.model_service import build_model_input_row, predict_emotion


client = TestClient(app)
UPLOAD_DIR = Path("uploads")
REPORT_DIR = Path("ml/reports")


def test_health_check():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_upload_csv_returns_eeg_check():
    csv_content = "time,F3,F4,C3\n0,1,2,3\n1,2,3,4\n"
    file_name = f"pytest_{uuid4().hex}.csv"
    uploaded_path = UPLOAD_DIR / file_name

    try:
        response = client.post(
            "/api/upload",
            files={"file": (file_name, csv_content, "text/csv")},
        )
    finally:
        uploaded_path.unlink(missing_ok=True)

    assert response.status_code == 200
    payload = response.json()
    assert payload["file_name"] == file_name
    assert payload["file_type"] == "csv"
    assert payload["row_count"] == 2
    assert payload["column_count"] == 4
    assert payload["eeg_check"]["is_possible_eeg"] is True
    assert payload["eeg_check"]["detected_time_columns"] == ["time"]
    assert payload["eeg_check"]["detected_channels"] == ["F3", "F4", "C3"]


def test_upload_rejects_unsupported_extension():
    response = client.post(
        "/api/upload",
        files={"file": ("unsafe.exe", "not allowed", "application/octet-stream")},
    )

    assert response.status_code == 400
    assert "不支持的文件类型" in response.json()["detail"]


def test_upload_rejects_empty_file():
    response = client.post(
        "/api/upload",
        files={"file": ("empty.csv", b"", "text/csv")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "上传文件不能为空"


def test_upload_sanitizes_path_like_filename():
    csv_content = "time,F3,F4\n0,1,2\n"
    uploaded_path = UPLOAD_DIR / "evil.csv"

    try:
        response = client.post(
            "/api/upload",
            files={"file": ("../evil.csv", csv_content, "text/csv")},
        )
    finally:
        uploaded_path.unlink(missing_ok=True)

    assert response.status_code == 200
    payload = response.json()
    assert payload["file_name"] == "evil.csv"
    assert Path(payload["saved_path"]).parent == UPLOAD_DIR


def test_predict_emotion_model_boundary_returns_stable_shape():
    prediction = predict_emotion(
        model_name="pytest-model",
        channels=["F3", "F4", "C3"],
    )

    assert prediction.emotion == "positive"
    assert prediction.confidence == 0.89
    assert prediction.model_source == "fallback:no_features"
    assert "未提供可用特征" in prediction.model_message
    assert len(prediction.top_features) == 3
    assert len(prediction.channel_contributions) == 3
    assert prediction.channel_contributions[0].channel == "F3"
    assert len(prediction.band_contributions) == 3


def test_extract_features_from_uploaded_csv():
    file_name = f"pytest_features_{uuid4().hex}.csv"
    uploaded_path = UPLOAD_DIR / file_name
    rows = [
        "time,F3,F4,C3",
        *[f"{index / 128:.3f},{index + 1},{index + 2},{index + 3}" for index in range(32)],
    ]

    try:
        UPLOAD_DIR.mkdir(exist_ok=True)
        uploaded_path.write_text("\n".join(rows), encoding="utf-8")
        features = extract_features_from_upload(
            file_name=file_name,
            sample_rate=128,
            channels=["F3", "F4", "C3"],
        )
    finally:
        uploaded_path.unlink(missing_ok=True)

    assert features.file_name == file_name
    assert features.row_count == 32
    assert features.channels == ["F3", "F4", "C3"]
    assert len(features.channel_features) == 3
    assert len(features.band_contributions) == 5


def test_analyze_returns_feature_based_result():
    file_name = f"pytest_analyze_{uuid4().hex}.csv"
    uploaded_path = UPLOAD_DIR / file_name
    rows = [
        "time,F3,F4,C3",
        *[f"{index / 128:.3f},{index + 1},{index + 2},{index + 3}" for index in range(32)],
    ]

    try:
        UPLOAD_DIR.mkdir(exist_ok=True)
        uploaded_path.write_text("\n".join(rows), encoding="utf-8")

        response = client.post(
            "/api/analyze",
            json={
                "file_name": file_name,
                "sample_rate": 128,
                "channels": ["F3", "F4", "C3"],
                "model_name": "pytest-model",
            },
        )
    finally:
        uploaded_path.unlink(missing_ok=True)

    assert response.status_code == 200
    payload = response.json()
    assert payload["emotion"] in {"positive", "neutral"}
    assert 0.0 <= payload["confidence"] <= 1.0
    assert payload["model_name"] == "pytest-model"
    assert payload["model_source"] == "heuristic_fallback"
    assert "未找到模型文件" in payload["model_message"]
    assert "pytest-model" in payload["summary"]
    assert "基础特征提取" in payload["summary"]
    assert "128 Hz" in payload["summary"]
    assert payload["feature_summary"]["row_count"] == 32
    assert payload["feature_summary"]["channel_count"] == 3
    assert len(payload["feature_summary"]["channel_features"]) == 3
    assert len(payload["top_features"]) == 3
    assert len(payload["channel_contributions"]) == 3
    assert len(payload["band_contributions"]) == 5


def test_model_input_row_maps_feature_set_to_training_columns():
    file_name = f"pytest_model_input_{uuid4().hex}.csv"
    uploaded_path = UPLOAD_DIR / file_name
    rows = [
        "time,F3,F4",
        "0.000,1,3",
        "0.008,2,4",
    ]

    try:
        UPLOAD_DIR.mkdir(exist_ok=True)
        uploaded_path.write_text("\n".join(rows), encoding="utf-8")
        features = extract_features_from_upload(
            file_name=file_name,
            sample_rate=128,
            channels=["F3", "F4"],
        )
        model_input = build_model_input_row(
            features,
            feature_columns=["ch01_mean", "ch02_mean", "band_alpha_ratio"],
        )
    finally:
        uploaded_path.unlink(missing_ok=True)

    assert model_input.shape == (1, 3)
    assert model_input.loc[0, "ch01_mean"] == 1.5
    assert model_input.loc[0, "ch02_mean"] == 3.5


def test_analyze_rejects_missing_upload():
    response = client.post(
        "/api/analyze",
        json={
            "file_name": f"missing_{uuid4().hex}.csv",
            "sample_rate": 256,
            "channels": ["F3", "F4", "C3"],
            "model_name": "pytest-model",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "找不到已上传的文件，请先上传后再分析"


def test_chat_requires_api_key_when_not_configured():
    response = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "解释一下当前分析结果"}]},
    )

    assert response.status_code == 500
    assert "未配置 DeepSeek API Key" in response.json()["detail"]


def test_model_reports_endpoint_reads_training_report():
    report_path = REPORT_DIR / f"pytest_report_{uuid4().hex}.json"
    report_payload = """{
      "target": "valence",
      "threshold": 5.0,
      "sample_rate": 128,
      "subjects_used": 3,
      "rows": 120,
      "feature_count": 165,
      "accuracy": 0.75,
      "confusion_matrix": [[10, 2], [4, 14]],
      "model_path": "ml/models/deap_valence_random_forest.joblib",
      "feature_table_path": "ml/feature_tables/deap_valence_features.csv",
      "classification_report": {
        "0": {"precision": 0.71, "recall": 0.83, "f1-score": 0.77},
        "1": {"precision": 0.88, "recall": 0.78, "f1-score": 0.82}
      }
    }"""

    try:
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report_payload, encoding="utf-8")

        response = client.get("/api/model-reports")
    finally:
        report_path.unlink(missing_ok=True)

    assert response.status_code == 200
    reports = response.json()["reports"]
    matching_report = next(report for report in reports if report["file_name"] == report_path.name)
    assert matching_report["target"] == "valence"
    assert matching_report["accuracy"] == 0.75
    assert matching_report["confusion_matrix"] == [[10, 2], [4, 14]]
