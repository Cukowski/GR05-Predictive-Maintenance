"""Verified flight inputs and training-only pipelines for Tasks 8 and 9."""

import json

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline

from src.preprocessing import META, NUMERIC_BASE, make_preprocessor, sha256

KEYS = ["dataset", "unit", "cycle"]


def verified_artifact(prepared, manifest, filename):
    expected = next(item["sha256"] for item in manifest["artifacts"] if item["file"] == filename)
    path = prepared / filename
    if not path.is_file() or sha256(path) != expected:
        raise ValueError(f"Missing or changed Task 4 export: {path}")
    return path


def load_split(prepared, split, manifest):
    """Read the checksummed row identities and targets of one requested split."""
    rows = pd.read_csv(verified_artifact(prepared, manifest, f"rows_{split}.csv"))
    y = pd.read_csv(verified_artifact(prepared, manifest, f"y_{split}.csv")).RUL
    if len(rows) != len(y) or len(rows) != manifest["matrix_shapes"][split][0]:
        raise ValueError(f"Misaligned {split} exports")
    if not rows.split.eq(split).all() or rows.duplicated(KEYS).any():
        raise ValueError(f"Invalid row keys or split designation in {split}")
    if not np.isfinite(y).all() or (y < 0).any():
        raise ValueError(f"Invalid RUL labels in {split}")
    return rows, y


class FlightData:
    """Load predictors from before Task 4's transform, and labels on demand."""

    def __init__(self, root):
        manifest_path = root / "reports/results/task4/manifest.json"
        self.manifest = json.loads(manifest_path.read_text())
        self.directory = root / "data/processed" / self.manifest["version_id"]
        if not self.directory.is_dir():
            raise FileNotFoundError(f"Missing {self.directory}. Run scripts/prepare_data.py first.")

        catalog = pd.read_csv(verified_artifact(self.directory, self.manifest, "feature_catalog.csv"))
        self.feature_sets = {"starting": list(NUMERIC_BASE), "expanded": catalog.feature.tolist()}
        if len(set(self.feature_sets["expanded"])) != len(catalog):
            raise ValueError("Duplicate features in the Task 4 catalog")
        if set(self.feature_sets["expanded"]) & (set(META) | {"RUL"}):
            raise ValueError("Task 4 catalog contains an identifier, split, or label")
        # Exclude RUL here. Train, validation, and test labels are separate files.
        self.features = pd.read_csv(
            verified_artifact(self.directory, self.manifest, "flights_features.csv"),
            usecols=[*META, *self.feature_sets["expanded"]],
        )

    def split(self, name):
        rows, y = load_split(self.directory, name, self.manifest)
        features = self.features.loc[self.features.split.eq(name)].reset_index(drop=True)
        if not features[META].equals(rows[META]):
            raise ValueError(f"Pre-transform feature rows do not match {name} row identities")
        if name != "test" and rows.source_partition.eq("test").any():
            raise ValueError(f"A supplied test history occurs in {name}")
        return features, y


def assert_disjoint_groups(*splits):
    seen = set()
    for rows in splits:
        groups = set(rows.conservative_group)
        if seen & groups:
            raise ValueError("A conservative engine group crosses splits")
        seen.update(groups)


class LifetimeRidge(RegressorMixin, BaseEstimator):
    """Estimate lifetime from training labels, then subtract known cycle age."""

    def __init__(self, numeric_features, alpha):
        self.numeric_features = numeric_features
        self.alpha = alpha

    def fit(self, X, y):
        lifetime = X.cycle.to_numpy() + np.asarray(y)
        self.pipeline_ = make_pipeline(make_preprocessor(self.numeric_features), Ridge(alpha=self.alpha))
        self.pipeline_.fit(X, lifetime)
        return self

    def predict(self, X):
        return self.pipeline_.predict(X) - X.cycle.to_numpy()


def build_regressor(spec, feature_sets, seed):
    numeric = feature_sets[spec["features"]]
    params = spec["parameters"]
    match spec["method"]:
        case "linear":
            estimator = LinearRegression(**params)
        case "forest":
            estimator = RandomForestRegressor(random_state=seed, n_jobs=1, **params)
        case "ridge":
            estimator = Ridge(**params)
        case "boost":
            # Use only the explicit engine-group splits for assessment.
            estimator = HistGradientBoostingRegressor(
                early_stopping=False, random_state=seed, **params
            )
        case "lifetime_ridge":
            return LifetimeRidge(numeric, **params)
        case method:
            raise ValueError(f"Unknown regression method: {method}")
    return make_pipeline(make_preprocessor(numeric), estimator)


def predict_rul(model, X):
    predictions = model.predict(X)
    if not np.isfinite(predictions).all():
        raise ValueError("Non-finite RUL prediction")
    # Apply the same non-negative output rule throughout development and test.
    return np.maximum(predictions, 0)
