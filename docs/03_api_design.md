# 接口设计

## `GET /api/health`

用于检查后端服务是否在线。

响应示例：

```json
{
  "status": "ok"
}
```

## `POST /api/upload`

上传并解析 EEG 文件。

当前限制：

- 允许扩展名：`.csv`、`.txt`、`.edf`、`.set`
- 最大文件大小：10 MB
- 空文件拒绝
- 文件名清洗，避免路径穿越

响应字段：

- `file_name`
- `saved_path`
- `file_size_bytes`
- `file_type`
- `row_count`
- `column_count`
- `columns`
- `preview`
- `eeg_check`

## `POST /api/analyze`

运行情感分析。

请求示例：

```json
{
  "file_name": "sample_eeg.csv",
  "sample_rate": 128,
  "channels": ["F3", "F4", "C3"],
  "model_name": "mock-emotion-v1"
}
```

响应字段：

- `emotion`
- `confidence`
- `model_name`
- `model_source`
- `summary`
- `feature_summary`
- `top_features`
- `channel_contributions`
- `band_contributions`

模型来源：

- `trained_model`：加载训练模型得到结果。
- `heuristic_fallback`：使用启发式 fallback。
- `fallback:no_features`：没有可用特征时的兜底结果。

## `POST /api/chat`

调用 DeepSeek 兼容接口，对当前分析结果进行自然语言解释。

请求字段：

- `messages`
- `context`

说明：

- 如果未配置 `DEEPSEEK_API_KEY`，接口会返回错误提示。
- 前端传入的是摘要、特征和贡献度，不发送完整原始 CSV。

## `/api/analysis-records`

管理分析历史记录。

### `GET /api/analysis-records`

读取分析记录。

### `POST /api/analysis-records`

保存一条分析记录。

请求示例：

```json
{
  "record": {
    "id": "record-id",
    "createdAt": "2026-04-27T00:00:00.000Z",
    "uploadResult": {},
    "analysisResult": {},
    "settingsSnapshot": {}
  }
}
```

### `DELETE /api/analysis-records`

清空分析记录。

## `GET /api/model-reports`

读取模型训练报告。

响应字段：

- `target`
- `threshold`
- `sample_rate`
- `subjects_used`
- `rows`
- `feature_count`
- `accuracy`
- `confusion_matrix`
- `classification_report`
- `model_path`
- `feature_table_path`
