"""Model Training and Artifact Serialization Pipeline.

Responsibility: Member 1 - Machine Learning Engineer
Features:
- Loads the realistic incident dataset.
- Performs leak-free train/test separation (80/20 stratified split).
- Trains Preprocessor, Isolation Forest anomaly detector, and Random Forest classifier.
- Compares performance against simple Dummy / Baseline classifier.
- Saves models and comprehensive metadata to models/ directory.
"""

import sys
import json
from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split

# Add project root to sys.path so backend modules can be imported
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.ml.preprocessor import MLDataPreprocessor, TARGET_COLUMN
from backend.app.ml.anomaly import IsolationForestAnomalyDetector
from backend.app.ml.classifier import RootCauseClassifier

DATA_PATH = PROJECT_ROOT / "data" / "synthetic" / "realistic_exam_incidents.csv"
MODELS_DIR = PROJECT_ROOT / "models"

def run_training_pipeline():
    print("=" * 60)
    print("Starting Machine Learning Training Pipeline for Exam Root-Cause Analysis")
    print("=" * 60)

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at {DATA_PATH}. Run scripts/generate_synthetic_data.py first.")

    df = pd.read_csv(DATA_PATH)
    print(f"Loaded dataset: {len(df)} records.")
    print(f"Target distribution:\n{df[TARGET_COLUMN].value_counts()}")

    # Stratified Train/Test Split (ensuring target label is never leaked into input)
    train_df, test_df = train_test_split(
        df,
        test_size=0.20,
        random_state=42,
        stratify=df[TARGET_COLUMN]
    )
    print(f"\nTrain size: {len(train_df)}, Test size: {len(test_df)}")

    # 1. Fit Preprocessor ONLY on training data
    preprocessor = MLDataPreprocessor()
    X_train_scaled = preprocessor.fit_transform(train_df)
    X_test_scaled = preprocessor.transform(test_df)
    y_train = train_df[TARGET_COLUMN].values
    y_test = test_df[TARGET_COLUMN].values

    # 2. Train Isolation Forest Anomaly Detector on Normal subset of train data
    normal_mask = y_train == "normal"
    X_train_normal = X_train_scaled[normal_mask]
    print(f"\nTraining Isolation Forest on {len(X_train_normal)} normal operational records...")
    iforest = IsolationForestAnomalyDetector(contamination=0.10, random_state=42)
    iforest.fit(X_train_normal)

    # 3. Train Random Forest Root Cause Classifier
    print("\nTraining Random Forest Root-Cause Classifier...")
    classifier = RootCauseClassifier(random_state=42)
    classifier.fit(X_train_scaled, y_train, feature_names=preprocessor.feature_names)

    # 4. Evaluate Models on Held-Out Test Set
    print("\nEvaluating Models on Unseen Test Split...")
    eval_results = classifier.evaluate(X_test_scaled, y_test)
    
    print(f"Random Forest Accuracy: {eval_results['rf_accuracy'] * 100:.2f}%")
    print(f"Baseline (Majority) Accuracy: {eval_results['baseline_accuracy'] * 100:.2f}%")
    print("\nTop Feature Importances:")
    for feat, imp in sorted(eval_results["feature_importances"].items(), key=lambda x: x[1], reverse=True)[:6]:
        print(f"  {feat}: {imp:.4f}")

    print("\nClassification Report (Test Split):")
    for cls_name in classifier.classes_:
        cls_metrics = eval_results["classification_report"].get(cls_name, {})
        p = cls_metrics.get("precision", 0.0)
        r = cls_metrics.get("recall", 0.0)
        f1 = cls_metrics.get("f1-score", 0.0)
        support = cls_metrics.get("support", 0)
        print(f"  {cls_name:<22} Precision: {p:.2f} | Recall: {r:.2f} | F1: {f1:.2f} | Support: {support}")

    # 5. Save Artifacts
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    preprocessor_path = MODELS_DIR / "preprocessor.joblib"
    iforest_path = MODELS_DIR / "isolation_forest.joblib"
    classifier_path = MODELS_DIR / "root_cause_classifier.joblib"
    metadata_path = MODELS_DIR / "model_metadata.json"

    joblib.dump(preprocessor, preprocessor_path)
    joblib.dump(iforest, iforest_path)
    classifier.save(classifier_path)

    metadata = {
        "training_timestamp": datetime.utcnow().isoformat() + "Z",
        "dataset_source": str(DATA_PATH.relative_to(PROJECT_ROOT)),
        "dataset_rows": len(df),
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "classes": [str(c) for c in classifier.classes_],
        "feature_names": preprocessor.feature_names,
        "rf_accuracy": eval_results["rf_accuracy"],
        "baseline_accuracy": eval_results["baseline_accuracy"],
        "feature_importances": eval_results["feature_importances"],
        "classification_report": eval_results["classification_report"],
        "confusion_matrix": eval_results["confusion_matrix"],
        "data_provenance_note": "Evaluated on synthetic dataset with 33% realistic noise and ambiguous overlapping records."
    }

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"\nAll models and metadata successfully serialized to: {MODELS_DIR}")
    return metadata

if __name__ == "__main__":
    run_training_pipeline()
