from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from app.schemas.analyze import BandContribution
from app.services.file_service import sanitize_filename


UPLOAD_DIR = Path("uploads")
TIME_COLUMNS = {"time", "timestamp", "sample_time"}
EEG_BANDS = {
    "Delta": (1.0, 4.0),
    "Theta": (4.0, 8.0),
    "Alpha": (8.0, 13.0),
    "Beta": (13.0, 30.0),
    "Gamma": (30.0, 45.0),
}


@dataclass(frozen=True)
class ChannelFeature:
    channel: str
    mean: float
    std: float
    rms: float
    energy: float
    peak_to_peak: float


@dataclass(frozen=True)
class FeatureSet:
    file_name: str
    sample_rate: int
    row_count: int
    duration_seconds: float
    channels: list[str]
    channel_features: list[ChannelFeature]
    band_contributions: list[BandContribution]
    quality_notes: list[str]
    raw_feature_row: dict[str, float]


def extract_features_from_upload(
    file_name: str,
    sample_rate: int,
    channels: list[str] | None = None,
    upload_dir: Path = UPLOAD_DIR,
) -> FeatureSet:
    """Extract basic numeric EEG features from an uploaded CSV file."""
    safe_name = sanitize_filename(file_name)
    file_path = upload_dir / safe_name

    if not file_path.exists():
        raise ValueError("找不到已上传的文件，请先上传后再分析")

    if file_path.suffix.lower() != ".csv":
        raise ValueError("当前分析管线暂只支持 CSV 文件")

    df = pd.read_csv(file_path)
    if df.empty:
        raise ValueError("CSV 文件没有可分析的数据行")

    raw_feature_row = _extract_raw_feature_row(df)
    selected_channels = _select_numeric_channels(df, channels)
    if not selected_channels:
        raise ValueError("CSV 文件中没有可用于分析的数值型 EEG 通道")

    numeric_df = df[selected_channels].apply(pd.to_numeric, errors="coerce")
    numeric_df = numeric_df.dropna(axis=1, how="all").fillna(0.0)
    selected_channels = numeric_df.columns.tolist()

    if not selected_channels:
        raise ValueError("CSV 文件中没有可用于分析的有效数值")

    values = numeric_df.to_numpy(dtype=float)
    channel_features = _build_channel_features(values, selected_channels)
    band_contributions = _estimate_band_contributions(values, sample_rate)
    duration_seconds = round(len(numeric_df) / max(sample_rate, 1), 3)

    quality_notes = []
    if len(numeric_df) < sample_rate:
        quality_notes.append("数据时长少于 1 秒，频段特征仅作粗略参考")
    if sample_rate <= 0:
        quality_notes.append("采样率无效，已按 1 Hz 兜底计算")

    return FeatureSet(
        file_name=safe_name,
        sample_rate=sample_rate,
        row_count=len(numeric_df),
        duration_seconds=duration_seconds,
        channels=selected_channels,
        channel_features=channel_features,
        band_contributions=band_contributions,
        quality_notes=quality_notes,
        raw_feature_row=raw_feature_row,
    )


def _extract_raw_feature_row(df: pd.DataFrame) -> dict[str, float]:
    """Keep first-row numeric columns so DEAP feature CSV can feed trained models."""
    if df.empty:
        return {}

    first_row = df.iloc[0]
    values = {}
    for column, value in first_row.items():
        numeric_value = pd.to_numeric(value, errors="coerce")
        if pd.notna(numeric_value):
            values[str(column)] = float(numeric_value)

    return values


def _select_numeric_channels(df: pd.DataFrame, requested_channels: list[str] | None) -> list[str]:
    if requested_channels:
        return [channel for channel in requested_channels if channel in df.columns]

    selected = []
    for column in df.columns:
        if column.strip().lower() in TIME_COLUMNS:
            continue
        numeric_series = pd.to_numeric(df[column], errors="coerce")
        if numeric_series.notna().any():
            selected.append(column)

    return selected


def _build_channel_features(values: np.ndarray, channels: list[str]) -> list[ChannelFeature]:
    features = []
    for index, channel in enumerate(channels):
        series = values[:, index]
        features.append(
            ChannelFeature(
                channel=channel,
                mean=round(float(np.mean(series)), 6),
                std=round(float(np.std(series)), 6),
                rms=round(float(np.sqrt(np.mean(np.square(series)))), 6),
                energy=round(float(np.sum(np.square(series))), 6),
                peak_to_peak=round(float(np.ptp(series)), 6),
            )
        )

    return features


def _estimate_band_contributions(values: np.ndarray, sample_rate: int) -> list[BandContribution]:
    safe_sample_rate = max(sample_rate, 1)
    sample_count = values.shape[0]

    if sample_count < 2:
        return [BandContribution(band=band, contribution=0.0) for band in EEG_BANDS]

    centered = values - np.mean(values, axis=0, keepdims=True)
    spectrum = np.fft.rfft(centered, axis=0)
    power = np.mean(np.abs(spectrum) ** 2, axis=1)
    frequencies = np.fft.rfftfreq(sample_count, d=1 / safe_sample_rate)

    band_powers = {}
    for band, (low, high) in EEG_BANDS.items():
        mask = (frequencies >= low) & (frequencies < high)
        band_powers[band] = float(np.sum(power[mask])) if np.any(mask) else 0.0

    total_power = sum(band_powers.values())
    if total_power <= 0:
        return [BandContribution(band=band, contribution=0.0) for band in EEG_BANDS]

    return [
        BandContribution(band=band, contribution=round(value / total_power, 4))
        for band, value in band_powers.items()
    ]
