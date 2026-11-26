"""
05_task7_model_comparison.py
============================

BUSINESS QUESTION THIS SCRIPT ANSWERS
-------------------------------------
"Which model should we recommend, and does it beat a simple baseline in
BUSINESS terms, not only in accuracy?"   (Task 7 model selection, Task 8 baseline,
Task 9 comparison)

MODELS COMPARED (the Task 7 shortlist - see 05_task7_solution_design/01_model_selection.md)
------------------------------------------------------------------------------------------
  0a Baseline: mean RUL       - always predicts the training average. Any real
                                model MUST beat this, otherwise ML adds nothing.
  0b Baseline: age-based      - 'average life minus flights flown'. This is how
                                a fixed-interval planner thinks, so beating it
                                shows the value of SENSOR data.
  1  Ridge regression         - transparent linear model (explainable weights).
  2  Random Forest            - non-linear, handles interactions between flight
                                conditions and wear (non-linear engine model).
  3  Gradient boosting        - strong non-linear tabular model (Task 9 candidate).
  4  Gradient boosting, q=0.3 - predicts a CAUTIOUS RUL (30th percentile):
                                deliberately biased early, matching the asymmetric
                                cost of being late. Task 9 enhancement candidate.

VALIDATION DESIGN (no leakage)
------------------------------
* Engines never appear in two splits (grouped by engine id).
* Preprocessing (scaling) lives inside each model pipeline, so it is fitted on
  training data only, also inside every cross-validation fold.
* The maintenance trigger for each model is chosen on VALIDATION predictions
  (out-of-fold, or a separate validation file) and applied to TEST once.
* Optional RUL cap (piecewise-linear target, common in the literature, e.g. 65
  flights for N-CMAPSS): early-life RUL cannot be read from sensors because
  healthy engines look alike, so capping removes noise from training.
  The cap affects TRAINING targets only; scores use the true RUL.

TWO WAYS TO RUN
---------------
1) Toy fleet (default, runs anywhere in ~1 minute):
       python 05_task7_model_comparison.py
2) Our REAL Task 4 data. Each CSV must contain the feature columns plus the
   target, an engine/group id and the cycle number in ONE table:
       python 05_task7_model_comparison.py \
           --train-csv path/train.csv --valid-csv path/validation.csv \
           --test-csv path/test.csv --target RUL --group source,unit \
           --cycle cycle --drop flight_class --cap 65
   If Task 4 stores features (X) and labels/metadata separately, join them first:
       X = pd.read_csv("X_train.csv"); meta = pd.read_csv("meta_train.csv")
       pd.concat([X, meta], axis=1).to_csv("train.csv", index=False)
   Columns listed in --group, --cycle, --target, --drop are never used as inputs.

OUTPUTS: outputs/05_model_comparison_*.csv and 05_model_comparison.png
"""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import pdm_business as pb
import rul_metrics as rm
from toy_fleet import simulate_fleet, add_history_features, SENSOR_COLS, CONDITION_COLS

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)


class MeanBaseline(BaseEstimator, RegressorMixin):
    """Predicts the average training RUL for every flight."""
    def fit(self, X, y):
        self.mean_ = float(np.mean(y)); return self
    def predict(self, X):
        return np.full(len(X), self.mean_)


class AgeBaseline(BaseEstimator, RegressorMixin):
    """'Average engine life minus flights already flown' - uses NO sensor data."""
    def __init__(self, cycle_col="cycle"):
        self.cycle_col = cycle_col
    def fit(self, X, y):
        life = X[self.cycle_col].values + np.asarray(y)
        self.mean_life_ = float(np.mean(life)); return self
    def predict(self, X):
        return np.maximum(self.mean_life_ - X[self.cycle_col].values, 0)


def model_zoo(seed=0):
    return {
        "0a Baseline (mean RUL)": MeanBaseline(),
        "0b Baseline (age-based)": "AGE",       # built later, needs cycle column
        "1 Ridge regression": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "2 Random Forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=3, max_features=0.5,
                                                 random_state=seed, n_jobs=-1),
        "3 Gradient boosting": HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05,
                                                             random_state=seed),
        "4 Gradient boosting (cautious q=0.3)": HistGradientBoostingRegressor(loss="quantile", quantile=0.3,
                                                                             max_iter=300, learning_rate=0.05,
                                                                             random_state=seed),
    }


