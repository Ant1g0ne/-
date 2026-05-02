# DEAP 实验结果摘要

本文件由 `python -m ml.generate_experiment_summary` 自动生成，可作为论文第五章实验结果小节的素材。

## 实验设置

- 数据集：DEAP `data_preprocessed_python`
- 被试数量：32
- 样本数量：1280
- 标签阈值：`score > 5` 记为高情绪分组
- 特征：32 通道统计特征 + 全局频段能量占比，共 165 维
- 划分：75% 训练集，25% 测试集，`random_state=42`

## 模型对比结果

| 目标 | 模型 | Accuracy | Precision(0) | Recall(0) | F1(0) | Precision(1) | Recall(1) | F1(1) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| arousal | random_forest | 60.94% | 0.547 | 0.471 | 0.506 | 0.645 | 0.712 | 0.677 |
| arousal | linear_svm | 60.00% | 0.526 | 0.588 | 0.556 | 0.667 | 0.609 | 0.636 |
| arousal | logistic_regression | 59.69% | 0.522 | 0.610 | 0.563 | 0.671 | 0.587 | 0.626 |
| arousal | extra_trees | 59.06% | 0.523 | 0.426 | 0.470 | 0.627 | 0.712 | 0.667 |
| valence | random_forest | 57.81% | 0.534 | 0.441 | 0.483 | 0.604 | 0.689 | 0.644 |
| valence | extra_trees | 57.50% | 0.527 | 0.476 | 0.500 | 0.607 | 0.655 | 0.630 |
| valence | linear_svm | 53.75% | 0.484 | 0.531 | 0.507 | 0.589 | 0.542 | 0.565 |
| valence | logistic_regression | 53.12% | 0.478 | 0.538 | 0.507 | 0.585 | 0.525 | 0.554 |

## 结果分析

- `arousal` 当前最优模型为 `random_forest`，测试集 Accuracy 为 60.94%。
- `valence` 当前最优模型为 `random_forest`，测试集 Accuracy 为 57.81%。

当前结果说明传统统计特征 + 传统机器学习模型已经可以形成完整 baseline，但准确率仍有提升空间。后续可从更细粒度频域特征、跨被试验证、特征选择和深度学习模型等方向继续优化。
