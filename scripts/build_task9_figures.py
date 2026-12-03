"""Plot the locked GR05 development and held-out comparisons."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    "mean_rul": "Mean RUL", "age_based": "Age baseline",
    "linear_20": "Linear", "forest_20": "Random forest",
    "ridge_20_a1": "Ridge", "ridge_20_a10": "Ridge",
    "forest_50": "Expanded forest", "boost_20": "Boosting",
    "boost_q30_20": "Quantile boosting", "lifetime_ridge_a10": "Lifetime Ridge",
    "lifetime_ridge_a100": "Lifetime Ridge",
}
COLORS = ("#617f98", "#386757", "#c3441f", "#9d793c", "#745383")


def save(fig, path):
    fig.savefig(path, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def performance_chart(metrics, models, path):
    labels = [LABELS.get(model, model) for model in models]
    x = np.arange(len(models))
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4))
    fig.suptitle("GR05 · Generalization across engine groups", x=0.075, ha="left",
                 fontsize=16, fontweight="bold")
    for ax, metric, ylabel in zip(axes, ("rmse_cycles", "nasa_score_mean"),
                                 ("RMSE (flight cycles)", "Mean NASA score")):
        wide = metrics.pivot(index="model", columns="split", values=metric).loc[models]
        for offset, (split, title, color) in enumerate(zip(
            ("train", "validation", "test"), ("Training", "Fixed validation", "Supplied test"), COLORS
        )):
            ax.bar(x + (offset - 1) * 0.24, wide[split], 0.22, label=title, color=color)
        ax.set_xticks(x, labels, rotation=22, ha="right")
        ax.set(ylabel=ylabel)
        ax.grid(axis="y", alpha=0.22)
        ax.set_axisbelow(True)
    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, legend_labels, frameon=False, ncols=3, fontsize=9,
               loc="upper right", bbox_to_anchor=(0.98, 0.99))
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    save(fig, path)


def engine_chart(errors, models, path):
    histories = errors.loc[errors.dimension.eq("engine_id")]
    fig, axes = plt.subplots(1, 2, figsize=(11.7, 4.65))
    fig.suptitle("GR05 · Error by supplied test history", x=0.075, ha="left",
                 fontsize=16, fontweight="bold")
    for ax, metric, xlabel in zip(
        axes, ("rmse_cycles", "bias_cycles"),
        ("RMSE (flight cycles)", "Signed bias (cycles, positive means optimistic)"),
    ):
        wide = histories.pivot(index="segment", columns="model", values=metric)
        wide = wide.reindex(sorted(wide.index, key=engine_order))
        y = np.arange(len(wide))
        for index, name in enumerate(models):
            ax.barh(y + (index - 1) * 0.21, wide[name], 0.19,
                    label=LABELS.get(name, name), color=COLORS[index])
        ax.set_yticks(y, wide.index)
        ax.set(xlabel=xlabel)
        ax.invert_yaxis()
        ax.axvline(0, linewidth=0.7, color="#1e2926")
        ax.grid(axis="x", alpha=0.22)
        ax.set_axisbelow(True)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncols=len(models), frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 0.94))
    save(fig, path)


def engine_order(name):
    dataset, unit = name.split(":")
    return dataset, int(unit)


def trajectory_chart(predictions, enhanced, path):
    engines = sorted(predictions.engine_id.unique(), key=engine_order)
    fig, axes = plt.subplots(2, 4, figsize=(12, 5.5), sharey=True)
    fig.suptitle("GR05 · RUL over completed flights on the supplied test set",
                 x=0.075, ha="left", fontsize=15, fontweight="bold")
    for engine, ax in zip(engines, axes.flat):
        group = predictions.loc[predictions.engine_id.eq(engine)]
        observed = group.loc[group.model.eq("age_based")].sort_values("cycle")
        ax.plot(observed.cycle, observed.RUL, color="#1e2926", label="Observed")
        for model, color in zip(("age_based", enhanced), (COLORS[0], COLORS[2])):
            subset = group.loc[group.model.eq(model)].sort_values("cycle")
            ax.plot(subset.cycle, subset.predicted_RUL, color=color,
                    label=LABELS.get(model, model))
        ax.set_title(engine, loc="left")
        ax.grid(alpha=0.18)
    for ax in list(axes.flat)[len(engines):]:
        ax.set_visible(False)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc="lower center", ncols=3)
    fig.supylabel("Remaining flight cycles")
    fig.supxlabel("Completed flight cycle", y=0.10)
    fig.tight_layout(rect=(0, 0.09, 1, 0.95))
    save(fig, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=ROOT)
    root = parser.parse_args().output_root
    folder = root / "reports/results/task9"
    lock = json.loads((folder / "selection.json").read_text())
    output = root / "reports/figures/task9"
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
        "text.color": "#1e2926", "svg.hashsalt": "gr05-task9",
    })
    development = pd.read_csv(folder / "development-metrics.csv")
    test = pd.read_csv(folder / "test-metrics.csv")
    models = lock["test_models"]
    enhanced = lock["selection"]["best_enhancement"]
    performance_chart(pd.concat([development, test]), models, output / "model-comparison.svg")
    engine_chart(pd.read_csv(folder / "test-error-breakdown.csv"),
                 ["age_based", lock["selection"]["best_initial_regressor"], enhanced],
                 output / "test-history-errors.svg")
    trajectory_chart(pd.read_csv(folder / "test-predictions.csv"), enhanced, output / "test-trajectories.svg")
    print(f"Wrote three evaluation figures to {output}")


if __name__ == "__main__":
    main()
