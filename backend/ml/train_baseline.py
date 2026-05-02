import argparse
import json
from pathlib import Path

import pandas as pd

from ml.deap_loader import build_feature_table, save_feature_table


DEFAULT_DATA_DIR = Path("../data/data_preprocessed_python")
DEFAULT_MODEL_DIR = Path("ml/models")
DEFAULT_REPORT_DIR = Path("ml/reports")
DEFAULT_FEATURE_TABLE_DIR = Path("ml/feature_tables")


def train_random_forest_baseline(
    data_dir: Path = DEFAULT_DATA_DIR,
    target: str = "valence",
    threshold: float = 5.0,
    sample_rate: int = 128,
    max_subjects: int | None = None,
    output_model: Path | None = None,
    output_report: Path | None = None,
    output_features: Path | None = None,
) -> dict:
    """Train a RandomForest baseline on DEAP feature rows."""
    try:
        import joblib
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
        from sklearn.model_selection import train_test_split
    except ImportError as exc:
        raise RuntimeError(
            "缺少训练依赖，请先在 backend 目录运行："
            ".\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt"
        ) from exc

    feature_table = build_feature_table(
        data_dir=data_dir,
        target=target,
        threshold=threshold,
        sample_rate=sample_rate,
        max_subjects=max_subjects,
    )

    if output_features is None:
        output_features = DEFAULT_FEATURE_TABLE_DIR / f"deap_{target}_features.csv"
    save_feature_table(feature_table, output_features)

    feature_columns = [
        column for column in feature_table.columns
        if column not in {"subject", "trial", "target", "label_score", "label"}
    ]
    x = feature_table[feature_columns]
    y = feature_table["label"]

    stratify = y if y.nunique() > 1 and y.value_counts().min() >= 2 else None
    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.25,
        random_state=42,
        stratify=stratify,
    )

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(x_train, y_train)
    y_pred = model.predict(x_test)

    report = {
        "target": target,
        "threshold": threshold,
        "sample_rate": sample_rate,
        "subjects_used": int(feature_table["subject"].nunique()),
        "rows": int(len(feature_table)),
        "feature_count": int(len(feature_columns)),
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 6),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(y_test, y_pred, output_dict=True, zero_division=0),
    }

    if output_model is None:
        output_model = DEFAULT_MODEL_DIR / f"deap_{target}_random_forest.joblib"
    output_model.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "feature_columns": feature_columns,
            "target": target,
            "threshold": threshold,
            "sample_rate": sample_rate,
        },
        output_model,
    )
    report["model_path"] = str(output_model)
    report["feature_table_path"] = str(output_features)

    if output_report is None:
        output_report = DEFAULT_REPORT_DIR / f"deap_{target}_random_forest_report.json"
    output_report.parent.mkdir(parents=True, exist_ok=True)
    output_report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    report["report_path"] = str(output_report)

    return report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a DEAP RandomForest baseline.")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--target", choices=["valence", "arousal", "dominance", "liking"], default="valence")
    parser.add_argument("--threshold", type=float, default=5.0)
    parser.add_argument("--sample-rate", type=int, default=128)
    parser.add_argument("--max-subjects", type=int, default=None)
    parser.add_argument("--output-model", type=Path, default=None)
    parser.add_argument("--output-report", type=Path, default=None)
    parser.add_argument("--output-features", type=Path, default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = train_random_forest_baseline(
        data_dir=args.data_dir,
        target=args.target,
        threshold=args.threshold,
        sample_rate=args.sample_rate,
        max_subjects=args.max_subjects,
        output_model=args.output_model,
        output_report=args.output_report,
        output_features=args.output_features,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
