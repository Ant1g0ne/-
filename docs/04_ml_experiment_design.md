# 机器学习实验设计

## 数据集选择

本项目计划使用 DEAP 数据集进行 EEG 情感识别实验。当前推荐使用：

```text
data_preprocessed_python
```

原因：

- 已完成基础预处理，适合 Python 直接读取。
- 每个被试一个 `.dat` 文件，结构统一。
- 包含 EEG 信号和 valence/arousal/dominance/liking 标签。

## 数据放置路径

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

## 数据格式

DEAP `data_preprocessed_python` 中每个文件通常包含：

- `data`：形状为 `trial x channel x signal`
- `labels`：形状为 `trial x 4`

标签顺序：

```text
valence, arousal, dominance, liking
```

## 标签构建

当前 baseline 采用二分类方式：

```text
label = 1 if score > 5 else 0
```

默认目标为 `valence`，也支持：

- `arousal`
- `dominance`
- `liking`

## 特征提取

当前从前 32 个 EEG 通道提取：

- 通道均值
- 通道标准差
- 通道 RMS
- 通道能量
- 通道峰峰值

同时估算全局频段能量占比：

- Delta：1-4 Hz
- Theta：4-8 Hz
- Alpha：8-13 Hz
- Beta：13-30 Hz
- Gamma：30-45 Hz

## 模型选择

当前 baseline 使用 RandomForestClassifier。

选择原因：

- 对小规模特征表比较稳健。
- 可直接提供 `feature_importances_`。
- 便于进行可解释性展示。
- 训练成本较低，适合本科毕设。

## 评估指标

训练脚本会输出：

- Accuracy
- Confusion Matrix
- Precision
- Recall
- F1-score

## 当前实验结果

当前已基于完整 DEAP `data_preprocessed_python` 跑通多模型 baseline 对比。实验设置如下：

- 被试数量：32
- 样本数量：1280
- 特征数量：165
- 采样率：128 Hz
- 标签阈值：`score > 5` 记为高情绪分组
- 划分方式：`train_test_split(test_size=0.25, random_state=42, stratify=y)`

### 模型对比表

| 目标 | 模型 | Accuracy | Precision(0) | Recall(0) | F1(0) | Precision(1) | Recall(1) | F1(1) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Arousal | RandomForest | 60.94% | 0.547 | 0.471 | 0.506 | 0.645 | 0.712 | 0.677 |
| Arousal | LinearSVM | 60.00% | 0.526 | 0.588 | 0.556 | 0.667 | 0.609 | 0.636 |
| Arousal | LogisticRegression | 59.69% | 0.522 | 0.610 | 0.563 | 0.671 | 0.587 | 0.626 |
| Arousal | ExtraTrees | 59.06% | 0.523 | 0.426 | 0.470 | 0.627 | 0.712 | 0.667 |
| Valence | RandomForest | 57.81% | 0.534 | 0.441 | 0.483 | 0.604 | 0.689 | 0.644 |
| Valence | ExtraTrees | 57.50% | 0.527 | 0.476 | 0.500 | 0.607 | 0.655 | 0.630 |
| Valence | LinearSVM | 53.75% | 0.484 | 0.531 | 0.507 | 0.589 | 0.542 | 0.565 |
| Valence | LogisticRegression | 53.12% | 0.478 | 0.538 | 0.507 | 0.585 | 0.525 | 0.554 |

当前最优结果：

- Valence：RandomForest，Accuracy 57.81%，Confusion Matrix `[[63, 80], [55, 122]]`
- Arousal：RandomForest，Accuracy 60.94%，Confusion Matrix `[[64, 72], [53, 131]]`

### 结果说明

当前结果是传统统计特征 + 传统机器学习模型的 baseline，主要用于证明训练流程、模型接入和系统展示链路完整。准确率仍有提升空间，后续可以通过更细致的频域特征、交叉验证、被试独立划分、特征选择和深度学习模型继续优化。

## 训练命令

快速试跑：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml.train_baseline --target valence --max-subjects 3
```

完整训练：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml.train_baseline --target valence
```

## 输出文件

```text
backend/ml/models/
backend/ml/reports/
backend/ml/feature_tables/
```

## 后续实验扩展

- 对比 SVM、RandomForest、XGBoost、MLP。
- 分别训练 valence 和 arousal 模型。
- 加入交叉验证。
- 加入 SHAP/LIME 可解释性分析。
- 对比不同特征组合的效果。
