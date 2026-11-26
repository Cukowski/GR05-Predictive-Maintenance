"""
02_why_rmse_is_not_enough.py
============================

BUSINESS QUESTION THIS SCRIPT ANSWERS
-------------------------------------
"Why do our KPIs include NASA's asymmetric score and a late-prediction rate,
instead of just RMSE?"  (Task 2 KPIs, Task 7 evaluation metrics)

WHAT IT DOES
------------
Builds three imaginary RUL models whose RMSE is (almost) IDENTICAL:
  A  'optimistic'  - tends to predict MORE flights left than reality (late)
  B  'cautious'    - tends to predict FEWER flights left than reality (early)
  C  'unbiased'    - no tendency, just random scatter
Then it:
  1. prints every KPI from rul_metrics.full_report(), and
  2. hands each model to the SAME maintenance planner rule
     (remove when predicted RUL <= 10 flights) and counts failures and
     wasted life with pdm_business.predictive_policy().

THE MESSAGE FOR THE SLIDE
-------------------------
"RMSE says these three models are equally good. The business says they are
not: the optimistic model lets engines fail. NASA's score and the late rate
detect this; RMSE cannot. That is why we select models on asymmetric and
business KPIs, not on RMSE alone."

RUN:  python 02_why_rmse_is_not_enough.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import pdm_business as pb
import rul_metrics as rm
from toy_fleet import simulate_fleet

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)


def main():
    rng = np.random.default_rng(3)
    df = simulate_fleet(n_units=60, seed=21)
    y = df["RUL"].values.astype(float)

    bias, sd = 6.0, 3.0
    models = {
        "A optimistic (late)": y + bias + rng.normal(0, sd, len(y)),
        "B cautious (early)": y - bias + rng.normal(0, sd, len(y)),
        "C unbiased": y + rng.normal(0, np.sqrt(bias ** 2 + sd ** 2), len(y)),
    }

    ca = pb.CostAssumptions()
    trigger = ca.lead_time_cycles + 5      # one planner rule for everyone: RUL <= 10
    kpi_rows, biz_rows = [], []
    for name, pred in models.items():
        pred = np.maximum(pred, 0)
        df[name] = pred
        rep = rm.full_report(y, pred)
        rep["model"] = name
        kpi_rows.append(rep)
        b = pb.predictive_policy(df, name, trigger, ca, label=name)
        biz_rows.append(b)

    kpi = pd.DataFrame(kpi_rows).set_index("model")
    biz = pd.DataFrame(biz_rows).set_index("policy")[
        ["failures_in_service", "failure_rate_%", "mean_wasted_life_cycles", "life_used_%", "cost_per_cycle_kusd"]]
    pd.set_option("display.width", 220)
    print("\nMODEL-LEVEL KPIs (note: RMSE is ~ the same for all three)")
    print(kpi.round(2).T.to_string())
    print(f"\nBUSINESS OUTCOME with the same planner rule (remove when predicted RUL <= {trigger})")
    print(biz.round(2).to_string())
    kpi.round(3).to_csv(OUT / "02_kpis_same_rmse.csv")
    biz.round(3).to_csv(OUT / "02_business_same_rmse.csv")

    # --- figure -------------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    names = ["A optimistic\n(late)", "B cautious\n(early)", "C unbiased"]
    col = ["#c0392b", "#27ae60", "#2471a3"]
    axes[0].bar(names, kpi["RMSE_cycles"], color=col)
    axes[0].set_title("RMSE (cycles): looks identical")
    axes[1].bar(names, kpi["NASA_score_mean"], color=col)
    axes[1].set_title("NASA asymmetric score: penalises late")
    axes[2].bar(names, biz["failure_rate_%"], color=col)
    axes[2].set_title("Engines failing in service (%)")
    for ax in axes:
        ax.grid(axis="y", alpha=0.3)
    fig.suptitle("Same RMSE, different business outcome (toy data)", fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT / "02_same_rmse_different_outcome.png", dpi=150)
    plt.close(fig)
    print(f"\nSaved to {OUT}")


if __name__ == "__main__":
    main()
