# Emotion EEG Analysis Platform

这是一个面向 EEG 脑电情感分析与模型可解释性的前后端项目。当前项目已经具备本地可运行的主流程：上传 EEG CSV、解析文件、检测通道、提取基础 EEG 特征、运行模型边界预测、展示可解释性结果、保存历史记录，并支持基础系统设置。

## 当前能力

- 前端使用 Vite + React。
- 后端使用 FastAPI。
- 前端可检测后端连接状态。
- 前端可上传 CSV 文件，或使用内置示例 EEG 数据。
- 后端可保存并解析上传文件。
- 后端可检测常见 EEG 通道和时间列。
- `/api/upload` 负责上传和文件解析。
- `/api/analyze` 负责情感分析。
- 分析逻辑已从路由拆到 `backend/app/services/analysis_service.py`。
- 基础特征提取已拆到 `backend/app/services/feature_service.py`。
- 当前分析链路为：上传文件 -> 读取 CSV -> 提取通道统计/频段特征 -> 模型边界预测 -> 返回可解释结果。
- 已新增 DEAP 数据集训练骨架，位于 `backend/ml/`。
- 前端可展示文件摘要、EEG 检测、数据预览、情感类别、置信度、关键特征、通道贡献和频段贡献。
- 前端可将单次分析结果导出为 Markdown 或 JSON 报告。
- 前端有结果解读助手面板，可将当前分析结果作为上下文发送给 `/api/chat`。
- 前端有分析记录页面，历史记录会保存到后端 JSON 文件，并保留浏览器 `localStorage` 兜底。
- 前端有模型实验报告页面，可展示后端训练报告中的准确率、混淆矩阵和分类指标。
- 前端有系统设置页面，可配置后端地址、采样率和模型名称。
- 前端 API 请求已集中到 `frontend/src/services/apiClient.js`。
- 前端本地存储已集中到 `frontend/src/services/storage.js`。

## 项目结构

```text
emotion/
  backend/
    app/
      api/routes/
        analyze.py
        chat.py
        demo.py
        health.py
        records.py
        reports.py
        uploads.py
      schemas/
        analyze.py
        chat.py
      services/
        analysis_service.py
        feature_service.py
        file_service.py
        model_service.py
        record_service.py
        report_service.py
      core/
        config.py
      main.py
    data/
      README.md
    ml/
      deap_loader.py
      train_baseline.py
      README.md
    storage/
      analysis_records.json
    .env.example
    requirements.txt
  frontend/
    src/
      components/
      services/
        apiClient.js
        reportExport.js
        storage.js
      App.jsx
      main.jsx
    package.json
  docs/
    01_project_overview.md
    02_system_design.md
    03_api_design.md
    04_ml_experiment_design.md
    05_thesis_outline.md
    06_acceptance_checklist.md
    assets/
      architecture.mmd
  README.md
```

## 本地启动

建议统一使用 `127.0.0.1`，当前环境下它比 `localhost` 更稳定。

### 1. 启动后端

```powershell
cd backend
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

如果需要重新创建虚拟环境：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

后端地址：

- API: `http://127.0.0.1:8000`
- Health: `http://127.0.0.1:8000/api/health`
- Docs: `http://127.0.0.1:8000/docs`

### 2. 启动前端

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1
```

前端地址：

- `http://127.0.0.1:5173`

## 环境变量

后端提供了示例配置文件：

```text
backend/.env.example
```

如需配置聊天助手，将它复制为 `.env` 并填写真实 API Key：

```powershell
cd backend
copy .env.example .env
```

当前聊天接口读取：

- `DEEPSEEK_API_KEY`
- `DEEPSEEK_BASE_URL`
- `DEEPSEEK_MODEL`
- `FRONTEND_ORIGIN`
- `ALLOWED_ORIGINS`

注意：不要把真实 `.env` 提交到仓库。

配置读取逻辑位于：

```text
backend/app/core/config.py
```

后端启动时会自动读取 `backend/.env` 中的键值对；如果没有 `.env`，则使用本地开发默认值。

