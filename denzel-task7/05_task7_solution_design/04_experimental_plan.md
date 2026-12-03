# Task 7.4 — Experimental plan for model comparison and validation

> Denzel's design draft, 26 November. The [integrated design](../../docs/09-task7-solution-design.md) records the current choices for Tasks 8 and 9.

> **Why this file exists:** Task 7 deliverable **"Experimental plan"** — *plan experiments for model comparison and validation.* It turns into the Task 8 implementation checklist and the Task 9 enhancement log.
>
> **Supports:** Task 7, Task 8 (validation setup, baseline first), Task 9 (enhancement log / experiment tables).

---

## 1. Validation strategy

| Layer | Data | Used for | Rule |
|---|---|---|---|
| **Training** | 574 flights, 6 conservative engine groups | Fitting models | Preprocessing fitted here only |
| **Engine-grouped cross-validation** | Training (+ validation) development engines, one fold per engine group | Hyperparameters, robustness, trigger tuning | Refit preprocessing inside every fold (Task 4 note); no engine in two folds |
| **Fixed validation** | 343 flights, engines 5, 6, 18 (fixed by policy) | Model and trigger selection | Never used for fitting the final compared models |
| **Test** | 543 flights, provided test engines | **Final scoring, once** | No decisions taken after looking at it |
| **Quarantine** | 82 flights, DS02 unit 10 | Nothing | Excluded everywhere |

Why both CV and a fixed validation set? With only four validation histories, a single split is fragile. Grouped CV gives a spread across engines; the fixed set gives a clean hold-out.

## 2. Experiments

| ID | Question | Variants | Main metrics | Expected / hypothesis | Task |
|---|---|---|---|---|---|
| **E0** | What is the floor? | Mean-RUL baseline; age-based baseline | MAE, RMSE, NASA, business cost | Age-based clearly beats mean; it equals "fixed-schedule thinking" | 8 |
| **E1** | Does a transparent model beat the baselines? | Ridge, α ∈ {0.1, 1, 10, 100} | same | Beats both baselines (S1, S2) | 8 |
| **E2** | Does non-linearity help? | Random Forest: trees {200, 500}, min_samples_leaf {1, 3, 5}, max_features {0.3, 0.5, 1.0} | same + feature importance | Lower RMSE / NASA than Ridge (toy: ~20 %) | 8 |
| **E3** | Does boosting help further? | HistGradientBoosting: learning rate {0.03, 0.1}, max_leaf_nodes {15, 31}, max_iter {200, 500} | same | Similar to or slightly better than RF | 9 |
| **E4** | Does capping the RUL target help? | No cap vs cap ∈ {50, 65, 80} for best of E1–E3 | **Critical-zone MAE**, late rate, business cost (not overall RMSE) | Better near end of life, worse far from it (toy: fewer failures, higher overall RMSE) | 9 |
| **E5** | Which feature set? | 20-column baseline set vs 50 inputs; ± history features; ± physical ratios | RMSE, NASA | Extra features help only if validated (toy: history added little) | 9 |
| **E6** | Can we build caution into the model? | Gradient boosting quantile q ∈ {0.2, 0.3, 0.4} | Late rate, failures, cost | Fewer late predictions at small accuracy cost (toy: late rate 59 % → 37 %) | 9 |
| **E7** | Which decision trigger? | τ from lead time to lead time + 30, per model | Failures, wasted life, cost per flight | A cost minimum exists under the safety constraint | 8–9 |
| **E8** | Does performance hold across routes? | Errors split by flight class and by subset (DS01 / DS02) | MAE / late rate per group | Long-haul engines harder near end of life | 9 |
| **E10** *(added in Task 9)* | Does predicting total lifetime and subtracting age beat predicting RUL directly? | Lifetime Ridge, α ∈ {10, 100}, 20-column set | CV NASA / RMSE, validation NASA, late rate, cost | Keeps the age logic exact and lets sensors shift lifetime; result: α = 100 chosen, frozen as enhancement | 9 |
| **E9** | Is the result stable? | 5 random seeds for RF / boosting | Std of RMSE, NASA | Small variation; report mean ± std | 9 |