def load_data(args):
    if args.train_csv:
        tr = pd.read_csv(args.train_csv)
        te = pd.read_csv(args.test_csv)
        va = pd.read_csv(args.valid_csv) if args.valid_csv else None
        group_cols = [c.strip() for c in args.group.split(",")]
        for d in [x for x in (tr, va, te) if x is not None]:
            d["_engine"] = d[group_cols].astype(str).agg("|".join, axis=1)
        exclude = set(group_cols + [args.target, args.cycle, "_engine"] +
                      [c.strip() for c in args.drop.split(",") if c.strip()])
        feats = [c for c in tr.columns if c not in exclude and pd.api.types.is_numeric_dtype(tr[c])]
        return tr, va, te, feats, args.target, args.cycle, "real Task 4 data"
    fleet = add_history_features(simulate_fleet(n_units=100, seed=13))
    fleet["_engine"] = fleet["unit"].astype(str)
    units = np.sort(fleet["unit"].unique())
    rng = np.random.default_rng(1); rng.shuffle(units)
    tr = fleet[fleet["unit"].isin(units[:70])].copy()
    te = fleet[fleet["unit"].isin(units[70:])].copy()
    feats = SENSOR_COLS + CONDITION_COLS + [c for c in fleet.columns if c.endswith(("_trailing3", "_delta_prev"))]
    return tr, None, te, feats, "RUL", "cycle", "toy fleet (illustrative only)"


