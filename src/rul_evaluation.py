"""Flight, engine-group, alert, and offline planning metrics."""

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, r2_score

import pdm_business as business
from rul_metrics import late_rate, mae, mean_bias, nasa_score, rmse


def regression_metrics(y, prediction, groups, critical_rul):
    y = np.asarray(y)
    prediction = np.asarray(prediction)
    critical = y <= critical_rul
    group_mae = pd.Series(np.abs(prediction - y)).groupby(np.asarray(groups)).mean()
    return {
        "flights": len(y),
        "groups": len(group_mae),
        "mae_cycles": mae(y, prediction),
        "rmse_cycles": rmse(y, prediction),
        "r2": r2_score(y, prediction) if len(y) > 1 and np.ptp(y) > 0 else None,
        "nasa_score_mean": nasa_score(y, prediction),
        "late_rate": late_rate(y, prediction),
        "bias_cycles": mean_bias(y, prediction),
        "group_macro_mae_cycles": group_mae.mean(),
        "critical_flights": int(critical.sum()),
        "critical_mae_cycles": mae(y[critical], prediction[critical]) if critical.any() else None,
        "critical_late_rate": late_rate(y[critical], prediction[critical]) if critical.any() else None,
    }


def score_predictions(frame, critical_rul):
    return regression_metrics(frame.RUL, frame.predicted_RUL, frame.conservative_group, critical_rul)


def error_breakdown(frame, critical_rul):
    rows = []
    for model, predictions in frame.groupby("model", sort=False):
        for dimension in ("engine_id", "dataset", "flight_class", "conservative_group"):
            for name, group in predictions.groupby(dimension):
                rows.append(dict(model=model, dimension=dimension, segment=name,
                                 **score_predictions(group, critical_rul)))
    return pd.DataFrame(rows)


def alert_breakdown(frame, horizon):
    rows = []
    for model, predictions in frame.groupby("model", sort=False):
        tn, fp, fn, tp = confusion_matrix(
            predictions.RUL <= horizon, predictions.predicted_RUL <= horizon,
            labels=[False, True],
        ).ravel()
        rows.append(dict(model=model, horizon_cycles=horizon, true_negative=tn,
                         false_positive=fp, false_negative=fn, true_positive=tp,
                         recall=tp / (tp + fn) if tp + fn else None,
                         precision=tp / (tp + fp) if tp + fp else None))
    return pd.DataFrame(rows)


def complete_lifetimes(frame):
    """Check that the simulated decision policy has every flight to end of life."""
    for engine, history in frame.groupby("engine_id"):
        history = history.sort_values("cycle")
        n = len(history)
        if not (np.array_equal(history.cycle, np.arange(1, n + 1))
                and np.array_equal(history.RUL, n - history.cycle)):
            raise ValueError(f"Planning simulation requires a complete run-to-failure history: {engine}")
    return business.engine_lifetimes(frame, unit_col="engine_id")


def tune_triggers(validation, assumptions, max_buffer):
    """Choose the least costly feasible trigger using validation predictions."""
    chosen = {}
    sweep = []
    for name, frame in validation.groupby("model", sort=False):
        complete_lifetimes(frame)
        candidates = []
        for threshold in range(assumptions.lead_time_cycles,
                               assumptions.lead_time_cycles + max_buffer + 1):
            result = business.predictive_policy(
                frame, "predicted_RUL", threshold, assumptions, unit_col="engine_id"
            )
            sweep.append(dict(model=name, trigger_cycles=threshold, **result))
            if result["failures_in_service"] == 0:
                candidates.append((result["cost_per_cycle_kusd"], threshold))
        chosen[name] = min(candidates)[1] if candidates else None
    return chosen, pd.DataFrame(sweep)


def policy_comparison(frame, assumptions, fixed_interval, triggers):
    grouped = frame.groupby("model", sort=False)
    first = frame.loc[frame.model.eq(frame.model.iloc[0])]
    fixed = business.fixed_interval_policy(complete_lifetimes(first), fixed_interval, assumptions)
    cost_fixed = fixed["cost_per_cycle_kusd"]
    rows = [dict(model="fixed_schedule", threshold_cycles=fixed_interval, status="fixed reference",
                 lead_time_cycles=assumptions.lead_time_cycles, cost_vs_fixed_pct=0.0, **fixed)]
    for name, predictions in grouped:
        eol = complete_lifetimes(predictions)
        threshold = triggers[name]
        if threshold is None:
            rows.append(dict(model=name, status="no feasible validation trigger", engines=len(eol)))
            continue
        result = business.predictive_policy(
            predictions, "predicted_RUL", threshold, assumptions, unit_col="engine_id"
        )
        warnings = predictions.loc[predictions.predicted_RUL <= threshold]
        first_alert = warnings.groupby("engine_id").cycle.min()
        rows.append(dict(
            model=name, threshold_cycles=threshold, status="locked validation trigger",
            lead_time_cycles=assumptions.lead_time_cycles,
            histories_with_alert=len(first_alert),
            median_warning_cycles=(eol - first_alert).dropna().median(),
            cost_vs_fixed_pct=100 * (result["cost_per_cycle_kusd"] / cost_fixed - 1),
            **result,
        ))
    return pd.DataFrame(rows)
