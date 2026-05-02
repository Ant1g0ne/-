from typing import Optional

from pydantic import BaseModel


class AnalyzeRequest(BaseModel):
    """Simple analysis request used by the early test endpoint."""

    file_name: str
    sample_rate: int
    duration: Optional[float] = None


class AnalyzeApiRequest(BaseModel):
    """Formal analysis request for the emotion analysis endpoint."""

    file_name: str
    sample_rate: int = 128
    subject_id: Optional[str] = None
    channels: Optional[list[str]] = None
    model_name: Optional[str] = None
    remark: Optional[str] = None


class FeatureItem(BaseModel):
    name: str
    importance: float


class ChannelContribution(BaseModel):
    channel: str
    contribution: float


class BandContribution(BaseModel):
    band: str
    contribution: float


class ChannelFeatureSummary(BaseModel):
    channel: str
    mean: float
    std: float
    rms: float
    energy: float
    peak_to_peak: float


class FeatureSummary(BaseModel):
    file_name: str
    sample_rate: int
    row_count: int
    duration_seconds: float
    channel_count: int
    quality_notes: list[str]
    channel_features: list[ChannelFeatureSummary]


class AnalyzeResponse(BaseModel):
    emotion: str
    confidence: float
    model_name: str
    model_source: str
    model_message: str
    summary: str
    feature_summary: FeatureSummary
    top_features: list[FeatureItem]
    channel_contributions: list[ChannelContribution]
    band_contributions: list[BandContribution]