> **Addendum (3 Dec 2026):** E10 was not in the 26 November plan. It was added during Task 9 and run as `lifetime_ridge_a10` and `lifetime_ridge_a100` in the [experiment log](../../reports/results/task9/experiment-log.csv). Definition and results: [model selection §3.5](01_model_selection.md#35-lifetime-ridge--the-age-baseline-corrected-by-sensors-added-in-task-9).

**Order of work:** E0 → E1 → E2 → E7 (Task 8 deliverable) → E3–E6, E8, E9 (Task 9 enhancement) → final test scoring of the selected model + baselines.

### Planned vs actually run (consistency check, 3 Dec 2026)

The grids above were the 26 November plan. The integrated design kept the search smaller. What was run is in the [experiment log](../../reports/results/task9/experiment-log.csv):

| ID | Status | What was actually run |
|---|---|---|
| E0 | ✔ Run | Constant RUL and age baseline (Task 8) |
| E1 | ◐ Changed | Task 8 used ordinary linear regression; Ridge only α ∈ {1, 10} in Task 9 |
| E2 | ◐ Changed | One random-forest setting (200 trees, leaf 3, feature fraction 0.5, seed 0); no grid |
| E3 | ◐ Changed | One boosting setting (120 iterations, 15 leaves, learning rate 0.05, min leaf 12) |
| E4 | ✘ Not run | All models trained and scored on uncapped RUL |
| E5 | ◐ Partly | 20-column vs 50-column set for random forest only (`forest_50`) |
| E6 | ◐ Partly | One quantile, q = 0.3 |
| E7 | ✔ Run | Trigger sweep 5–45 cycles on validation, 5-cycle lead time |
| E8 | ✔ Run | Errors by history, DS01/DS02 and flight class on test |
| E9 | ✘ Not run | Single seed (0) |
| E10 | ✔ Added and run | Lifetime Ridge α ∈ {10, 100}; α = 100 frozen |

E4 (capping), E9 (seed stability) and the wider grids remain open for a future cycle.

## 3. Hyperparameter search rules

* Small, pre-declared grids (above) — no open-ended search on few engines.
* Selection on grouped-CV mean NASA score, with RMSE as tie-break; record all runs.
* Fixed `random_state` for reproducibility.

## 4. Experiment log template (copy into Task 9 enhancement log)

| Run | Date | Exp | Model & settings | Features | Cap | CV RMSE (mean ± sd) | CV NASA | Valid RMSE | Valid late % | Trigger τ | Valid failures | Cost vs safe fixed | Kept? | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 001 | | E0 | Mean baseline | — | — | | | | | | | | ✔ | floor |
| 002 | | E0 | Age baseline | cycle | — | | | | | | | | ✔ | schedule thinking |
| 003 | | E1 | Ridge α=1 | 50 | — | | | | | | | | | |

## 5. Risks and mitigations

| Risk | Effect | Mitigation |
|---|---|---|
| Few engines → noisy validation | Wrong model or trigger chosen | Grouped CV + fixed validation; report spread; prefer simpler model on ties |
| Triggers don't generalise (seen in toy test: 2–4 of 30 engines failed despite ≤ 2 % on validation) | In-service failures in practice | Extra margin; cautious quantile model; per-engine review |
| Test exposure in Task 3 | Optimistic final scores | Documented; no choices after test scoring |
| Simulation gap | Results don't transfer to real engines | Report relative results; state limitations |
| Over-reliance on RMSE | Dangerous model chosen | Selection rule puts safety and NASA score first |

## 6. Definition of done for Task 8

*Ticked in the 3 Dec consistency check against [the Task 8 report](../../docs/10-task8-implementation.md).*

- [x] Baselines E0 trained, saved, documented
- [x] ~~Ridge~~ Linear regression and Random Forest trained with documented settings
- [x] Validation setup implemented (grouped CV + fixed validation)
- [x] Metrics and decision simulation applied — reimplemented in `src/rul_evaluation.py` and `scripts/run_task8_task9.py`, with the same cost model as `pdm_business.py`
- [x] Results table saved under `reports/results/task8/`; per-engine tables under `reports/results/task9/`
- [x] One command reproduces everything (`python scripts/run_task8_task9.py develop`)
