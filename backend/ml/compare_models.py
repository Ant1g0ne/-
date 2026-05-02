import argparse
import json
from pathlib import Path

import pandas as pd

from ml.deap_loader import build_feature_table, save_feature_table
from ml.train_baseline import DEFAULT_DATA_DIR, DEFAULT_FEATURE_TABLE_DIR, DEFAULT_MODEL_DIR, DEFAULT_REPORT_DIR


MODEL_FACTORIES = {
    "random_forest": "RandomForestClassifier",
    "extra_trees": "ExtraTreesClassifier",
    "logistic_regression": "StandardScaler + LogisticRegression",
    "linear_svm": "StandardScaler + LinearSVC",
}


def compare_models(
    target: str,
    data_dir: Path = DEFAULT_DATA_DIR,
    threshold: float = 5.0,
    sample_rate: int = 128,
    max_subjects: int | None = None,
    feature_table_path: Path | None = None,
) -> list[dict]:
    try:
        import joblib
        from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
        from sklearn.model_selection import train_test_split
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.svm import LinearSVC
    except ImportError as exc:
        raise RuntimeError("缺少训练依赖，请先安装 requirements.txt") from exc

    if feature_table_path is None:
        feature_table_path = DEFAULT_FEATURE_TABLE_DIR / f"deap_{target}_features.csv"

    if feature_table_path.exists() and max_subjects is None:
        feature_table = pd.read_csv(feature_table_path)
    else:
        feature_table = build_feature_table(
            data_dir=data_dir,
            target=target,
            threshold=threshold,
            sample_rate=sample_rate,
            max_subjects=max_subjects,
        )
        save_feature_table(feature_table, feature_table_path)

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

    models = {
        "random_forest": RandomForestClassifier(n_estimators=200, random_state=42, class_weight="balanced"),
        "extra_trees": ExtraTreesClassifier(n_estimators=300, random_state=42, class_weight="balanced"),
        "logistic_regression": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=2000, random_state=42, class_weight="balanced"),
        ),
        "linear_svm": make_pipeline(
            StandardScaler(),
            LinearSVC(max_iter=5000, random_state=42, class_weight="balanced"),
        ),
    }

    reports = []
    for model_key, model in models.items():
        model.fit(x_train, y_train)
        y_pred = model.predict(x_test)

        report = {
            "target": target,
            "model_type": model_key,
            "model_label": MODEL_FACTORIES[model_key],
            "threshold": threshold,
            "sample_rate": sample_rate,
            "subjects_used": int(feature_table["subject"].nunique()),
            "rows": int(len(feature_table)),
            "feature_count": int(len(feature_columns)),
            "accuracy": round(float(accuracy_score(y_test, y_pred)), 6),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "classification_report": classification_report(y_test, y_pred, output_dict=True, zero_division=0),
        }

        model_path = DEFAULT_MODEL_DIR / f"deap_{target}_{model_key}.joblib"
        model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {
                "model": model,
                "feature_columns": feature_columns,
                "target": target,
                "model_type": model_key,
                "threshold": threshold,
                "sample_rate": sample_rate,
            },
            model_path,
        )

        report_path = DEFAULT_REPORT_DIR / f"deap_{target}_{model_key}_report.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report["model_path"] = str(model_path)
        report["feature_table_path"] = str(feature_table_path)
        report["report_path"] = str(report_path)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        reports.append(report)

    summary_path = DEFAULT_REPORT_DIR / f"deap_{target}_model_comparison.json"
    summary_path.write_text(json.dumps({"target": target, "reports": reports}, ensure_ascii=False, indent=2), encoding="utf-8")
    return reports


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare baseline models on DEAP features.")
    parser.add_argument("--target", choices=["valence", "arousal", "dominance", "liking"], required=True)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--threshold", type=float, default=5.0)
    parser.add_argument("--sample-rate", type=int, default=128)
    parser.add_argument("--max-subjects", type=int, default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    reports = compare_models(
        target=args.target,
        data_dir=args.data_dir,
        threshold=args.threshold,
        sample_rate=args.sample_rate,
        max_subjects=args.max_subjects,
    )
    print(json.dumps({"target": args.target, "reports": reports}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
