"""Develop Task 8/9 models and evaluate the frozen comparison on supplied test."""

import argparse
import hashlib
import importlib.metadata
import json
import platform
import sys
import tempfile
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import LeaveOneGroupOut
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "denzel-task7/06_code"))
import pdm_business as business
from baselines import AgeBaseline, MeanBaseline
from src.preprocessing import META, sha256
from src.rul_evaluation import (
    alert_breakdown, complete_lifetimes, error_breakdown, policy_comparison,
    regression_metrics, score_predictions, tune_triggers,
)
from src.rul_modeling import FlightData, assert_disjoint_groups, build_regressor, predict_rul

SETTINGS = ROOT / "config/modeling.json"
TASK4_MANIFEST = ROOT / "reports/results/task4/manifest.json"
MODEL_CODE = (
    "config/modeling.json",
    "scripts/run_task8_task9.py",
    "src/rul_modeling.py",
    "src/rul_evaluation.py",
    "src/preprocessing.py",
    "denzel-task7/06_code/baselines.py",
    "denzel-task7/06_code/rul_metrics.py",
    "denzel-task7/06_code/pdm_business.py",
)
REFERENCES = {"mean_rul", "age_based"}


def atomic_write(path, writer):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        temporary = Path(directory) / path.name
        writer(temporary)
        temporary.replace(path)