## 主要接口

### `GET /api/health`

检查后端是否在线。

返回示例：

```json
{ "status": "ok" }
```

### `POST /api/upload`

上传并解析文件。当前主要支持 CSV 预览和 EEG 通道检测。

上传限制：

- 允许扩展名：`.csv`、`.txt`、`.edf`、`.set`
- 最大文件大小：`10 MB`
- 空文件会被拒绝
- 不支持的扩展名会被拒绝
- 文件名会被清洗，只保留安全字符，避免路径穿越
- 如果文件名冲突，会自动追加数字后缀

返回内容包括：

- 文件名
- 文件类型
- 行数和列数
- 数据预览
- EEG 通道检测结果

### `POST /api/analyze`

运行情感分析。当前已经会读取上传后的 CSV 文件，提取基础通道统计和频段能量占比，再通过 `model_service.py` 中的模型边界生成预测结果。模型本身仍是启发式 mock，方便后续替换为真实 EEG 情感识别模型。

请求示例：

```json
{
  "file_name": "sample_eeg.csv",
  "sample_rate": 128,
  "channels": ["F3", "F4", "C3"],
  "model_name": "mock-emotion-v1"
}
```

返回内容包括：

- 情感类别
- 置信度
- 模型名称
- 模型来源
- 分析摘要
- 特征提取概览
- 关键特征
- 通道贡献
- 频段贡献

当前特征包括：

- 通道均值、标准差、RMS、能量、峰峰值
- Delta、Theta、Alpha、Beta、Gamma 频段能量占比
- 基于通道能量的贡献排序

模型来源说明：

- `trained_model`：已加载 `backend/ml/models/{model_name}.joblib` 中的训练模型。
- `heuristic_fallback`：未找到可用训练模型，使用当前启发式模型边界。
- `fallback:no_features`：没有可用特征时的兜底结果。

前端设置页已提供模型选项：

- `mock-emotion-v1`
- `deap_valence_random_forest`
- `deap_arousal_random_forest`

分析结果会返回 `model_message`，用于解释是否加载了真实模型，以及发生 fallback 的原因。

### `GET /api/model-reports`

读取 `backend/ml/reports/*.json` 中的训练报告，供前端“实验报告”页面展示。

返回内容包括：

- 训练目标和阈值
- 准确率
- 被试数量、样本行数、特征数量
- 混淆矩阵
- 分类报告
- 模型文件路径和特征表路径

### `/api/analysis-records`

管理分析历史记录。当前使用轻量 JSON 文件存储，路径为：

```text
backend/storage/analysis_records.json
```

接口包括：

- `GET /api/analysis-records`：读取分析记录
- `POST /api/analysis-records`：保存一条分析记录
- `DELETE /api/analysis-records`：清空分析记录

## DEAP 模型训练骨架

为了支撑本科毕设中的真实模型实验，仓库已新增 DEAP baseline 训练模块：

```text
backend/ml/
```

请将 DEAP 的 `data_preprocessed_python` 放到：

```text
data/data_preprocessed_python/
```

目录中应包含：

```text
s01.dat
s02.dat
...
s32.dat
```

当前训练骨架会从每个 trial 的前 32 个 EEG 通道提取：

- 每通道均值、标准差、RMS、能量、峰峰值
- 全局 Delta、Theta、Alpha、Beta、Gamma 频段能量占比

默认将 DEAP 的 `valence > 5` 转为二分类标签，也支持切换到 `arousal`、`dominance` 或 `liking`。

安装训练依赖：

```powershell
cd backend
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

训练 valence baseline：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml.train_baseline --target valence
```

快速试跑前 3 个被试：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml.train_baseline --target valence --max-subjects 3
```

检查 DEAP 数据是否放置正确：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\check-deap.ps1
```

训练脚本会输出：

- `backend/ml/models/`
- `backend/ml/reports/`
- `backend/ml/feature_tables/`

这些文件属于本地实验产物，默认不会提交到仓库。

当前已完成完整 DEAP baseline 与模型对比：

