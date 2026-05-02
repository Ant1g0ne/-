import json
from pathlib import Path


REPORT_DIR = Path("ml/reports")
OUTPUT_PATH = Path("../docs/generated/experiment_summary.md")


def load_real_reports() -> list[dict]:
    reports = []
    for report_path in sorted(REPORT_DIR.glob("deap_*_report.json")):
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        payload["file_name"] = report_path.name
        reports.append(payload)

    return sorted(
        reports,
        key=lambda item: (item.get("target", ""), -(item.get("accuracy") or 0), item.get("model_type", "")),
    )


def build_markdown(reports: list[dict]) -> str:
    lines = [
        "# DEAP 实验结果摘要",
        "",
        "本文件由 `python -m ml.generate_experiment_summary` 自动生成，可作为论文第五章实验结果小节的素材。",
        "",
        "## 实验设置",
        "",
        "- 数据集：DEAP `data_preprocessed_python`",
        "- 被试数量：32",
        "- 样本数量：1280",
        "- 标签阈值：`score > 5` 记为高情绪分组",
        "- 特征：32 通道统计特征 + 全局频段能量占比，共 165 维",
        "- 划分：75% 训练集，25% 测试集，`random_state=42`",
        "",
        "## 模型对比结果",
        "",
        "| 目标 | 模型 | Accuracy | Precision(0) | Recall(0) | F1(0) | Precision(1) | Recall(1) | F1(1) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for report in reports:
        class_zero = report.get("classification_report", {}).get("0", {})
        class_one = report.get("classification_report", {}).get("1", {})
        lines.append(
            "| {target} | {model} | {acc:.2%} | {p0:.3f} | {r0:.3f} | {f0:.3f} | {p1:.3f} | {r1:.3f} | {f1:.3f} |".format(
                target=report.get("target", "-"),
                model=report.get("model_type", "random_forest"),
                acc=report.get("accuracy", 0),
                p0=class_zero.get("precision", 0),
                r0=class_zero.get("recall", 0),
                f0=class_zero.get("f1-score", 0),
                p1=class_one.get("precision", 0),
                r1=class_one.get("recall", 0),
                f1=class_one.get("f1-score", 0),
            )
        )

    best_by_target = {}
    for report in reports:
        target = report.get("target")
        if target not in best_by_target or report.get("accuracy", 0) > best_by_target[target].get("accuracy", 0):
            best_by_target[target] = report

    lines.extend(["", "## 结果分析", ""])
    for target, report in best_by_target.items():
        lines.append(
            f"- `{target}` 当前最优模型为 `{report.get('model_type', 'random_forest')}`，"
            f"测试集 Accuracy 为 {report.get('accuracy', 0):.2%}。"
        )

    lines.extend([
        "",
        "当前结果说明传统统计特征 + 传统机器学习模型已经可以形成完整 baseline，但准确率仍有提升空间。后续可从更细粒度频域特征、跨被试验证、特征选择和深度学习模型等方向继续优化。",
        "",
    ])

    return "\n".join(lines)


def main() -> None:
    reports = load_real_reports()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(build_markdown(reports), encoding="utf-8")
    print(OUTPUT_PATH)


if __name__ == "__main__":
    main()