def write_json(path, value):
    atomic_write(path, lambda temporary: temporary.write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n"))
    return sha256(path)


def write_csv(path, frame):
    atomic_write(path, lambda temporary: frame.to_csv(temporary, index=False, float_format="%.10g"))
    return sha256(path)


def protocol():
    modules = ("numpy", "pandas", "scipy", "scikit-learn", "joblib", "threadpoolctl")
    return {
        "prepared_version": json.loads(TASK4_MANIFEST.read_text())["version_id"],
        "prepared_manifest_sha256": sha256(TASK4_MANIFEST),
        "code_sha256": {file: sha256(ROOT / file) for file in MODEL_CODE},
        "software": {"python": platform.python_version(),
                     **{module: importlib.metadata.version(module) for module in modules}},
        "settings": json.loads(SETTINGS.read_text()),
    }


def policy_settings(settings):
    options = dict(settings["policy"])
    max_buffer = options.pop("max_buffer_cycles")
    return business.CostAssumptions(**options), max_buffer


def build_model(spec, feature_sets, seed):
    if spec["method"] == "mean":
        return MeanBaseline()
    if spec["method"] == "age":
        return AgeBaseline()
    return build_regressor(spec, feature_sets, seed)


def prediction_frame(name, model, X, y):
    frame = X[META].copy()
    frame.insert(0, "model", name)
    frame["RUL"] = y.to_numpy()
    frame["predicted_RUL"] = predict_rul(model, X)
    frame["error"] = frame.predicted_RUL - frame.RUL
    return frame


def grouped_scores(spec, data, X, y, settings):
    name = spec["id"]
    groups = X.conservative_group
    critical = settings["critical_rul_cycles"]
    prediction = np.full(len(y), np.nan)
    fold_rows = []
    for train_index, holdout_index in LeaveOneGroupOut().split(X, y, groups):
        fold_model = build_model(spec, data.feature_sets, settings["seed"])
        # A fresh pipeline fits imputation, scaling, and regression in this fold.
        fold_model.fit(X.iloc[train_index], y.iloc[train_index])
        prediction[holdout_index] = predict_rul(fold_model, X.iloc[holdout_index])
        held = groups.iloc[holdout_index]
        fold_rows.append(dict(
            model=name, held_group=held.iloc[0], fit_flights=len(train_index),
            **regression_metrics(y.iloc[holdout_index], prediction[holdout_index], held, critical),
        ))
    if not np.isfinite(prediction).all():
        raise ValueError(f"Incomplete out-of-fold predictions for {name}")
    pooled = regression_metrics(y, prediction, groups, critical)
    return dict(model=name, **pooled), fold_rows


def score_order(row):
    return row["nasa_score_mean"], row["rmse_cycles"], row["model"]


def develop(output):
    frozen_protocol = protocol()
    settings = frozen_protocol["settings"]
    data = FlightData(ROOT)
    train, y_train = data.split("train")
    validation, y_validation = data.split("validation")
    assert_disjoint_groups(train, validation)

    specs = settings["models"]
    cv_rows, folds = [], []
    for spec in specs:
        summary, fold_rows = grouped_scores(spec, data, train, y_train, settings)
        cv_rows.append(dict(family=spec["family"], stage=spec["stage"], **summary))
        folds.extend(fold_rows)
    by_model = {row["model"]: row for row in cv_rows}
    shortlist = {
        min((row for row in cv_rows if row["family"] == family), key=score_order)["model"]
        for family in {spec["family"] for spec in specs}
    }

    fitted, development, validation_frames, experiment = {}, [], [], []
    critical = settings["critical_rul_cycles"]
    for spec in specs:
        name = spec["id"]
        fold_rmse = [row["rmse_cycles"] for row in folds if row["model"] == name]
        row = dict(model=name, family=spec["family"], stage=spec["stage"],
                   method=spec["method"], feature_set=spec["features"],
                   parameters=json.dumps(spec["parameters"], sort_keys=True),
                   cv_nasa=by_model[name]["nasa_score_mean"], cv_rmse=by_model[name]["rmse_cycles"],
                   cv_fold_rmse_min=min(fold_rmse), cv_fold_rmse_max=max(fold_rmse),
                   advanced_to_validation=name in shortlist)
        if name in shortlist:
            model = build_model(spec, data.feature_sets, settings["seed"]).fit(train, y_train)
            fitted[name] = model
            for split, X, y in (("train", train, y_train), ("validation", validation, y_validation)):
                predictions = prediction_frame(name, model, X, y)
                scores = score_predictions(predictions, critical)
                development.append(dict(model=name, stage=spec["stage"], split=split, **scores))
            validation_frames.append(predictions)
            row.update(validation_nasa=scores["nasa_score_mean"], validation_rmse=scores["rmse_cycles"],
                       validation_mae=scores["mae_cycles"], validation_r2=scores["r2"],
                       validation_late_rate=scores["late_rate"])
        experiment.append(row)

    chosen_scores = [row for row in development if row["split"] == "validation"]
    best_baseline = min((row for row in chosen_scores if row["model"] in REFERENCES), key=score_order)
    best_initial = min((row for row in chosen_scores
                        if row["stage"] == "initial" and row["model"] not in REFERENCES), key=score_order)
    best_enhancement = min((row for row in chosen_scores if row["stage"] == "enhancement"), key=score_order)
    selected_regressor = min((best_initial, best_enhancement), key=score_order)
    # A sensor model must improve on both no-sensor forecasts on both ranking metrics.
    target_met = all(
        selected_regressor[metric] < baseline[metric]
        for baseline in chosen_scores if baseline["model"] in REFERENCES
        for metric in ("nasa_score_mean", "rmse_cycles")
    )
    recommended = selected_regressor if target_met else best_baseline
    test_models = [spec["id"] for spec in specs if spec["stage"] == "initial"] + [best_enhancement["model"]]
    selected_names = {
        "best_baseline": best_baseline["model"],
        "best_initial_regressor": best_initial["model"],
        "best_enhancement": best_enhancement["model"],
        "selected_regressor": selected_regressor["model"],
        "recommended": recommended["model"],
    }
    validation_predictions = pd.concat(validation_frames, ignore_index=True)
    assumptions, max_buffer = policy_settings(settings)
    train_reference = train[["engine_id", "cycle"]].assign(RUL=y_train)
    interval = business.safe_fixed_interval(complete_lifetimes(train_reference), max_failure_rate=0)
    triggers, sweep = tune_triggers(validation_predictions, assumptions, max_buffer)
    validation_business = policy_comparison(validation_predictions, assumptions, interval, triggers)

    development = pd.DataFrame(development)
    tables = {
        "task8/implementation-metrics.csv": development.loc[development.stage.eq("initial")],
        "task9/development-metrics.csv": development,
        "task9/validation-predictions.csv": validation_predictions,
        "task9/validation-error-breakdown.csv": error_breakdown(validation_predictions, critical),
        "task9/cv-by-group.csv": pd.DataFrame(folds),
        "task9/experiment-log.csv": pd.DataFrame(experiment).assign(
            frozen_test_candidate=lambda rows: rows.model.isin(test_models),
            recommended=lambda rows: rows.model.eq(recommended["model"]),
        ),
        "task9/validation-trigger-sweep.csv": sweep,
        "task9/validation-policy.csv": validation_business,
    }
    locked = dict(
        protocol=frozen_protocol, fitted_models=list(fitted), selection=selected_names,
        validation_accuracy_target_met=target_met, test_models=test_models,
        training_groups=sorted(train.conservative_group.unique()),
        validation_groups=sorted(validation.conservative_group.unique()),
        fixed_interval_cycles=interval, validation_triggers_cycles=triggers,
    )
    run_id = hashlib.sha256(json.dumps(locked, sort_keys=True).encode()).hexdigest()[:16]
    artifact = Path(".cache/models/rul") / run_id / "model-bundle.joblib"
    atomic_write(output / artifact, lambda temporary: joblib.dump(fitted, temporary, compress=3))
    locked["model_artifact"] = {"path": artifact.as_posix(), "sha256": sha256(output / artifact)}
    locked["development_outputs"] = {
        filename: write_csv(output / "reports/results" / filename, frame)
        for filename, frame in tables.items()
    }
    selection_sha = write_json(output / "reports/results/task9/selection.json", locked)
    print(f"Development complete. Selection SHA-256: {selection_sha}")
    print(json.dumps(selected_names, indent=2))


def evaluate(output):
    report_dir = output / "reports/results/task9"
    lock_path = report_dir / "selection.json"
    if not lock_path.is_file():
        raise ValueError("Run develop to save the model choice before evaluating the test split.")
    frozen = json.loads(lock_path.read_text())
    if protocol() != frozen["protocol"]:
        raise ValueError("The code, inputs, software or settings differ from the frozen selection.")
    artifact = frozen["model_artifact"]
    bundle = output / artifact["path"]
    if not bundle.is_file() or sha256(bundle) != artifact["sha256"]:
        raise ValueError("The saved model bundle is missing or does not match the selection.")
    for name, digest in frozen["development_outputs"].items():
        if sha256(output / "reports/results" / name) != digest:
            raise ValueError(f"Development evidence has changed: {name}")

    fitted = joblib.load(bundle)
    data = FlightData(ROOT)
    test, y_test = data.split("test")
    all_development = set(frozen["training_groups"]) | set(frozen["validation_groups"])
    if all_development.intersection(test.conservative_group):
        raise ValueError("A test engine group overlaps development groups")
    models = frozen["test_models"]
    predictions = pd.concat(
        [prediction_frame(name, fitted[name], test, y_test) for name in models], ignore_index=True
    )
    settings = frozen["protocol"]["settings"]
    critical = settings["critical_rul_cycles"]
    aggregate = pd.DataFrame(
        [dict(model=name, split="test", **score_predictions(group, critical))
         for name, group in predictions.groupby("model", sort=False)]
    )
    assumptions, _ = policy_settings(settings)
    policy = policy_comparison(predictions, assumptions, frozen["fixed_interval_cycles"],
                               frozen["validation_triggers_cycles"])
    tables = {
        "test-metrics.csv": aggregate,
        "test-predictions.csv": predictions,
        "test-error-breakdown.csv": error_breakdown(predictions, critical),
        "test-alert-confusion.csv": alert_breakdown(predictions, settings["alert_horizon_cycles"]),
        "test-policy.csv": policy,
    }
    hashes = {name: write_csv(report_dir / name, frame) for name, frame in tables.items()}
    write_json(report_dir / "test-evaluation.json", {
        "selection_sha256": sha256(lock_path),
        "prepared_version": frozen["protocol"]["prepared_version"],
        "models": models,
        "test_groups": sorted(test.conservative_group.unique()),
        "test_flights": len(test),
        "outputs": hashes,
    })
    print(aggregate[["model", "mae_cycles", "rmse_cycles", "r2", "nasa_score_mean", "late_rate"]]
          .round(3).to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("develop", "evaluate"))
    parser.add_argument("--output-root", type=Path, default=ROOT,
                        help="Directory for generated reports/results and the local model bundle")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        {"develop": develop, "evaluate": evaluate}[args.stage](args.output_root.resolve())


if __name__ == "__main__":
    main()
