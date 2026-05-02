from app.services.record_service import (
    clear_analysis_records,
    list_analysis_records,
    save_analysis_record,
)


def test_save_analysis_record_dedupes_and_keeps_newest_first(tmp_path):
    records_path = tmp_path / "analysis_records.json"
    first_record = {"id": "record-1", "createdAt": "2026-01-01T00:00:00Z"}
    second_record = {"id": "record-2", "createdAt": "2026-01-02T00:00:00Z"}
    updated_first_record = {"id": "record-1", "createdAt": "2026-01-03T00:00:00Z"}

    save_analysis_record(first_record, records_path=records_path)
    save_analysis_record(second_record, records_path=records_path)
    save_analysis_record(updated_first_record, records_path=records_path)

    records = list_analysis_records(records_path=records_path)

    assert [record["id"] for record in records] == ["record-1", "record-2"]
    assert records[0]["createdAt"] == "2026-01-03T00:00:00Z"


def test_clear_analysis_records(tmp_path):
    records_path = tmp_path / "analysis_records.json"
    save_analysis_record({"id": "record-1"}, records_path=records_path)

    clear_analysis_records(records_path=records_path)

    assert list_analysis_records(records_path=records_path) == []
