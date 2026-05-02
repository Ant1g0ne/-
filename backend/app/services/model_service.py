from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from app.schemas.analyze import (
    BandContribution,
    ChannelContribution,
    FeatureItem,
)
from app.services.feature_service import FeatureSet


MODEL_DIR = Path("ml/models")
EMOTION_LABELS = {
    0: "neutral",
    1: "positive",
}


@dataclass(frozen=True)
class ModelPrediction:
    emotion: str
    confidence: float
    model_name: str
    model_source: str
    model_message: str
    top_features: list[FeatureItem]
    channel_contributions: list[ChannelContribution]
    band_contributions: list[BandContribution]


def predict_emotion(
    model_name: str,
    features: FeatureSet | None = None,
    channels: list[str] | None = None,
    model_dir: Path = MODEL_DIR,
) -> ModelPrediction:
    """Predict emotion with a saved model when available, otherwise fallback.

    A trained DEAP baseline saved by `ml.train_baseline` can be dropped into
    `backend/ml/models`. If it is absent, the app keeps working with the
    deterministic heuristic fallback.
    """
    if features is None:
        return _fallback_prediction(
            selected_channels=channels or ["F3", "F4", "C3"],
            model_name=model_name,
            model_source="fallback:no_features",
            model_message="未提供可用特征，已返回固定兜底结果。",
        )

    model_package = _load_model_package(model_name=model_name, model_dir=model_dir)
    if model_package is not None:
        try:
            return _predict_with_model_package(
                model_package=model_package,
                features=features,
                model_name=model_name,
            )
        except ValueError as exc:
            return _heuristic_prediction(
                features=features,
                model_name=model_name,
                model_message=(
                    f"已找到训练模型，但当前上传数据与模型训练特征不兼容：{exc}。"
                    "系统已自动切换到启发式 fallback，以保证分析流程不中断。"
                ),
            )

    return _heuristic_prediction(
        features=features,
        model_name=model_name,
        model_message=(
            f"未找到模型文件 ml/models/{model_name}.joblib，"
            "当前使用启发式 fallback。"
        ),
    )


def build_model_input_row(features: FeatureSet, feature_columns: list[str]) -> pd.DataFrame:
    """Adapt extracted app features to a saved model's feature column order."""
    values = {
        **features.raw_feature_row,
        **_flatten_feature_set(features),
    }
    missing_columns = [column for column in feature_columns if column not in values]
    if missing_columns:
        missing_preview = ", ".join(missing_columns[:5])
        raise ValueError(f"当前上传文件缺少模型所需特征：{missing_preview}")

    return pd.DataFrame([{column: values[column] for column in feature_columns}])


def _load_model_package(model_name: str, model_dir: Path) -> dict[str, Any] | None:
    model_path = model_dir / f"{model_name}.joblib"
    if not model_path.exists():
        return None

    try:
        import joblib
    except ImportError as exc:
        raise RuntimeError("缺少 joblib，无法加载已训练模型") from exc

    package = joblib.load(model_path)
    if not isinstance(package, dict) or "model" not in package or "feature_columns" not in package:
        raise ValueError(f"{model_path} 不是有效的模型包")

    return package


def _predict_with_model_package(
    model_package: dict[str, Any],
    features: FeatureSet,
    model_name: str,
) -> ModelPrediction:
    model = model_package["model"]
    feature_columns = list(model_package["feature_columns"])
    model_input = build_model_input_row(features, feature_columns)
    raw_prediction = model.predict(model_input)[0]
    emotion = EMOTION_LABELS.get(int(raw_prediction), str(raw_prediction))
    confidence = _extract_model_confidence(model, model_input)

    return ModelPrediction(
        emotion=emotion,
        confidence=confidence,
        model_name=model_name,
        model_source="trained_model",
        model_message="已加载本地训练模型并完成预测。",
        top_features=_build_model_feature_importance(model_package, feature_columns),
        channel_contributions=_build_channel_contributions(features),
        band_contributions=features.band_contributions,
    )