- `valence` RandomForest：Accuracy `57.81%`
- `arousal` RandomForest：Accuracy `60.94%`
- 对比模型：RandomForest、ExtraTrees、LogisticRegression、LinearSVM
- 数据规模：32 名被试，1280 条样本
- 特征数量：165
- 论文素材摘要：`docs/generated/experiment_summary.md`

## 验证命令

推荐直接运行一键验证脚本：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\verify.ps1
```

它会依次执行：

- 后端 `compileall`
- 后端 `pytest`
- 前端 `npm run lint`
- 前端 `npm run build`

前端：

```powershell
cd frontend
npm run lint
npm run build
```

后端：

```powershell
cd backend
.\.venv\Scripts\python.exe -m compileall app
.\.venv\Scripts\python.exe -m pytest
```

接口快速验证：

```powershell
cd backend
.\.venv\Scripts\python.exe -c "from fastapi.testclient import TestClient; from app.main import app; c=TestClient(app); print(c.get('/api/health').json())"
```

系统 smoke 测试：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\smoke.ps1
```

注意：`smoke.ps1` 需要前端和后端服务已经启动。它会检查页面可访问、后端健康、实验报告接口、上传、分析和分析记录接口。

## 已完成里程碑

- 项目基础框架搭建完成。
- 前后端本地可运行。
- 中文乱码已修复。
- 前端 lint 和 build 通过。
- 后端源码语法检查通过。
- 后端 `.venv` 已修复到可用状态。
- 上传解析闭环已完成。
- 情感分析接口已拆分为独立路由和 service。
- 前端分析结果展示已结构化。
- 浏览器内示例数据上传和分析流程已验证。
- 历史记录页面已完成。
- 系统设置页面已完成。
- 设置和历史记录已持久化到 `localStorage`。
- 前端 API 和 storage 已完成 service 封装。
- 前端聊天助手面板已接入 `/api/chat`，分析完成后会启用上下文问答入口。
- 聊天助手上下文已接入分析摘要、特征摘要、关键特征、通道贡献和频段贡献，并避免发送完整原始数据。
- 工程忽略文件和环境变量示例已补齐。
- 后端配置已集中到 `backend/app/core/config.py`，并支持读取 `backend/.env`。
- 聊天接口已改为读取配置中的 DeepSeek Key、Base URL 和模型名。
- 后端已新增 `backend/tests/test_api.py`，覆盖 health、upload、analyze 和 chat 未配置 Key 场景。
- 后端测试已配置 `backend/pytest.ini`，限定只收集 `tests` 目录。
- 已新增一键验证脚本 `scripts/verify.ps1`，用于统一运行后端和前端检查。
- 上传接口已增加文件大小限制、扩展名白名单、空文件拒绝、文件名清洗和冲突文件名处理。
- 后端测试已覆盖上传安全限制。
- 后端已新增基础 EEG 特征提取服务，并让 `/api/analyze` 基于上传 CSV 的真实数值特征生成结果。
- 已新增 DEAP 数据加载、特征表构建和 RandomForest baseline 训练入口。
- 后端测试已覆盖 DEAP `.dat` 读取和特征表构建。
- 分析接口已支持模型文件加载与 fallback 机制，方便后续把 DEAP 训练产物接入系统。
- 已新增模型实验报告接口和前端实验报告页面。
- 已新增单次分析结果导出，支持 Markdown 和 JSON。
- 已新增后端分析记录存储接口，前端历史记录会同步保存到后端并保留本地兜底。
- 已新增 `docs/` 毕设文档骨架，覆盖项目概览、系统设计、接口设计、实验设计和论文大纲。
- 已新增 demo 训练报告和系统验收清单，DEAP 数据未就位时也可完整演示实验报告页面。

## 后续建议

下一步可以继续做：

1. 下载并放置 DEAP `data_preprocessed_python`，运行 baseline 训练脚本。
2. 将训练得到的模型文件接入 `backend/app/services/model_service.py`。
3. 增加前端组件测试或端到端测试。
4. 将历史记录从 `localStorage` 迁移到后端数据库。
