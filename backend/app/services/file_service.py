import re
from pathlib import Path

import pandas as pd

ALLOWED_UPLOAD_EXTENSIONS = {".csv", ".txt", ".edf", ".set"}
MAX_UPLOAD_SIZE_BYTES = 10 * 1024 * 1024


def sanitize_filename(filename: str | None) -> str:
    raw_name = Path(filename or "").name.strip()
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", raw_name)
    safe_name = safe_name.strip("._")

    if not safe_name:
        return "upload.dat"

    return safe_name[:120]


def validate_uploaded_file(filename: str | None, file_size_bytes: int) -> str:
    safe_name = sanitize_filename(filename)
    suffix = Path(safe_name).suffix.lower()

    if suffix not in ALLOWED_UPLOAD_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_UPLOAD_EXTENSIONS))
        raise ValueError(f"不支持的文件类型，仅允许上传：{allowed}")

    if file_size_bytes <= 0:
        raise ValueError("上传文件不能为空")

    if file_size_bytes > MAX_UPLOAD_SIZE_BYTES:
        max_size_mb = MAX_UPLOAD_SIZE_BYTES // 1024 // 1024
        raise ValueError(f"文件过大，当前最大允许 {max_size_mb} MB")

    return safe_name


def get_available_save_path(upload_dir: Path, filename: str) -> Path:
    candidate = upload_dir / filename
    if not candidate.exists():
        return candidate

    stem = candidate.stem
    suffix = candidate.suffix

    for index in range(1, 1000):
        indexed_candidate = upload_dir / f"{stem}_{index}{suffix}"
        if not indexed_candidate.exists():
            return indexed_candidate

    raise ValueError("无法生成可用的保存文件名，请稍后重试")


def check_eeg_csv_columns(columns: list[str]) -> dict:
    """Detect whether a CSV column set looks like EEG data."""
    common_time_columns = {"time", "timestamp", "sample_time"}
    common_eeg_channels = {
        "FP1", "FP2", "F3", "F4", "F7", "F8",
        "C3", "C4", "CZ",
        "P3", "P4", "PZ",
        "O1", "O2",
        "T3", "T4", "T5", "T6",
    }

    normalized_columns = [col.strip() for col in columns]
    upper_columns = [col.upper() for col in normalized_columns]

    detected_time_columns = [
        col for col in normalized_columns
        if col.lower() in common_time_columns
    ]

    detected_channels = [
        col for col, upper_col in zip(normalized_columns, upper_columns)
        if upper_col in common_eeg_channels
    ]

    is_possible_eeg = len(detected_channels) >= 2

    reasons = []
    if not detected_channels:
        reasons.append("未检测到常见 EEG 通道列")
    elif len(detected_channels) < 2:
        reasons.append("检测到的 EEG 通道列过少")

    if not detected_time_columns:
        reasons.append("未检测到明显的时间列，但仍可能是可用数据")

    return {
        "is_possible_eeg": is_possible_eeg,
        "detected_time_columns": detected_time_columns,
        "detected_channels": detected_channels,
        "channel_count": len(detected_channels),
        "check_reasons": reasons,
    }


def save_uploaded_file(content: bytes, filename: str, upload_dir: Path) -> Path:
    upload_dir.mkdir(exist_ok=True)
    safe_name = validate_uploaded_file(filename, len(content))
    save_path = get_available_save_path(upload_dir, safe_name)

    with open(save_path, "wb") as f:
        f.write(content)

    return save_path


def parse_uploaded_file(save_path: Path, file_size_bytes: int) -> dict:
    file_info = {
        "message": "文件上传成功",
        "file_name": save_path.name,
        "saved_path": str(save_path),
        "file_size_bytes": file_size_bytes,
    }

    if save_path.suffix.lower() == ".csv":
        try:
            df = pd.read_csv(save_path)

            file_info["file_type"] = "csv"
            file_info["row_count"] = len(df)
            file_info["column_count"] = len(df.columns)
            file_info["columns"] = df.columns.tolist()
            file_info["preview"] = df.head(5).fillna("").to_dict(orient="records")
            file_info["eeg_check"] = check_eeg_csv_columns(df.columns.tolist())

            return file_info

        except Exception as e:
            file_info["file_type"] = "csv"
            file_info["parse_status"] = "failed"
            file_info["error"] = str(e)
            return file_info

    text_preview = []
    line_count = 0

    try:
        with open(save_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            line_count = len(lines)
            text_preview = [line.strip() for line in lines[:5]]
    except UnicodeDecodeError:
        text_preview = ["当前文件不是 UTF-8 文本文件，暂不进行文本预览。"]

    file_info["file_type"] = "text_or_other"
    file_info["line_count"] = line_count
    file_info["preview"] = text_preview

    return file_info
