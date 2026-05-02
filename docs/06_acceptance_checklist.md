# 系统验收清单

这份清单用于演示、录屏、答辩前自测。当前 DEAP 数据集尚未就位时，也可以通过内置示例数据和 demo 训练报告完成系统主流程展示。

## 启动检查

- [ ] 后端可启动：`http://127.0.0.1:8000/api/health` 返回 `{"status":"ok"}`。
- [ ] 前端可启动：`http://127.0.0.1:5173` 正常打开。
- [ ] 前端左下角显示后端已连接。
- [ ] 一键验证脚本通过：`powershell -ExecutionPolicy Bypass -File .\scripts\verify.ps1`。
- [ ] 前后端启动后，smoke 测试通过：`powershell -ExecutionPolicy Bypass -File .\scripts\smoke.ps1`。

## 实时分析面板

- [ ] 点击“加载示例数据”。
- [ ] 文件上传成功，显示文件名、文件类型、行列数和文件大小。
- [ ] EEG 数据检测显示疑似 EEG 数据。
- [ ] 能看到检测到的通道和时间列。
- [ ] 能看到数据预览表格。
- [ ] 点击“运行情感分析”。
- [ ] 显示情感类别、置信度、模型名称和模型来源。
- [ ] 显示特征提取概览。
- [ ] 显示通道统计表。
- [ ] 显示关键特征、通道贡献和频段贡献。

## 分析结果导出

- [ ] 点击“导出 Markdown”，浏览器下载 `.md` 报告。
- [ ] 点击“导出 JSON”，浏览器下载 `.json` 报告。
- [ ] Markdown 报告包含文件信息、EEG 检测、分析结论、特征概览和贡献度。
- [ ] JSON 报告包含完整结构化分析结果。

## 分析记录

- [ ] 完成一次分析后，进入“分析记录”页面。
- [ ] 页面显示刚刚完成的分析记录。
- [ ] 点击记录后，右侧详情显示情感类别、摘要和贡献度。
- [ ] 点击“清空记录”后，记录列表为空。
- [ ] 后端在线时，记录会同步保存到后端 JSON 文件。

## 实验报告

- [ ] 进入“实验报告”页面。
- [ ] 在未下载 DEAP 数据前，也能看到 demo baseline 报告。
- [ ] 页面显示准确率、标签阈值、采样率、被试数量、样本行数和特征数量。
- [ ] 页面显示混淆矩阵。
- [ ] 页面显示 Precision、Recall 和 F1。
- [ ] 页面提示 demo 报告仅用于页面验收。

## 系统设置

- [ ] 进入“模型设置”页面。
- [ ] 能修改后端接口地址。
- [ ] 能修改采样率。
- [ ] 能修改模型名称。
- [ ] 保存后，新的分析请求会使用更新后的设置。

## 结果解读助手

- [ ] 未完成分析时，输入框处于禁用状态。
- [ ] 完成分析后，助手显示已连接分析上下文。
- [ ] 上下文范围显示通道、频段和关键特征数量。
- [ ] 如果未配置 DeepSeek API Key，发送后会显示明确错误提示。
- [ ] 如果配置了 DeepSeek API Key，助手能基于当前结果进行解释。

## DEAP 数据就位后的扩展验收

- [ ] 将 `data_preprocessed_python` 放入 `data/data_preprocessed_python/`。
- [ ] 运行 DEAP 检查：`powershell -ExecutionPolicy Bypass -File .\scripts\check-deap.ps1`。
- [ ] 运行快速训练：`.\.venv\Scripts\python.exe -m ml.train_baseline --target valence --max-subjects 3`。
- [ ] 生成 `backend/ml/reports/*.json`。
- [ ] 实验报告页优先展示真实训练报告。
- [ ] 生成 `backend/ml/models/*.joblib`。
- [ ] 设置页面中填写对应模型名称。
- [ ] 分析结果中的模型来源显示为 `trained_model` 或明确 fallback 原因。
