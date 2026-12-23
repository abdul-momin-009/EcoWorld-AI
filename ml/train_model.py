
"""Train and evaluate the EcoWorld next-month condition classifier."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT = Path(__file__).resolve().parents[1]

DEFAULT_DATASET = ROOT / "data" / "environmental_risk_dataset.csv"
MODEL_DIR = ROOT / "data" / "models"
REPORT_DIR = ROOT / "reports"

CATEGORICAL_FEATURES = ["biome", "season"]

NUMERIC_FEATURES = [
    "month",
    "temperature",
    "water_availability",
    "vegetation_health",
    "wildlife_health",
    "pollution",
    "soil_moisture",
    "water_quality",
    "coral_health",
    "grass_coverage",
    "snowpack",
    "snowfall",
    "water_level",
    "river_water",
]

FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES
TARGET = "next_month_condition"

RANDOM_STATE = 42
TEST_SIZE = 0.20


def class_distribution(
    series: pd.Series,
    labels: list[str]
) -> dict:
    counts = series.value_counts().reindex(labels, fill_value=0)
    total = int(counts.sum())

    return {
        "counts": {
            str(label): int(count)
            for label, count in counts.items()
        },
        "percentages": {
            str(label): round(float(count / total * 100), 2)
            if total else 0
            for label, count in counts.items()
        },
    }


def train_and_evaluate(
    dataset_path: Path = DEFAULT_DATASET,
    model_path: Path | None = None,
    metrics_path: Path | None = None,
    importance_path: Path | None = None,
) -> dict:

    dataset_path = Path(dataset_path)

    if model_path is None:
        model_path = MODEL_DIR / "condition_forecaster.joblib"

    if metrics_path is None:
        metrics_path = REPORT_DIR / "model_metrics.json"

    if importance_path is None:
        importance_path = REPORT_DIR / "feature_importance.csv"

    model_path = Path(model_path)
    metrics_path = Path(metrics_path)
    importance_path = Path(importance_path)

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}"
        )

    print("\nLoading dataset...")
    frame = pd.read_csv(dataset_path)

    required = FEATURES + [TARGET, "scenario_id"]

    missing = [
        column for column in required
        if column not in frame.columns
    ]

    if missing:
        raise ValueError(
            f"Dataset is missing required columns: {missing}"
        )

    original_rows = len(frame)

    frame = frame.dropna(
        subset=[TARGET, "scenario_id"]
    ).reset_index(drop=True)

    if frame.empty:
        raise ValueError("The dataset contains no usable records.")

    if frame["scenario_id"].nunique() < 2:
        raise ValueError(
            "At least two independent scenarios are required."
        )

    if frame[TARGET].nunique() < 2:
        raise ValueError(
            "The dataset needs at least two target classes."
        )

    X = frame[FEATURES]
    y = frame[TARGET]
    groups = frame["scenario_id"]

    labels = [
        label
        for label in ["Normal", "Warning", "Critical"]
        if label in set(y)
    ]

    # Keep entire simulation scenarios separate between training and testing.
    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
    )

    train_indices, test_indices = next(
        splitter.split(X, y, groups)
    )

    X_train = X.iloc[train_indices]
    X_test = X.iloc[test_indices]

    y_train = y.iloc[train_indices]
    y_test = y.iloc[test_indices]

    training_scenarios = (
        frame.iloc[train_indices]["scenario_id"]
        .astype(str)
        .unique()
        .tolist()
    )

    testing_scenarios = (
        frame.iloc[test_indices]["scenario_id"]
        .astype(str)
        .unique()
        .tolist()
    )

    if set(training_scenarios) & set(testing_scenarios):
        raise ValueError(
            "Scenario leakage detected between training and testing."
        )

    if y_train.nunique() < 2:
        raise ValueError(
            "Training split contains fewer than two classes."
        )

    print("Preparing preprocessing pipeline...")

    preprocessing = ColumnTransformer(
        transformers=[
            (
                "categories",
                Pipeline([
                    (
                        "imputer",
                        SimpleImputer(strategy="most_frequent")
                    ),
                    (
                        "encoder",
                        OneHotEncoder(handle_unknown="ignore")
                    ),
                ]),
                CATEGORICAL_FEATURES,
            ),
            (
                "numbers",
                SimpleImputer(strategy="median"),
                NUMERIC_FEATURES,
            ),
        ],
        remainder="drop",
    )

    model = Pipeline([
        ("preprocessing", preprocessing),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=350,
                max_depth=14,
                min_samples_leaf=2,
                class_weight="balanced_subsample",
                random_state=RANDOM_STATE,
                n_jobs=-1,
            )
        ),
    ])

    print("Training Random Forest classifier...")
    model.fit(X_train, y_train)

    print("Evaluating model...")
    predictions = model.predict(X_test)

    report = classification_report(
        y_test,
        predictions,
        labels=labels,
        output_dict=True,
        zero_division=0,
    )

    majority_class = str(y_train.value_counts().idxmax())

    baseline_accuracy = float(
        (y_test == majority_class).mean()
    )

    accuracy = float(
        accuracy_score(y_test, predictions)
    )

    macro_precision = float(
        precision_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0,
        )
    )

    macro_recall = float(
        recall_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0,
        )
    )

    macro_f1 = float(
        f1_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0,
        )
    )

    metrics = {
        "model_name": "Random Forest Classifier",
        "prediction_target": "Next-month simulated biome condition",
        "dataset_path": str(dataset_path),
        "dataset_rows": int(len(frame)),
        "rows_removed": int(original_rows - len(frame)),
        "scenario_count": int(groups.nunique()),
        "training_rows": int(len(train_indices)),
        "testing_rows": int(len(test_indices)),
        "training_scenarios": len(training_scenarios),
        "testing_scenarios": len(testing_scenarios),
        "split_random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "training_scenario_ids": training_scenarios,
        "testing_scenario_ids": testing_scenarios,
        "accuracy": round(accuracy, 4),
        "majority_class_baseline_label": majority_class,
        "majority_class_baseline_accuracy": round(
            baseline_accuracy, 4
        ),
        "macro_precision": round(macro_precision, 4),
        "macro_recall": round(macro_recall, 4),
        "macro_f1": round(macro_f1, 4),
        "labels": labels,
        "classification_report": report,
        "confusion_matrix": confusion_matrix(
            y_test,
            predictions,
            labels=labels,
        ).tolist(),
        "target_distribution": {
            str(k): int(v)
            for k, v in y.value_counts().items()
        },
        "training_class_distribution": class_distribution(
            y_train, labels
        ),
        "testing_class_distribution": class_distribution(
            y_test, labels
        ),
        "limitations": [
            "Training records are synthetic and generated by the EcoWorld simulator.",
            "The model predicts simulator-defined condition labels, not real-world ecological outcomes.",
            "Test scenarios are held out by scenario ID to reduce leakage between related months.",
            "Performance may differ when applied to real environmental data.",
            "Synthetic event frequencies are simulation assumptions, not real-world probabilities.",
        ],
    }

    # Create output directories.
    model_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    importance_path.parent.mkdir(parents=True, exist_ok=True)

    # Save model using the existing bundle format for compatibility.
    joblib.dump(
        {
            "model": model,
            "features": FEATURES,
            "trained_at": pd.Timestamp.utcnow().isoformat(),
        },
        model_path,
    )

    # Save evaluation report.
    metrics_path.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )

    # Extract and save feature importance.
    try:
        transformed_names = (
            model.named_steps[
                "preprocessing"
            ].get_feature_names_out()
        )

        importances = (
            model.named_steps[
                "classifier"
            ].feature_importances_
        )

        importance_frame = pd.DataFrame({
            "feature": transformed_names,
            "importance": importances,
        })

        importance_frame = importance_frame.sort_values(
            "importance",
            ascending=False,
        )

        importance_frame.to_csv(
            importance_path,
            index=False,
        )

    except Exception as error:
        print(
            f"WARNING: Could not save feature importance: {error}"
        )

    # Display training results.
    print("\nEcoWorld AI model training complete")
    print("---------------------------------------")
    print(f"Dataset: {dataset_path}")
    print(f"Dataset rows: {len(frame):,}")
    print(f"Independent scenarios: {groups.nunique():,}")
    print(f"Training scenarios: {len(training_scenarios):,}")
    print(f"Testing scenarios: {len(testing_scenarios):,}")

    print(f"\nAccuracy: {accuracy:.3f}")
    print(
        f"Majority-class baseline: "
        f"{baseline_accuracy:.3f} ({majority_class})"
    )
    print(f"Macro precision: {macro_precision:.3f}")
    print(f"Macro recall: {macro_recall:.3f}")
    print(f"Macro F1: {macro_f1:.3f}")

    print("\nClass metrics:")

    for label in labels:
        values = report.get(label, {})

        print(
            f"  {label}: "
            f"precision={values.get('precision', 0):.3f}, "
            f"recall={values.get('recall', 0):.3f}, "
            f"f1={values.get('f1-score', 0):.3f}"
        )

    print("\nSaved outputs:")
    print(f"Model: {model_path}")
    print(f"Evaluation: {metrics_path}")
    print(f"Feature importance: {importance_path}")

    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Train and evaluate the EcoWorld AI model."
    )

    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET,
        help="CSV dataset used for training.",
    )

    parser.add_argument(
        "--model-output",
        type=Path,
        default=MODEL_DIR / "condition_forecaster.joblib",
    )

    parser.add_argument(
        "--metrics-output",
        type=Path,
        default=REPORT_DIR / "model_metrics.json",
    )

    parser.add_argument(
        "--importance-output",
        type=Path,
        default=REPORT_DIR / "feature_importance.csv",
    )

    args = parser.parse_args()

    train_and_evaluate(
        dataset_path=args.dataset,
        model_path=args.model_output,
        metrics_path=args.metrics_output,
        importance_path=args.importance_output,
    )


if __name__ == "__main__":
    main()
