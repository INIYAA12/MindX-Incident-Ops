"""Comprehensive ML Model Evaluation Report.

Responsibility: Member 1 - Machine Learning Engineer
Outputs:
- Accuracy, Precision, Recall, F1-score per class
- Confusion matrix breakdown
- Baseline comparison (Random Forest vs Majority class baseline)
- Feature importances
"""

import sys
import json
from pathlib import Path
import pandas as pd
import numpy as np
import joblib

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

MODELS_DIR = PROJECT_ROOT / "models"
METADATA_PATH = MODELS_DIR / "model_metadata.json"

def display_evaluation_report():
    if not METADATA_PATH.exists():
        print("Metadata not found. Please run scripts/train_models.py first.")
        return

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)

    print("=" * 70)
    print("      EXAM PORTAL ROOT-CAUSE ANALYSIS - ML EVALUATION REPORT      ")
    print("=" * 70)
    print(f"Training Timestamp:     {meta.get('training_timestamp')}")
    print(f"Total Records:          {meta.get('dataset_rows')} (Train: {meta.get('train_rows')}, Test: {meta.get('test_rows')})")
    print(f"Model Architecture:     Random Forest Classifier (150 trees, max_depth=12)")
    print(f"Baseline Comparison:    Dummy Most-Frequent Baseline")
    print("-" * 70)
    print(f"Random Forest Accuracy: {meta.get('rf_accuracy', 0) * 100:.2f}%")
    print(f"Baseline Accuracy:      {meta.get('baseline_accuracy', 0) * 100:.2f}%")
    print(f"Improvement Over Base:  +{(meta.get('rf_accuracy', 0) - meta.get('baseline_accuracy', 0)) * 100:.2f}%")
    print("-" * 70)
    print("PER-CLASS CLASSIFICATION METRICS (Unseen Test Set):")
    print(f"{'Incident Class':<24} {'Precision':<12} {'Recall':<12} {'F1-Score':<12} {'Support':<8}")
    print("-" * 70)
    
    report = meta.get("classification_report", {})
    for cls_name in meta.get("classes", []):
        m = report.get(cls_name, {})
        print(f"{cls_name:<24} {m.get('precision', 0):<12.3f} {m.get('recall', 0):<12.3f} {m.get('f1-score', 0):<12.3f} {m.get('support', 0):<8}")
    
    macro = report.get("macro avg", {})
    print("-" * 70)
    print(f"{'Macro Average':<24} {macro.get('precision', 0):<12.3f} {macro.get('recall', 0):<12.3f} {macro.get('f1-score', 0):<12.3f} {macro.get('support', 0):<8}")

    print("\nCONFUSION MATRIX (Rows: Actual, Columns: Predicted):")
    classes = meta.get("classes", [])
    header = "Actual \\ Pred".ljust(22) + "".join([f"{c[:6]:>8}" for c in classes])
    print(header)
    cm = meta.get("confusion_matrix", [])
    for idx, row in enumerate(cm):
        row_str = f"{classes[idx]:<22}" + "".join([f"{val:>8}" for val in row])
        print(row_str)

    print("\nTOP FEATURE IMPORTANCES:")
    for feat, val in sorted(meta.get("feature_importances", {}).items(), key=lambda x: x[1], reverse=True)[:6]:
        bar = "#" * int(val * 100)
        print(f"  {feat:<22} {val:.4f}  {bar}")

    print("-" * 70)
    print("DATA PROVENANCE & LIMITATIONS NOTE:")
    print("  " + meta.get("data_provenance_note", "N/A"))
    print("=" * 70)

if __name__ == "__main__":
    display_evaluation_report()
