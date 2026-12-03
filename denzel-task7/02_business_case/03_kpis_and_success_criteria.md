# 3 · KPIs and success criteria — how we will know the project worked

> **Why this file exists:** Task 1 requires "Success criteria & KPIs", Task 2 requires "KPIs for evaluating success", and Task 7 requires an "evaluation metrics definition". This file defines them once, in two layers — **model KPIs** (is the prediction good?) and **business KPIs** (does it lead to better decisions?) — and proposes measurable targets.
>
> **Supports:** Task 1, Task 2, Task 7, Task 9. Code: [`../06_code/rul_metrics.py`](../06_code/rul_metrics.py) and [`../06_code/pdm_business.py`](../06_code/pdm_business.py).

---

## 1. Why two layers?

A model can look accurate and still be dangerous. Script 02 shows three models with the **same RMSE** where one lets 68 % of engines fail. So we judge every model on:

1. **Model KPIs** — accuracy and *direction* of error, in flight cycles.
2. **Business KPIs** — what happens when a planner follows the model with a fixed decision rule.

**Sign convention:** error = predicted RUL − true RUL. Positive = **late** (dangerous). Negative = **early** (wasteful).

## 2. Model KPIs

| KPI | Formula (plain words) | Why we use it | Unit | Primary? |
|---|---|---|---|---|
| **MAE** | average of \|error\| | "On average we are off by X flights" — easiest to explain | flights | ✔ |
| **RMSE** | √(average of error²) | Punishes big misses; standard in RUL literature, comparable with papers | flights | ✔ |
| **NASA score** | per prediction: e^(error/10) − 1 if late, e^(−error/13) − 1 if early; averaged | Asymmetric — penalises late predictions more, matching the business risk [Saxena et al., 2008; Arias Chao et al., 2021] | none, lower = better | ✔ |
| **PHM21 score** | 0.5·RMSE + 0.5·NASA score | Official metric of the PHM Society 2021 N-CMAPSS challenge → benchmark context | none | — |
| **Late-prediction rate** | share of predictions with error > 0 | Directly readable safety indicator | % | ✔ |
| **Bias** | average error | Tells if a model is systematically optimistic or cautious | flights | — |
| **Critical-zone MAE / late rate** | the same metrics only where true RUL ≤ 20 flights | Decisions are made near end of life; early-life accuracy matters less | flights / % | ✔ |
| **α-band accuracy** | share of predictions within ±20 % of true RUL (min ±5 flights) | Simplified α-λ prognostic metric [Saxena et al., 2008b] | % | — |
| **Per-engine and per-flight-class errors** | the metrics above, grouped | With few engines, an average can hide one bad engine; flight profile changes wear (N-CMAPSS §3.4.3) | flights | ✔ (reporting rule) |

## 3. Business KPIs (computed by simulating the decision rule)

| KPI | Definition | Direction | Lever |
|---|---|---|---|
| **In-service failure rate** | % of engines that reach end of life before the planned removal | ↓ (hard constraint) | Avoid unscheduled removals |
| **Mean wasted life** | flights of remaining life thrown away at removal | ↓ | Recover engine life |
| **Life used** | flights actually flown ÷ total possible flights | ↑ | Recover engine life |
| **Cost per flight cycle** | total maintenance cost ÷ flights flown (scenario costs) | ↓ | All |
| **Cost vs safety-first fixed interval** | % change compared with the realistic no-model benchmark | ↓ (negative = saving) | All |
| **Planning lead time** | flights between the alert and true end of life | ≥ lead time + buffer | Shop / spare planning |

## 4. Proposed success criteria (to be agreed in the team)

| # | Criterion | Target | Measured on | Rationale |
|---|---|---|---|---|
| S1 | Beat the naive baseline | RMSE ≥ 40 % lower than mean-RUL baseline | Validation, then test once | Proves the model learned something |
| S2 | Beat the "schedule thinking" baseline | RMSE and NASA score lower than the age-based baseline | Validation, then test | Proves sensor data adds value beyond counting flights |
| S3 | Safety | 0 in-service failures among validation engines with the chosen trigger; late rate in critical zone ≤ 30 % | Validation | Late is the expensive error |
| S4 | Economic | Cost per flight lower than the safety-first fixed interval in the scenario model | Test (once) | Business value |
| S5 | Robustness | No engine with critical-zone MAE > 2× the average; errors reported per flight class | Test | Few engines → check the worst case |
| S6 | Reproducibility | Every result regenerated from versioned data + code in one command | Repository | Course requirement; trust |

> **Status after Task 9 (consistency check, 3 Dec 2026).** S1–S6 were never formally agreed with the lecturer, but they were checked against the frozen Task 9 results. Lifetime Ridge (selected): S1, S3, S6 met; S2 partly met (test only); S4 and S5 not met. Linear regression: S1, S4, S5, S6 met; S3 partly met; S2 not met. [Full table](../../docs/14-task9-business-impact.md#4-where-we-stand-against-the-business-case)

**Why these numbers?** S1/S2 follow the course logic "train baseline models first" (Task 8). S3 reflects aviation's safety-first culture. The script 01 sensitivity analysis shows that savings vanish beyond ~30 % relative error, so S1–S3 together keep us in the region where the model pays off.

## 5. How the KPIs connect (the story for the slide)

```
 MAE / RMSE  ──►  "how far off?"         ┐
 NASA score / late rate ──► "in which direction?"  ├──►  decision rule  ──►  failures · wasted life · cost per flight
 per-engine / per-class ──► "for whom?"  ┘                  (safety first, then cost)
```

## 6. Pitfalls we avoid

* **Comparing NASA scores across different test sets.** The summed version grows with the number of samples; we report the mean and only compare models on the same set.
* **Tuning on test data.** Triggers and hyperparameters are chosen on validation (or engine-grouped cross-validation); the test set is used once.
* **Judging a capped model on capped targets.** If we cap RUL during training (e.g. 65 flights), we still score against the true RUL.
* **Hiding the bad engine.** Per-engine tables are part of every report.

---
Sources: Saxena, Goebel, Simon & Eklund (2008); Saxena et al. (2008b) prognostic metrics; Arias Chao et al. (2021); PHM Society 2021 Data Challenge; Spiegel et al. (2018) cost-sensitive model selection. See [`../references.md`](../references.md).
