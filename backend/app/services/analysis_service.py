from app.schemas.analyze import (
    AnalyzeApiRequest,
    AnalyzeResponse,
    ChannelFeatureSummary,
    FeatureSummary,
)
from app.services.feature_service import extract_features_from_upload
from app.services.model_service import predict_emotion


def run_emotion_analysis(data: AnalyzeApiRequest) -> AnalyzeResponse:
    """Run the emotion analysis workflow and adapt model output to the API schema."""
    model_name = data.model_name or "feature-mock-v1"
    features = extract_features_from_upload(
        file_name=data.file_name,
        sample_rate=data.sample_rate,
        channels=data.channels,
    )
    prediction = predict_emotion(
        model_name=model_name,
        features=features,
    )

    notes = f" 注意：{'；'.join(features.quality_notes)}。" if features.quality_notes else ""

    return AnalyzeResponse(
        emotion=prediction.emotion,
        confidence=prediction.confidence,
        model_name=prediction.model_name,
        model_source=prediction.model_source,
        model_message=prediction.model_message,
        summary=(
            f"文件 {features.file_name} 已完成基础特征提取：读取 {features.row_count} 行、"
            f"{len(features.channels)} 个通道，采样率 {features.sample_rate} Hz，"
            f"估算时长 {features.duration_seconds} 秒。当前使用 {prediction.model_name} 模型生成情绪预测，"
            f"模型来源为 {prediction.model_source}。{prediction.model_message}"
            f"关键依据包括通道 RMS、信号波动和频段能量占比。{notes}"
        ),
        feature_summary=FeatureSummary(
            file_name=features.file_name,
            sample_rate=features.sample_rate,
            row_count=features.row_count,
            duration_seconds=features.duration_seconds,
            channel_count=len(features.channels),
            quality_notes=features.quality_notes,
            channel_features=[
                ChannelFeatureSummary(
                    channel=item.channel,
                    mean=item.mean,
                    std=item.std,
                    rms=item.rms,
                    energy=item.energy,
                    peak_to_peak=item.peak_to_peak,
                )
                for item in features.channel_features
            ],
        ),
        top_features=prediction.top_features,
        channel_contributions=prediction.channel_contributions,
        band_contributions=prediction.band_contributions,
    )
