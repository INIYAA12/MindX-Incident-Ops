"""Supervised Root-Cause Classification using Random Forest.

Responsibility: Member 1 - Machine Learning Engineer
Features:
- Random Forest multi-class classification across 6 incident classes.
- Baseline comparison against Dummy / Majority classifier.
- Probability distribution extraction and confidence estimation.
- Model persistence (saving and loading via joblib).
- Comprehensive evaluation metrics computation.
"""

from typing import Dict, Any, List, Tuple
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

CLASSES = [
    "normal",
    "cpu_overload",
    "memory_pressure",
    "database_bottleneck",
    "network_congestion",
    "application_failure",
]

class RootCauseClassifier:
    def __init__(self, random_state: int = 42):
        self.classes_ = np.array(CLASSES)
        self.model = RandomForestClassifier(
            n_estimators=150,
            max_depth=12,
            min_samples_split=4,
            random_state=random_state,
            class_weight="balanced"
        )
        self.baseline_model = DummyClassifier(strategy="most_frequent")
        self.is_fitted = False
        self.feature_importances_: Dict[str, float] = {}

    def fit(self, X: np.ndarray, y: np.ndarray, feature_names: List[str] | None = None) -> "RootCauseClassifier":
        self.model.fit(X, y)
        self.baseline_model.fit(X, y)
        self.classes_ = self.model.classes_
        self.is_fitted = True

        if feature_names:
            importances = self.model.feature_importances_
            self.feature_importances_ = {
                name: round(float(imp), 4)
                for name, imp in zip(feature_names, importances)
            }
        return self

    def predict_with_confidence(self, X_sample: np.ndarray) -> Dict[str, Any]:
        """Predict root cause, full probability distribution, and confidence."""
        if not self.is_fitted:
            raise RuntimeError("Classifier must be fitted or loaded before prediction.")

        probabilities = self.model.predict_proba(X_sample)[0]
        sorted_indices = np.argsort(probabilities)[::-1]
        
        top_idx = sorted_indices[0]
        top_cause = str(self.classes_[top_idx])
        top_conf = float(probabilities[top_idx])

        # Second highest cause for ambiguity detection
        second_idx = sorted_indices[1]
        second_cause = str(self.classes_[second_idx])
        second_conf = float(probabilities[second_idx])

        # Flag if prediction is uncertain (e.g. margin between top 2 is small or top_conf < 0.45)
        margin = top_conf - second_conf
        is_uncertain = (margin < 0.18) or (top_conf < 0.45)

        prob_dist = {
            str(cls_name): round(float(prob), 4)
            for cls_name, prob in zip(self.classes_, probabilities)
        }

        alternatives = []
        if is_uncertain or second_conf > 0.20:
            alternatives.append({
                "cause": second_cause,
                "confidence": round(second_conf, 3),
                "margin_difference": round(margin, 3)
            })

        return {
            "predicted_root_cause": top_cause,
            "confidence": round(top_conf, 3),
            "is_uncertain": is_uncertain,
            "probability_distribution": prob_dist,
            "alternative_causes": alternatives,
        }

    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, Any]:
        y_pred = self.model.predict(X_test)
        y_base = self.baseline_model.predict(X_test)

        rf_acc = accuracy_score(y_test, y_pred)
        base_acc = accuracy_score(y_test, y_base)

        report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
        c_matrix = confusion_matrix(y_test, y_pred, labels=self.classes_).tolist()

        return {
            "rf_accuracy": round(float(rf_acc), 4),
            "baseline_accuracy": round(float(base_acc), 4),
            "classes": [str(c) for c in self.classes_],
            "confusion_matrix": c_matrix,
            "classification_report": report,
            "feature_importances": self.feature_importances_,
        }

    def save(self, filepath: Path):
        filepath.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({
            "model": self.model,
            "classes": self.classes_,
            "feature_importances": self.feature_importances_,
            "is_fitted": self.is_fitted
        }, filepath)

    @classmethod
    def load(cls, filepath: Path) -> "RootCauseClassifier":
        if not filepath.exists():
            raise FileNotFoundError(f"Model file not found: {filepath}")
        data = joblib.load(filepath)
        classifier = cls()
        classifier.model = data["model"]
        classifier.classes_ = data["classes"]
        classifier.feature_importances_ = data.get("feature_importances", {})
        classifier.is_fitted = data["is_fitted"]
        return classifier