def _heuristic_prediction(
    features: FeatureSet,
    model_name: str,
    model_message: str,
) -> ModelPrediction:
    selected_channels = features.channels or ["F3", "F4", "C3"]
    band_scores = {
        item.band: item.contribution
        for item in features.band_contributions
    }
    arousal_score = band_scores.get("Beta", 0.0) + band_scores.get("Gamma", 0.0)
    calm_score = band_scores.get("Alpha", 0.0) + band_scores.get("Theta", 0.0)
    emotion = "positive" if arousal_score >= calm_score else "neutral"

    average_rms = _average([item.rms for item in features.channel_features])
    average_std = _average([item.std for item in features.channel_features])
    confidence = round(
        min(0.93, 0.58 + len(selected_channels) * 0.025 + abs(arousal_score - calm_score) * 0.2),
        2,
    )

    channel_contributions = _build_channel_contributions(features)
    strongest_band = max(features.band_contributions, key=lambda item: item.contribution, default=None)

    top_features = [
        FeatureItem(name="global_rms_mean", importance=round(min(average_rms / 100, 1.0), 4)),
        FeatureItem(name="signal_variability", importance=round(min(average_std / 50, 1.0), 4)),
        FeatureItem(
            name=f"{strongest_band.band.lower()}_power_ratio" if strongest_band else "band_power_ratio",
            importance=strongest_band.contribution if strongest_band else 0.0,
        ),
    ]

    return ModelPrediction(
        emotion=emotion,
        confidence=confidence,
        model_name=model_name,
        model_source="heuristic_fallback",
        model_message=model_message,
        top_features=top_features,
        channel_contributions=channel_contributions,
        band_contributions=features.band_contributions,
    )


def _fallback_prediction(
    selected_channels: list[str],
    model_name: str,
    model_source: str,
    model_message: str,
) -> ModelPrediction:
    """Keep a deterministic fallback for early tests and non-CSV experiments."""
    return ModelPrediction(
        emotion="positive",
        confidence=0.89,
        model_name=model_name,
        model_source=model_source,
        model_message=model_message,
        top_features=[
            FeatureItem(name="alpha_power_mean", importance=0.35),
            FeatureItem(name="beta_power_std", importance=0.22),
            FeatureItem(name="theta_ratio", importance=0.18),
        ],
        channel_contributions=[
            ChannelContribution(channel=selected_channels[0], contribution=0.31),
            ChannelContribution(
                channel=selected_channels[1] if len(selected_channels) > 1 else selected_channels[0],
                contribution=0.27,
            ),
            ChannelContribution(
                channel=selected_channels[2] if len(selected_channels) > 2 else selected_channels[0],
                contribution=0.16,
            ),
        ],
        band_contributions=[
            BandContribution(band="Alpha", contribution=0.85),
            BandContribution(band="Beta", contribution=0.60),
            BandContribution(band="Gamma", contribution=0.30),
        ],
    )


def _flatten_feature_set(features: FeatureSet) -> dict[str, float]:
    values = {}
    for index, item in enumerate(features.channel_features, start=1):
        prefix = f"ch{index:02d}"
        values[f"{prefix}_mean"] = item.mean
        values[f"{prefix}_std"] = item.std
        values[f"{prefix}_rms"] = item.rms
        values[f"{prefix}_energy"] = item.energy
        values[f"{prefix}_ptp"] = item.peak_to_peak

    for item in features.band_contributions:
        values[f"band_{item.band.lower()}_ratio"] = item.contribution

    return values


def _extract_model_confidence(model: Any, model_input: pd.DataFrame) -> float:
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(model_input)[0]
        return round(float(max(probabilities)), 4)

    return 0.5


def _build_model_feature_importance(
    model_package: dict[str, Any],
    feature_columns: list[str],
) -> list[FeatureItem]:
    model = model_package["model"]
    if not hasattr(model, "feature_importances_"):
        return []

    ranked = sorted(
        zip(feature_columns, model.feature_importances_),
        key=lambda item: float(item[1]),
        reverse=True,
    )

    return [
        FeatureItem(name=name, importance=round(float(importance), 4))
        for name, importance in ranked[:5]
    ]


def _build_channel_contributions(features: FeatureSet) -> list[ChannelContribution]:
    sorted_features = sorted(
        features.channel_features,
        key=lambda item: item.energy,
        reverse=True,
    )
    total_energy = sum(item.energy for item in sorted_features) or 1.0

    return [
        ChannelContribution(
            channel=item.channel,
            contribution=round(item.energy / total_energy, 4),
        )
        for item in sorted_features[:3]
    ]


def _average(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0
