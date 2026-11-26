"""
rul_metrics.py  -  how we score a Remaining-Useful-Life (RUL) model
====================================================================

WHY THIS FILE EXISTS
--------------------
Task 2 asks for KPIs, Task 7 asks for "evaluation metrics definition", and
Task 8/9 must apply them. This file is the single place where every metric is
defined, so the numbers in reports, slides and notebooks always agree.

THE ONE IDEA A NON-TECHNICAL READER NEEDS
-----------------------------------------
An RUL model can be wrong in two directions, and they do NOT cost the same:

  * EARLY  prediction (model says fewer flights remain than really do)
           -> we remove the engine too soon -> we pay for life we never used.
  * LATE   prediction (model says MORE flights remain than really do)
           -> the engine may fail before we act -> unscheduled removal,
              aircraft on ground, possible safety event. Much more expensive.

Ordinary accuracy measures (MAE, RMSE) treat both directions equally.
That is why we ALSO report NASA's asymmetric score and the late-prediction
rate. Same RMSE, very different business outcome - see script 02.

Sign convention used everywhere in this folder:
    error = predicted_RUL - true_RUL
    error > 0  -> LATE / over-estimation  (dangerous)
    error < 0  -> EARLY / under-estimation (wasteful)
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _arr(x):
    return np.asarray(x, dtype=float)


# ---------------------------------------------------------------------------
# 1. Symmetric accuracy metrics (unit: flight cycles)
# ---------------------------------------------------------------------------
def mae(y_true, y_pred) -> float:
    """Mean Absolute Error: 'on average we are off by X flights'. Easy to explain."""
    return float(np.mean(np.abs(_arr(y_pred) - _arr(y_true))))


def rmse(y_true, y_pred) -> float:
    """Root Mean Squared Error: like MAE but punishes big misses more strongly."""
    return float(np.sqrt(np.mean((_arr(y_pred) - _arr(y_true)) ** 2)))


# ---------------------------------------------------------------------------
# 2. Asymmetric, safety-aware metrics
# ---------------------------------------------------------------------------
def nasa_score(y_true, y_pred, mean: bool = True) -> float:
    """
    NASA scoring function (Saxena et al., 2008), as used for C-MAPSS,
    N-CMAPSS (Arias Chao et al., 2021, Eq. 8) and the PHM Society 2021
    data challenge.

        s_j = exp(+error/10) - 1   if error > 0  (late  -> steeper penalty)
        s_j = exp(-error/13) - 1   if error <= 0 (early -> milder penalty)

    Lower is better; 0 is perfect. mean=True returns the average per sample
    (PHM 2021 style); mean=False returns the sum (original PHM08 style).
    Note: the sum version grows with the number of samples, so only compare
    scores computed on the SAME test set.
    """
    e = _arr(y_pred) - _arr(y_true)
    s = np.where(e > 0, np.exp(e / 10.0) - 1.0, np.exp(-e / 13.0) - 1.0)
    return float(np.mean(s) if mean else np.sum(s))


def phm21_score(y_true, y_pred) -> float:
    """PHM Society 2021 N-CMAPSS challenge score: 0.5 * RMSE + 0.5 * mean NASA score."""
    return 0.5 * rmse(y_true, y_pred) + 0.5 * nasa_score(y_true, y_pred, mean=True)


def late_rate(y_true, y_pred, tolerance: float = 0.0) -> float:
    """Share of predictions that are LATE by more than `tolerance` flights (0..1)."""
    e = _arr(y_pred) - _arr(y_true)
    return float(np.mean(e > tolerance))


def mean_bias(y_true, y_pred) -> float:
    """Average signed error. Positive = model tends to be late (optimistic)."""
    return float(np.mean(_arr(y_pred) - _arr(y_true)))


def alpha_band_accuracy(y_true, y_pred, alpha: float = 0.2, min_band: float = 5.0) -> float:
    """
    Share of predictions inside a +/- alpha * true_RUL band (simplified version
    of the alpha-lambda idea from Saxena et al.'s prognostic metrics).
    Close to failure the band would shrink to zero, so we keep a minimum width
    of `min_band` flights.
    """
    yt, yp = _arr(y_true), _arr(y_pred)
    band = np.maximum(alpha * yt, min_band)
    return float(np.mean(np.abs(yp - yt) <= band))


# ---------------------------------------------------------------------------
# 3. Decision-zone metrics: accuracy where it actually matters
# ---------------------------------------------------------------------------
def critical_zone_mask(y_true, threshold: float = 20.0):
    """Rows where the TRUE RUL is <= threshold: the zone where removals get planned."""
    return _arr(y_true) <= threshold


def full_report(y_true, y_pred, critical_threshold: float = 20.0) -> dict:
    """All model-level KPIs in one dictionary (used by scripts 02 and 05)."""
    yt, yp = _arr(y_true), _arr(y_pred)
    m = critical_zone_mask(yt, critical_threshold)
    rep = {
        "MAE_cycles": mae(yt, yp),
        "RMSE_cycles": rmse(yt, yp),
        "bias_cycles(+late)": mean_bias(yt, yp),
        "NASA_score_mean": nasa_score(yt, yp, mean=True),
        "PHM21_score": phm21_score(yt, yp),
        "late_rate": late_rate(yt, yp),
        "alpha20_accuracy": alpha_band_accuracy(yt, yp),
    }
    if m.any():
        rep[f"MAE_critical(RUL<={int(critical_threshold)})"] = mae(yt[m], yp[m])
        rep[f"late_rate_critical(RUL<={int(critical_threshold)})"] = late_rate(yt[m], yp[m])
    return rep


def per_engine_report(df: pd.DataFrame, unit_col="unit", true_col="RUL", pred_col="pred") -> pd.DataFrame:
    """MAE / RMSE / bias per engine. With few engines, averages can hide a bad engine."""
    rows = []
    for u, g in df.groupby(unit_col):
        rows.append({unit_col: u,
                     "flights": len(g),
                     "MAE": mae(g[true_col], g[pred_col]),
                     "RMSE": rmse(g[true_col], g[pred_col]),
                     "bias(+late)": mean_bias(g[true_col], g[pred_col])})
    return pd.DataFrame(rows).sort_values("RMSE", ascending=False)
