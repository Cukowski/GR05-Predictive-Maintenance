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
from src.preprocessing import sha256


def load_split(prepared, split, manifest):
    """Use the verified row and label exports without loading test labels."""
    hashes = {item["file"]: item["sha256"] for item in manifest["artifacts"]}
    paths = [prepared / f"{kind}_{split}.csv" for kind in ("rows", "y")]
    for path in paths:
        if not path.is_file() or sha256(path) != hashes[path.name]:
            raise ValueError(f"Missing or changed Task 4 export: {path}")
    rows, labels = map(pd.read_csv, paths)
    if len(rows) != len(labels) or len(rows) != manifest["matrix_shapes"][split][0]:
        raise ValueError(f"Misaligned {split} exports")
    if not rows.split.eq(split).all() or rows.duplicated(["dataset", "unit", "cycle"]).any():
        raise ValueError(f"Invalid row keys or split designation in {split}")
    return rows, labels.RUL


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
    if train_groups & validation_groups:
        raise ValueError("A conservative engine group occurs in both splits")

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
