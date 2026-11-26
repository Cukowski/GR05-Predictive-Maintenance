"""
03_from_prediction_to_decision.py
=================================

BUSINESS QUESTION THIS SCRIPT ANSWERS
-------------------------------------
"The model says engine 17 has 14 flights left. What does the maintenance
planner actually DO with that number, and how do we choose the safety margin?"

This is the bridge between Task 7 (system workflow: input -> prediction ->
OUTPUT) and the business case: the OUTPUT of our system is not a number,
it is a DECISION - "book a shop visit now" or "keep flying".

WHAT IT DOES
------------
1. Trains a Random Forest on 'training' engines of the toy fleet
   (same type of model as in our Task 7 shortlist).
2. Predicts RUL after every flight for 'validation' engines.
3. Sweeps the decision trigger ("book removal when predicted RUL <= X")
   from aggressive to very cautious, and records for each X:
      - in-service failures (safety)
      - wasted remaining life (money thrown away)
      - cost per flight cycle (the combined business KPI)
4. Picks the cheapest X that keeps failures <= 2 % on validation engines
   (safety first, then cost), and checks it ONCE on untouched test engines.

THE MESSAGE FOR THE SLIDE
-------------------------
"Choosing the trigger is a business decision, not a modelling detail.
Too low: engines fail. Too high: we throw away life. The cost curve has a
sweet spot, and we choose it on validation data, never on test data."

RUN:  python 03_from_prediction_to_decision.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

import pdm_business as pb
from toy_fleet import simulate_fleet, add_history_features, SENSOR_COLS, CONDITION_COLS

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)


def main():
    fleet = add_history_features(simulate_fleet(n_units=90, seed=5))
    features = SENSOR_COLS + CONDITION_COLS + [c for c in fleet.columns if c.endswith(("_trailing3", "_delta_prev"))]

    units = np.sort(fleet["unit"].unique())
    rng = np.random.default_rng(0)
    rng.shuffle(units)
    train_u, valid_u, test_u = units[:50], units[50:70], units[70:]
    tr = fleet[fleet["unit"].isin(train_u)]
    va = fleet[fleet["unit"].isin(valid_u)].copy()
    te = fleet[fleet["unit"].isin(test_u)].copy()

    model = RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=0, n_jobs=-1)
    model.fit(tr[features], tr["RUL"])
    va["pred"] = model.predict(va[features])
    te["pred"] = model.predict(te[features])

    ca = pb.CostAssumptions()
    rows = []
    for trig in range(ca.lead_time_cycles, ca.lead_time_cycles + 36):
        r = pb.predictive_policy(va, "pred", trig, ca)
        r["trigger"] = trig
        rows.append(r)
    sweep = pd.DataFrame(rows)
    chosen = pb.best_trigger(va, "pred", ca, max_failure_rate=0.02)
    sweep.round(3).to_csv(OUT / "03_trigger_sweep_validation.csv", index=False)

    train_eol = pb.engine_lifetimes(tr)
    T_safe = pb.safe_fixed_interval(train_eol, 0.02)
    test_cmp = pb.compare_policies(te, "pred", chosen, T_safe, ca)
    test_cmp.round(3).to_csv(OUT / "03_test_policy_comparison.csv", index=False)

    pd.set_option("display.width", 220)
    print("\nTRIGGER SWEEP on validation engines (excerpt)")
    print(sweep[["trigger", "failure_rate_%", "mean_wasted_life_cycles", "cost_per_cycle_kusd"]]
          .iloc[::3].round(2).to_string(index=False))
    print(f"\nChosen trigger (cheapest with <= 2 % failures on validation): RUL <= {chosen:g} "
          f"= {ca.lead_time_cycles} flights lead time + {chosen - ca.lead_time_cycles:g} flights safety buffer")
    print("\nONE-TIME CHECK on untouched test engines")
    print(test_cmp.round(2).to_string(index=False))

    # --- figure -------------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(9, 5))
    ax1.plot(sweep["trigger"], sweep["cost_per_cycle_kusd"], color="#2471a3", lw=2.2, label="cost per flight cycle")
    ax1.set_xlabel("Decision trigger: book removal when predicted RUL <= X flights")
    ax1.set_ylabel("Cost per flight cycle (k USD, toy scale)", color="#2471a3")
    ax2 = ax1.twinx()
    ax2.plot(sweep["trigger"], sweep["failure_rate_%"], color="#c0392b", ls="--", label="in-service failures %")
    ax2.plot(sweep["trigger"], sweep["mean_wasted_life_cycles"], color="#e67e22", ls=":", lw=2, label="wasted life (flights)")
    ax2.set_ylabel("Failures (%)  /  wasted life (flights)")
    ax1.axvline(chosen, color="black", lw=1)
    ax1.text(chosen + 0.4, ax1.get_ylim()[1] * 0.97, f"chosen X = {chosen:g}", va="top")
    lines = [l for l in ax1.get_lines() + ax2.get_lines() if not l.get_label().startswith("_")]
    ax1.legend(lines, [l.get_label() for l in lines], loc="upper center")
    ax1.grid(alpha=0.3)
    ax1.set_title("Choosing the safety margin is a business decision (validation engines, toy data)")
    fig.tight_layout()
    fig.savefig(OUT / "03_trigger_tradeoff.png", dpi=150)
    plt.close(fig)

    # --- figure 2: what the planner sees for three test engines -------------
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), sharey=True)
    for ax, u in zip(axes, test_u[:3]):
        g = te[te["unit"] == u]
        ax.plot(g["cycle"], g["RUL"], color="black", label="true RUL")
        ax.plot(g["cycle"], g["pred"], color="#2471a3", label="predicted RUL")
        ax.axhline(chosen, color="#c0392b", ls="--", label=f"trigger {chosen:g}")
        hit = g.loc[g["pred"] <= chosen, "cycle"]
        if len(hit):
            ax.axvline(hit.iloc[0], color="#27ae60", ls=":", label="removal booked")
        ax.set_title(f"Test engine {u} (flight class {int(g['flight_class'].iloc[0])})")
        ax.set_xlabel("flight cycle"); ax.grid(alpha=0.3)
    axes[0].set_ylabel("remaining flights"); axes[0].legend(fontsize=8)
    fig.suptitle("What the maintenance planner sees (toy data)")
    fig.tight_layout()
    fig.savefig(OUT / "03_planner_view.png", dpi=150)
    plt.close(fig)
    print(f"\nSaved to {OUT}")


if __name__ == "__main__":
    main()
