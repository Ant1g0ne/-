# 系统设计

## 总体架构

系统采用前后端分离架构：

- 前端：Vite + React，负责数据上传、结果展示、历史记录、实验报告和用户交互。
- 后端：FastAPI，负责文件校验、数据解析、特征提取、模型预测、聊天接口和记录持久化。
- 机器学习模块：位于 `backend/ml/`，负责 DEAP 数据读取、特征表构建、baseline 模型训练和报告输出。

## 模块划分

### 前端模块

- `Dashboard`：上传 EEG 文件、运行分析、展示情感识别结果和可解释性结果。
- `HistoryPanel`：展示历史分析记录，支持查看和清空。
- `ReportsPanel`：展示模型训练报告、准确率、混淆矩阵和分类指标。
- `SettingsPanel`：配置后端地址、采样率和模型名称。
- `ChatPanel`：基于当前分析结果进行自然语言问答。

### 后端模块

- `uploads.py`：处理文件上传。
- `analyze.py`：处理情感分析请求。
- `chat.py`：处理 DeepSeek 解读请求。
- `records.py`：处理分析记录读写。
- `reports.py`：读取模型训练报告。
- `file_service.py`：文件名清洗、扩展名限制、大小限制、CSV 解析。
- `feature_service.py`：从上传 CSV 提取基础特征。
- `model_service.py`：模型加载、预测和 fallback。
- `record_service.py`：JSON 文件形式保存分析记录。
- `report_service.py`：读取训练报告 JSON。

## 数据流

1. 用户在前端上传 EEG CSV 文件。
2. 后端校验文件大小、扩展名和文件名安全性。
3. 后端保存文件并解析 CSV。
4. 前端展示文件摘要、预览和 EEG 通道检测结果。
5. 用户点击运行分析。
6. 后端读取上传文件，提取通道统计和频段特征。
7. 后端尝试加载训练模型；若不可用，则使用 fallback 预测。
8. 前端展示情感类别、置信度、特征摘要和贡献度。
9. 前端将分析记录保存到后端，同时保留本地兜底。
10. 用户可导出 Markdown/JSON 报告，或通过聊天助手解释结果。

## 存储设计

- 上传文件：`backend/uploads/`
- 分析记录：`backend/storage/analysis_records.json`
- DEAP 数据：`backend/data/deap/data_preprocessed_python/`
- 模型文件：`backend/ml/models/`
- 训练报告：`backend/ml/reports/`
- 特征表：`backend/ml/feature_tables/`

## 可扩展点

- 将 JSON 历史记录迁移到 SQLite 或 MySQL。
- 将 mock/fallback 模型替换为真实 DEAP 训练模型。
- 增加 SHAP/LIME 等可解释性方法。
- 增加前端端到端测试。
- 增加用户账号和多实验管理。
