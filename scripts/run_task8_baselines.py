"""Score the two shared baselines on the fixed Task 4 validation split."""

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "denzel-task7/06_code"))
from baselines import AgeBaseline, MeanBaseline
from rul_metrics import late_rate, mae, nasa_score, rmse
from src.rul_modeling import assert_disjoint_groups, load_split


def run_baselines():
    manifest = json.loads((ROOT / "reports/results/task4/manifest.json").read_text())
    version = manifest["version_id"]
    prepared = ROOT / "data/processed" / version
    if not prepared.is_dir():
        raise FileNotFoundError(f"Missing {prepared}. Run scripts/prepare_data.py first.")
    train, y_train = load_split(prepared, "train", manifest)
    validation, y_validation = load_split(prepared, "validation", manifest)
    train_groups = set(train.conservative_group)
    validation_groups = set(validation.conservative_group)
    assert_disjoint_groups(train, validation)

    results = []
    for model, name, reference in [
        (MeanBaseline(), "mean_rul", "mean_"),
        (AgeBaseline(), "age_based", "mean_life_"),
    ]:
        model.fit(train, y_train)
        prediction = model.predict(validation)
        results.append({
            "model": name,
            "prepared_version": version,
            "reference_cycles": getattr(model, reference),
            "train_flights": len(train),
            "train_groups": len(train_groups),
            "validation_flights": len(validation),
            "validation_groups": len(validation_groups),
            "mae_cycles": mae(y_validation, prediction),
            "rmse_cycles": rmse(y_validation, prediction),
            "nasa_score_mean": nasa_score(y_validation, prediction),
            "late_rate": late_rate(y_validation, prediction),
        })
    return pd.DataFrame(results)


if __name__ == "__main__":
    run_baselines().to_csv(sys.stdout, index=False, float_format="%.8f")
