# DEAP ML Baseline

这个目录用于承接本科毕设中的模型训练部分。当前目标不是一步到位做复杂深度学习，而是先建立一个可复现、可评估、可写进论文的传统机器学习 baseline。

## 数据准备

将 DEAP 的 `data_preprocessed_python` 放到：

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

## 特征设计

`deap_loader.py` 会从每个 trial 的前 32 个 EEG 通道提取：

- 每通道均值、标准差、RMS、能量、峰峰值
- 全局 Delta、Theta、Alpha、Beta、Gamma 频段能量占比

标签默认使用 DEAP 的 `valence`，并按 `> 5` 转为二分类。也可以切换为 `arousal`、`dominance` 或 `liking`。

## 训练命令

先安装依赖：

```powershell
cd backend
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

训练 valence baseline：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml.train_baseline --target valence
```

训练 arousal baseline：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml.train_baseline --target arousal
```

快速试跑前 3 个被试：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml.train_baseline --target valence --max-subjects 3
```

## 输出文件

训练脚本会生成：

```text
backend/ml/models/
backend/ml/reports/
backend/ml/feature_tables/
```

这些文件属于实验产物，默认不会提交到仓库。
