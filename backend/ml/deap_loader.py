import pickle
import warnings
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd


LABEL_COLUMNS = ("valence", "arousal", "dominance", "liking")
EEG_CHANNEL_COUNT = 32
EEG_BANDS = {
    "delta": (1.0, 4.0),
    "theta": (4.0, 8.0),
    "alpha": (8.0, 13.0),
    "beta": (13.0, 30.0),
    "gamma": (30.0, 45.0),
}


def iter_subject_files(data_dir: Path) -> Iterable[Path]:
    """Yield DEAP subject files in a stable order."""
    return sorted(Path(data_dir).glob("s*.dat"))


def load_deap_subject(file_path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Load one DEAP preprocessed Python subject file.

    DEAP `.dat` files are pickled dictionaries containing `data` and `labels`.
    Depending on Python version, keys may be loaded as `str` or `bytes`, so we
    support both shapes here.
    """
    with open(file_path, "rb") as file:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            payload = pickle.load(file, encoding="latin1")

    data = payload.get("data", payload.get(b"data"))
    labels = payload.get("labels", payload.get(b"labels"))

    if data is None or labels is None:
        raise ValueError(f"{file_path} 不是有效的 DEAP preprocessed Python 文件")

    return np.asarray(data, dtype=float), np.asarray(labels, dtype=float)


def build_feature_table(
    data_dir: Path,
    target: str = "valence",
    threshold: float = 5.0,
    sample_rate: int = 128,
    max_subjects: int | None = None,
) -> pd.DataFrame:
    """Build a flat feature table from DEAP subject `.dat` files."""
    if target not in LABEL_COLUMNS:
        allowed = ", ".join(LABEL_COLUMNS)
        raise ValueError(f"未知标签 {target}，可选值：{allowed}")

    subject_files = list(iter_subject_files(data_dir))
    if max_subjects is not None:
        subject_files = subject_files[:max_subjects]

    if not subject_files:
        raise ValueError(f"未在 {data_dir} 找到 DEAP s*.dat 文件")

    target_index = LABEL_COLUMNS.index(target)
    rows = []

    for subject_file in subject_files:
        data, labels = load_deap_subject(subject_file)
        if data.ndim != 3 or labels.ndim != 2:
            raise ValueError(f"{subject_file} 的 data/labels 维度不符合 DEAP 格式")

        trial_count = min(data.shape[0], labels.shape[0])
        for trial_index in range(trial_count):
            label_score = float(labels[trial_index, target_index])
            row = {
                "subject": subject_file.stem,
                "trial": trial_index,
                "target": target,
                "label_score": round(label_score, 6),
                "label": int(label_score > threshold),
            }
            row.update(extract_trial_features(data[trial_index], sample_rate=sample_rate))
            rows.append(row)

    return pd.DataFrame(rows)


def extract_trial_features(trial_signal: np.ndarray, sample_rate: int = 128) -> dict[str, float]:
    """Extract baseline statistical and frequency features from one trial."""
    eeg_signal = np.asarray(trial_signal[:EEG_CHANNEL_COUNT], dtype=float)
    safe_sample_rate = max(sample_rate, 1)
    features = {}

    for channel_index, series in enumerate(eeg_signal, start=1):
        prefix = f"ch{channel_index:02d}"
        features[f"{prefix}_mean"] = round(float(np.mean(series)), 6)
        features[f"{prefix}_std"] = round(float(np.std(series)), 6)
        features[f"{prefix}_rms"] = round(float(np.sqrt(np.mean(np.square(series)))), 6)
        features[f"{prefix}_energy"] = round(float(np.sum(np.square(series))), 6)
        features[f"{prefix}_ptp"] = round(float(np.ptp(series)), 6)

    band_ratios = _estimate_global_band_ratios(eeg_signal, safe_sample_rate)
    features.update({f"band_{band}_ratio": value for band, value in band_ratios.items()})

    return features


def save_feature_table(feature_table: pd.DataFrame, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    feature_table.to_csv(output_path, index=False, encoding="utf-8")
    return output_path


def _estimate_global_band_ratios(eeg_signal: np.ndarray, sample_rate: int) -> dict[str, float]:
    sample_count = eeg_signal.shape[1]
    if sample_count < 2:
        return {band: 0.0 for band in EEG_BANDS}

    centered = eeg_signal - np.mean(eeg_signal, axis=1, keepdims=True)
    spectrum = np.fft.rfft(centered, axis=1)
    power = np.mean(np.abs(spectrum) ** 2, axis=0)
    frequencies = np.fft.rfftfreq(sample_count, d=1 / sample_rate)

    band_powers = {}
    for band, (low, high) in EEG_BANDS.items():
        mask = (frequencies >= low) & (frequencies < high)
        band_powers[band] = float(np.sum(power[mask])) if np.any(mask) else 0.0

    total_power = sum(band_powers.values())
    if total_power <= 0:
        return {band: 0.0 for band in EEG_BANDS}

    return {
        band: round(power_value / total_power, 6)
        for band, power_value in band_powers.items()
    }