def fit_predict(model, Xtr, ytr, Xte, cycle_col, cap):
    y_fit = np.minimum(ytr, cap) if cap else ytr
    if isinstance(model, str) and model == "AGE":
        m = AgeBaseline(cycle_col).fit(Xtr, ytr)          # age baseline uses true lifetimes
        return m.predict(Xte)
    m = clone(model).fit(Xtr, y_fit)
    return np.maximum(m.predict(Xte), 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--train-csv"); ap.add_argument("--valid-csv"); ap.add_argument("--test-csv")
    ap.add_argument("--target", default="RUL"); ap.add_argument("--group", default="unit")
    ap.add_argument("--cycle", default="cycle"); ap.add_argument("--drop", default="")
    ap.add_argument("--cap", type=float, default=0, help="RUL cap for training targets (0 = none)")
    ap.add_argument("--folds", type=int, default=5)
    args = ap.parse_args()

    tr, va, te, feats, target, cyc, source = load_data(args)
    ca = pb.CostAssumptions()
    print(f"\nData source: {source}")
    print(f"Engines  train={tr['_engine'].nunique()}  valid={0 if va is None else va['_engine'].nunique()}  "
          f"test={te['_engine'].nunique()}   features={len(feats)}   RUL cap={args.cap or 'none'}")

    cols_needed = feats + ([cyc] if cyc not in feats else [])
    rows_val, rows_test, rows_biz = [], [], []
    test_preds = {}
    for name, model in model_zoo().items():
        # ---- validation predictions: separate file or engine-grouped OOF ----
        if va is not None:
            vdf = va.copy()
            vdf["pred"] = fit_predict(model, tr[cols_needed], tr[target].values, va[cols_needed], cyc, args.cap)
        else:
            vdf = tr.copy(); vdf["pred"] = np.nan
            n_f = min(args.folds, tr["_engine"].nunique())
            for a, b in GroupKFold(n_splits=n_f).split(tr, groups=tr["_engine"]):
                vdf.iloc[b, vdf.columns.get_loc("pred")] = fit_predict(
                    model, tr.iloc[a][cols_needed], tr.iloc[a][target].values, tr.iloc[b][cols_needed], cyc, args.cap)
        # ---- final fit on all training (+validation) engines, predict test ----
        fit_df = tr if va is None else pd.concat([tr, va])
        tdf = te.copy()
        tdf["pred"] = fit_predict(model, fit_df[cols_needed], fit_df[target].values, te[cols_needed], cyc, args.cap)
        test_preds[name] = tdf

        rv = rm.full_report(vdf[target], vdf["pred"]); rv["model"] = name; rows_val.append(rv)
        rt = rm.full_report(tdf[target], tdf["pred"]); rt["model"] = name; rows_test.append(rt)

        kw = dict(unit_col="_engine", cycle_col=cyc, rul_col=target)
        trig = pb.best_trigger(vdf, "pred", ca, max_failure_rate=0.02, **kw)
        b = pb.predictive_policy(tdf, "pred", trig, ca, label=name, **kw)
        b["trigger_chosen_on_validation"] = trig
        rows_biz.append(b)

    fit_eol = pb.engine_lifetimes(tr if va is None else pd.concat([tr, va]), "_engine", cyc, target)
    test_eol = pb.engine_lifetimes(te, "_engine", cyc, target)
    T_safe = pb.safe_fixed_interval(fit_eol, 0.02)
    ref = pb.fixed_interval_policy(test_eol, T_safe, ca)
    ref["policy"] = f"Reference: fixed interval, safety-first ({T_safe} fl.)"
    biz = pd.DataFrame(rows_biz + [ref])
    biz["cost_vs_safe_fixed_%"] = 100 * (biz["cost_per_cycle_kusd"] / ref["cost_per_cycle_kusd"] - 1)

    val = pd.DataFrame(rows_val).set_index("model")
    test = pd.DataFrame(rows_test).set_index("model")
    pd.set_option("display.width", 240)
    print("\nVALIDATION KPIs (used for choosing models and triggers)")
    print(val.round(2).to_string())
    print("\nTEST KPIs (reported once, never used for choices)")
    print(test.round(2).to_string())
    print("\nBUSINESS OUTCOME on test engines (trigger chosen on validation, <=2 % failure constraint)")
    print(biz[["policy", "trigger_chosen_on_validation", "failures_in_service", "mean_wasted_life_cycles",
               "life_used_%", "cost_per_cycle_kusd", "cost_vs_safe_fixed_%"]].round(2).to_string(index=False))

    tag = ("real" if args.train_csv else "toy") + (f"_cap{int(args.cap)}" if args.cap else "")
    val.round(3).to_csv(OUT / f"05_model_comparison_validation_{tag}.csv")
    test.round(3).to_csv(OUT / f"05_model_comparison_test_{tag}.csv")
    biz.round(3).to_csv(OUT / f"05_model_comparison_business_{tag}.csv", index=False)

    best = val["NASA_score_mean"].drop(index=[i for i in val.index if i.startswith("0")]).idxmin()
    rm.per_engine_report(test_preds[best], "_engine", target, "pred").round(2).to_csv(
        OUT / f"05_per_engine_errors_{tag}.csv", index=False)
    print(f"\nModel with best validation NASA score (non-baseline): {best}")

    # ---- figure ---------------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))
    short = [n.split(" ", 1)[1].replace(" (", "\n(") for n in val.index]
    axes[0].bar(short, test["RMSE_cycles"], color="#2471a3"); axes[0].set_title("Test RMSE (flights)")
    axes[1].bar(short, test["late_rate"] * 100, color="#c0392b"); axes[1].set_title("Late predictions on test (%)")
    bz = biz.iloc[1:-1]          # mean baseline removed: it books every removal at once (cost explodes)
    axes[2].bar(short[1:], bz["cost_vs_safe_fixed_%"], color=["#7f8c8d"] + ["#27ae60"] * (len(bz) - 1))
    for i, (v, f) in enumerate(zip(bz["cost_vs_safe_fixed_%"], bz["failures_in_service"])):
        axes[2].text(i, v - 0.6, f"{f} fail.", ha="center", va="top", fontsize=8)
    axes[2].axhline(0, color="black", lw=0.8)
    axes[2].set_title("Cost per flight vs safety-first fixed interval (%)\n(mean baseline omitted: +700 %)")
    for ax in axes:
        ax.tick_params(axis="x", rotation=60, labelsize=8); ax.grid(axis="y", alpha=0.3)
    fig.suptitle(f"Task 7 shortlist compared on ML and business KPIs - {source}")
    fig.tight_layout()
    fig.savefig(OUT / f"05_model_comparison_{tag}.png", dpi=150)
    plt.close(fig)
    print(f"Saved to {OUT}")


if __name__ == "__main__":
    main()
