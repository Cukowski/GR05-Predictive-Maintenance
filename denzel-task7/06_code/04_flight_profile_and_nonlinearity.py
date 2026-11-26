"""
04_flight_profile_and_nonlinearity.py
=====================================

BUSINESS QUESTIONS THIS SCRIPT ANSWERS
--------------------------------------
Denzel's two notes from the N-CMAPSS paper, turned into evidence:

  NOTE 1 - "N-CMAPSS was generated with a NON-LINEAR system model."
           [sensors] = F(flight conditions, hidden health)   (Arias Chao et al., 2021, Eq. 1)
           -> A sensor reading mixes two causes: HOW the engine was flown and
              HOW WORN it is. A straight-line model on raw sensors confuses the
              two; models that handle non-linear interactions (Random Forest,
              gradient boosting) and features that describe the flight are needed.

  NOTE 2 - "The technical validation depends on the flight profile."
           The paper shows the onset of abnormal wear comes EARLIER for long
           flights (DS02 unit 11, long: cycle 19; unit 15, medium: 24;
           unit 14, short: 36)   (Arias Chao et al., 2021, Section 3.4.3)
           -> 'Cycles' are not a fair clock: a long-haul cycle wears the engine
              more than a short-hop cycle. A single fixed interval in cycles is
              too late for long-haul engines and too early for short-haul ones.

WHAT IT PRODUCES (outputs/04_*.png / .csv)
-----------------------------------------
  Panel A  Fault onset and end of life by flight class
  Panel B  Same wear, different reading: sensor vs hidden wear by flight class
  Panel C  One fixed interval for the whole fleet: who fails, who wastes life
  Panel D  Linear vs non-linear models, with and without flight-condition inputs
           (honest reading: on this toy fleet the non-linear model is the big
            win; flight conditions help the linear model; the history features
            add little here. Check whether the same holds on our real Task 4
            features - that is experiment E5 in the Task 7 experimental plan.)

RUN:  python 04_flight_profile_and_nonlinearity.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import pdm_business as pb
import rul_metrics as rm
from toy_fleet import simulate_fleet, add_history_features, SENSOR_COLS, CONDITION_COLS, FLIGHT_CLASSES

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)
CLASS_COLORS = {1: "#27ae60", 2: "#e67e22", 3: "#2471a3"}


def main():
    fleet = add_history_features(simulate_fleet(n_units=120, seed=9))
    life = fleet.groupby("unit").agg(flight_class=("flight_class", "first"),
                                     onset=("onset_cycle", "first"), eol=("eol_cycle", "first"))
    summary = life.groupby("flight_class")[["onset", "eol"]].agg(["mean", "min", "max"]).round(1)
    summary.to_csv(OUT / "04_onset_eol_by_class.csv")
    print("\nA) Fault onset and end of life by flight class (toy fleet)")
    print(summary.to_string())

    # --- C) one fixed interval in cycles for everyone ----------------------
    T = pb.safe_fixed_interval(life["eol"], 0.02)
    life["failed_under_T"] = life["eol"] <= T
    life["wasted_under_T"] = np.where(life["failed_under_T"], 0, life["eol"] - T)
    per_class = life.groupby("flight_class").agg(engines=("eol", "size"),
                                                 failure_rate_pct=("failed_under_T", lambda s: 100 * s.mean()),
                                                 mean_wasted_flights=("wasted_under_T", "mean")).round(1)
    per_class.to_csv(OUT / "04_fixed_interval_by_class.csv")
    print(f"\nC) One safety-first fixed interval for the whole fleet: every {T} flights")
    print(per_class.to_string())

    # --- D) linear vs non-linear, with / without flight conditions ---------
    hist = [c for c in fleet.columns if c.endswith(("_trailing3", "_delta_prev"))]
    feature_sets = {
        "sensors only": SENSOR_COLS,
        "sensors + flight conditions": SENSOR_COLS + CONDITION_COLS,
        "sensors + conditions + history": SENSOR_COLS + CONDITION_COLS + hist,
    }
    models = {
        "Linear (Ridge)": lambda: make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "Random Forest": lambda: RandomForestRegressor(n_estimators=120, min_samples_leaf=3, max_features=0.5, random_state=0, n_jobs=-1),
    }
    gkf = GroupKFold(n_splits=5)
    rows = []
    for fs_name, cols in feature_sets.items():
        for m_name, make in models.items():
            pred = cross_val_predict(make(), fleet[cols], fleet["RUL"], groups=fleet["unit"], cv=gkf)
            rows.append({"features": fs_name, "model": m_name,
                         "RMSE": rm.rmse(fleet["RUL"], pred),
                         "NASA_score": rm.nasa_score(fleet["RUL"], pred),
                         "late_rate": rm.late_rate(fleet["RUL"], pred)})
    comp = pd.DataFrame(rows)
    comp.round(3).to_csv(OUT / "04_linear_vs_nonlinear.csv", index=False)
    print("\nD) Engine-grouped 5-fold cross-validation (no engine in both train and test fold)")
    print(comp.round(2).to_string(index=False))

    # --- figure ---------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    ax = axes[0, 0]
    data_on = [life.loc[life.flight_class == c, "onset"] for c in (1, 2, 3)]
    data_eol = [life.loc[life.flight_class == c, "eol"] for c in (1, 2, 3)]
    pos = np.array([1, 2, 3])
    ax.boxplot(data_on, positions=pos - 0.18, widths=0.3, patch_artist=True,
               boxprops=dict(facecolor="#f9e79f"))
    ax.boxplot(data_eol, positions=pos + 0.18, widths=0.3, patch_artist=True,
               boxprops=dict(facecolor="#aed6f1"))
    ax.set_xticks(pos, [FLIGHT_CLASSES[c]["name"] for c in (1, 2, 3)])
    ax.set_ylabel("flight cycles")
    ax.set_title("A  Fault onset (yellow) and end of life (blue) by flight class")
    ax.grid(alpha=0.3)

    ax = axes[0, 1]
    for c in (1, 2, 3):
        g = fleet[fleet.flight_class == c].sample(600, random_state=c)
        ax.scatter(g["degradation_hidden"], g["T48_K"], s=6, alpha=0.5, color=CLASS_COLORS[c],
                   label=FLIGHT_CLASSES[c]["name"])
    ax.set_xlabel("hidden wear (not measurable in real engines)")
    ax.set_ylabel("T48 exhaust temperature (K)")
    ax.set_title("B  Same wear, different reading: the flight changes the sensor")
    ax.legend(markerscale=3); ax.grid(alpha=0.3)

    ax = axes[1, 0]
    x = np.arange(3)
    ax.bar(x - 0.2, per_class["failure_rate_pct"], width=0.4, color="#c0392b", label="failures (%)")
    ax.bar(x + 0.2, per_class["mean_wasted_flights"], width=0.4, color="#e67e22", label="wasted life (flights)")
    ax.set_xticks(x, [FLIGHT_CLASSES[c]["name"] for c in (1, 2, 3)])
    ax.set_title(f"C  One fixed interval ({T} flights) for all routes")
    ax.legend(); ax.grid(axis="y", alpha=0.3)

    ax = axes[1, 1]
    piv = comp.pivot(index="features", columns="model", values="RMSE").loc[list(feature_sets)]
    piv.plot(kind="bar", ax=ax, color=["#95a5a6", "#2471a3"], rot=0)
    ax.set_ylabel("RMSE (flights), engine-grouped CV")
    ax.set_title("D  Non-linear model cuts error; flight context helps the linear model")
    ax.set_xticks(range(3), ["sensors\nonly", "sensors +\nflight conditions", "sensors + conditions\n+ history"])
    ax.grid(axis="y", alpha=0.3)

    fig.suptitle("Flight profile and the non-linear engine model: what they mean for maintenance (toy fleet)",
                 fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT / "04_flight_profile_and_nonlinearity.png", dpi=150)
    plt.close(fig)
    print(f"\nSaved to {OUT}")


if __name__ == "__main__":
    main()
