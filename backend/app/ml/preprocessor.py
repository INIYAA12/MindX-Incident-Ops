"""Feature Engineering, Scaling, and Preprocessing.

Responsibility: Member 1 - Machine Learning Engineer
Features:
- Encapsulates clean extraction of numerical features.
- Separates target labels (root_cause) to strictly prevent data leakage.
- Engineers domain-specific ratios:
    * db_ratio: db_query_time_ms / max(1.0, response_time_ms)
    * load_factor: (cpu_usage_pct * memory_usage_pct) / 100.0
    * error_ratio: error_count / max(1.0, active_users)
    * latency_ratio: network_latency_ms / max(1.0, response_time_ms)
- Provides standard scaling fitted ONLY on training split.
"""

from typing import Tuple, List, Dict, Any
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

RAW_NUMERIC_FEATURES = [
    "active_users",
    "response_time_ms",
    "cpu_usage_pct",
    "memory_usage_pct",
    "db_query_time_ms",
    "network_latency_ms",
    "bandwidth_usage_pct",
    "error_count",
]

ENGINEERED_FEATURES = [
    "db_ratio",
    "load_factor",
    "error_ratio",
    "latency_ratio",
]

ALL_FEATURE_NAMES = RAW_NUMERIC_FEATURES + ENGINEERED_FEATURES

TARGET_COLUMN = "root_cause"

class MLDataPreprocessor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.feature_names = ALL_FEATURE_NAMES

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Derive meaningful domain features from raw metrics."""
        data = df.copy()
        for col in RAW_NUMERIC_FEATURES:
            if col not in data.columns:
                data[col] = 0.0
            data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0.0)

        # Domain engineered signals
        data["db_ratio"] = data["db_query_time_ms"] / np.maximum(1.0, data["response_time_ms"])
        data["load_factor"] = (data["cpu_usage_pct"] * data["memory_usage_pct"]) / 100.0
        data["error_ratio"] = data["error_count"] / np.maximum(1.0, data["active_users"])
        data["latency_ratio"] = data["network_latency_ms"] / np.maximum(1.0, data["response_time_ms"])

        return data[ALL_FEATURE_NAMES]

    def fit_transform(self, df: pd.DataFrame) -> np.ndarray:
        features_df = self.engineer_features(df)
        scaled = self.scaler.fit_transform(features_df)
        self.is_fitted = True
        return scaled

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Preprocessor must be fitted on training data before transform.")
        features_df = self.engineer_features(df)
        return self.scaler.transform(features_df)

    def transform_single(self, record: Dict[str, Any]) -> np.ndarray:
        df = pd.DataFrame([record])
        return self.transform(df)
