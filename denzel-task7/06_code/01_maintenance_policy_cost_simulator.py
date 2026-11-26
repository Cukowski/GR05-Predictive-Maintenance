"""
01_maintenance_policy_cost_simulator.py
=======================================

BUSINESS QUESTION THIS SCRIPT ANSWERS
-------------------------------------
"How does knowing an engine's remaining useful life save money compared with
what operators can do WITHOUT a model?"

WHAT IT DOES (plain language)
-----------------------------
1. Creates a toy fleet of engines (toy_fleet.py) and splits it into
   'past experience' engines (used to tune the policies) and 'new' engines
   (used to judge them) - the same discipline as our train/test split.
2. Gives the predictive policy an IMPERFECT RUL estimate (true RUL + error).
   The error is large far from failure and smaller near failure, which is how
   RUL models typically behave. Its size is a parameter you can change.
3. Compares four policies on the same new engines:
   corrective, best fixed interval, predictive, oracle (ceiling).
4. Runs a sensitivity analysis: does predictive still win if the unscheduled
   premium is lower, or the model is worse?

HOW TO PRESENT IT
-----------------
* Lead with the TRADE-OFF chart (outputs/01_policy_comparison.png):
  fixed intervals avoid failures only by throwing life away; predictive keeps
  failures near zero while using much more of each engine's life.
* Then the sensitivity chart: savings shrink as model error grows - that is
  WHY model accuracy (Task 8/9) is a business KPI, not only a technical one.
* Always say: toy data, hypothetical costs, relative results.

RUN:  python 01_maintenance_policy_cost_simulator.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import pdm_business as pb
from toy_fleet import simulate_fleet

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)
RNG = np.random.default_rng(42)


def imperfect_rul_estimate(df, base_sd=2.0, rel_sd=0.15, bias=0.0, rng=RNG):
    """
    Stand-in for a trained model: true RUL + noise.
    sd = base_sd + rel_sd * true_RUL  -> errors shrink as failure approaches.
    bias > 0 makes the 'model' optimistic (late), bias < 0 pessimistic (early).
    The noise is correlated within an engine (a model is usually wrong in the
    same direction for several consecutive flights), which is more realistic
    and harsher than independent noise.
    """
    est = np.empty(len(df))
    for u, idx in df.groupby("unit").indices.items():
        rul = df["RUL"].values[idx]
        sd = base_sd + rel_sd * rul
        z = np.empty(len(idx))
        z[0] = rng.normal()
        for i in range(1, len(idx)):                     # AR(1) correlated errors
            z[i] = 0.7 * z[i - 1] + np.sqrt(1 - 0.7 ** 2) * rng.normal()
        est[idx] = np.maximum(rul + bias + sd * z, 0)
    return est


def run_once(train, test, ca, rel_sd=0.15, bias=0.0, rng=RNG):
    """Tune policies on training engines, judge them on test engines."""
    train_eol = pb.engine_lifetimes(train)
    T_safe = pb.safe_fixed_interval(train_eol, max_failure_rate=0.02)
    T_cost = pb.best_fixed_interval(train_eol, ca)
    tr, te = train.copy(), test.copy()
    tr["pred"] = imperfect_rul_estimate(tr, rel_sd=rel_sd, bias=bias, rng=rng)
    te["pred"] = imperfect_rul_estimate(te, rel_sd=rel_sd, bias=bias, rng=rng)
    trig = pb.best_trigger(tr, "pred", ca, max_failure_rate=0.02)
    res = pb.compare_policies(te, "pred", trig, T_safe, ca, cost_optimal_interval=T_cost)
    return res, T_safe, T_cost, trig


def main():
    ca = pb.CostAssumptions()
    fleet = simulate_fleet(n_units=120, seed=11)
    units = fleet["unit"].unique()
    train_units = set(RNG.choice(units, size=60, replace=False))
    train = fleet[fleet["unit"].isin(train_units)].copy()
    test = fleet[~fleet["unit"].isin(train_units)].copy()

    res, T_safe, T_cost, trig = run_once(train, test, ca)
    pd.set_option("display.width", 220)
    print("\nASSUMPTIONS (hypothetical scenario values)")
    print(pb.assumptions_table(ca).to_string(index=False))
    print(f"\nTuned on training engines: safety-first interval = {T_safe} flights, "
          f"cost-optimal interval = {T_cost} flights, predictive trigger = RUL <= {trig:g}")
    print("\nPOLICY COMPARISON on 60 held-out engines")
    print(res.round(2).to_string(index=False))
    res.round(3).to_csv(OUT / "01_policy_comparison.csv", index=False)
    pb.assumptions_table(ca).to_csv(OUT / "01_assumptions.csv", index=False)

    # --- figure 1: the trade-off -------------------------------------------
    short = ["Corrective", "Fixed\n(cost-optimal)", "Fixed\n(safety-first)", "Predictive", "Oracle"]
    colors = ["#c0392b", "#f5b041", "#e67e22", "#2471a3", "#7f8c8d"]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    axes[0].bar(short, res["failure_rate_%"], color=colors)
    axes[0].set_title("In-service failures (% of engines)")
    axes[1].bar(short, res["life_used_%"], color=colors)
    axes[1].set_ylim(50, 101)
    axes[1].set_title("Share of engine life actually used (%)")
    axes[2].bar(short, res["cost_per_cycle_kusd"], color=colors)
    axes[2].set_title("Maintenance cost per flight cycle (k USD, toy scale)")
    for ax in axes:
        ax.grid(axis="y", alpha=0.3)
    fig.suptitle("Toy fleet, hypothetical costs: the fixed-interval dilemma vs. predictive maintenance", fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT / "01_policy_comparison.png", dpi=150)
    plt.close(fig)

    # --- figure 2: sensitivity analysis (averaged over 5 repetitions) -------
    rows = []
    for rel_sd in [0.05, 0.10, 0.15, 0.25, 0.35, 0.50]:
        for prem in [0.20, 0.40, 0.60]:
            c = pb.CostAssumptions(unscheduled_premium=prem)
            savings, fails = [], []
            for rep in range(5):
                r, *_ = run_once(train, test, c, rel_sd=rel_sd, rng=np.random.default_rng(100 + rep))
                pr = r[r["policy"].str.startswith("3")].iloc[0]
                savings.append(-pr["cost_vs_safe_fixed_%"])
                fails.append(pr["failure_rate_%"])
            rows.append({"model_error_rel_sd": rel_sd, "unscheduled_premium": prem,
                         "saving_vs_safe_fixed_%": float(np.mean(savings)),
                         "predictive_failure_rate_%": float(np.mean(fails))})
    sens = pd.DataFrame(rows)
    sens.round(2).to_csv(OUT / "01_sensitivity.csv", index=False)
    print("\nSENSITIVITY: cost saving of predictive vs safety-first fixed interval (%, mean of 5 runs)")
    print(sens.pivot(index="model_error_rel_sd", columns="unscheduled_premium",
                     values="saving_vs_safe_fixed_%").round(1).to_string())
    print("\nSENSITIVITY: predictive in-service failure rate on test engines (%, mean of 5 runs)")
    print(sens.pivot(index="model_error_rel_sd", columns="unscheduled_premium",
                     values="predictive_failure_rate_%").round(1).to_string())

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
    for prem, g in sens.groupby("unscheduled_premium"):
        axes[0].plot(g["model_error_rel_sd"] * 100, g["saving_vs_safe_fixed_%"], marker="o",
                     label=f"unscheduled premium {int(prem * 100)}%")
        axes[1].plot(g["model_error_rel_sd"] * 100, g["predictive_failure_rate_%"], marker="o",
                     label=f"unscheduled premium {int(prem * 100)}%")
    axes[0].axhline(0, color="black", lw=0.8)
    axes[0].set_ylabel("Cost saving vs safety-first fixed interval (%)")
    axes[0].set_title("Savings shrink as RUL error grows")
    axes[1].set_ylabel("In-service failures with predictive policy (%)")
    axes[1].set_title("...and safety margins need to widen")
    for ax in axes:
        ax.set_xlabel("Model error (relative spread, % of true RUL)")
        ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.suptitle("Why model accuracy is a BUSINESS KPI (toy fleet, hypothetical costs)")
    fig.tight_layout()
    fig.savefig(OUT / "01_sensitivity.png", dpi=150)
    plt.close(fig)
    print(f"\nSaved figures and tables to {OUT}")


if __name__ == "__main__":
    main()
