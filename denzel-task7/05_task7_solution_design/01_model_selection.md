# Task 7.1 — Model selection: algorithms considered, chosen, and why

> Denzel's design draft, 26 November. The [integrated design](../../docs/09-task7-solution-design.md) records the current choices for Tasks 8 and 9.

> **Why this file exists:** Task 7 requires us to *compare suitable ML algorithms for the business case, select the final modelling approach and justify the choice.* Deliverable: **"Model selection (algorithms considered & chosen)"**. This file explains each candidate in plain language and ties every choice to the business problem and to what we learned about the data.
>
> **Status note (Denzel, 26 Nov 2026):** consistent with `docs/01-project-definition.md` (constant RUL references, then linear regression and random forest with development-engine validation) and the milestone deck (slide 34 linear regression — Selçuk; slide 36 random forest — Denzel). Gradient boosting is added only as a Task 9 enhancement candidate.
>
> **Addendum (3 Dec 2026, after Task 9):** Lifetime Ridge was not in this 26 November draft. It was added to the integrated design ([`docs/09`](../../docs/09-task7-solution-design.md)) as a Task 9 enhancement candidate and became the frozen enhanced model. Its definition and results are recorded below in §2 and §3.5 so the design and the final selection can be traced; the rest of the draft is unchanged.
>
> **Evidence:** [`../06_code/05_task7_model_comparison.py`](../06_code/05_task7_model_comparison.py) runs all candidates on the toy fleet or on our real Task 4 data.

---

## 1. What kind of problem is this?

| Question | Answer for our project | Implication |
|---|---|---|
| What do we predict? | A **number** — flights remaining (RUL) | **Regression** (not classification) |
| Do we have labels? | Yes — simulated engines were flown to failure | **Supervised learning** |
| What does one input row look like? | One completed flight, 50 numeric features (Task 4) | **Tabular data** → classical ML models fit well |
| How much data? | 1,542 flights, but only **19 engine histories**; training = 6 conservative groups | **Small data** in terms of independent engines → prefer data-efficient, regularised models |
| Shape of the relationship? | Sensors = **non-linear** F(flight conditions, wear) | Need at least one model that captures non-linearity and interactions |
| Cost of errors? | **Asymmetric** — late much worse than early | Prefer models that can be made cautious (quantile loss) or calibrated with a safety buffer |
| Who must trust it? | Maintenance planners, finance, safety | **Interpretability** matters |

## 2. Candidates considered

| Candidate | How it works (one line) | Non-linear? | Interpretable? | Data needs | Can be made cautious? | Verdict |
|---|---|---|---|---|---|---|
| **Mean-RUL baseline** | Always predicts the training average | — | ✔✔ | none | — | **Chosen** (floor) |
| **Age-based baseline** | Average life minus flights already flown — uses no sensors | — | ✔✔ | none | via buffer | **Chosen** (= "fixed-schedule thinking") |
| **Ridge (linear) regression** | Weighted sum of features with a penalty against extreme weights | ✘ | ✔✔ | low | via buffer | **Chosen** — transparent reference *(implemented as ordinary linear regression in Task 8; Ridge α = 1, 10 tested in Task 9 — see note in §3.1)* |
| **Random Forest** | Average of many decision trees, each trained on a random sample of flights and features | ✔ | ✔ (feature importance) | low–medium | via buffer; spread of trees | **Chosen** — main non-linear model |
| **Lifetime Ridge** *(added in Task 9, see addendum)* | Ridge predicts the engine's total lifetime from the flight features; RUL = predicted lifetime − flights already flown | ✘ | ✔✔ | low | via buffer | **Frozen Task 9 enhancement** (selected 3 Dec) |
| **Gradient boosting** (HistGradientBoosting) | Trees added one after another, each correcting the previous errors | ✔✔ | ✔ (importance) | medium | ✔ **quantile loss** | **Chosen as Task 9 enhancement** |
| Support vector regression | Fits a tube around the data using kernels | ✔ | ✘ | medium; slow on large data | ✘ | Not chosen — little gain over RF, hard to explain |
| k-nearest neighbours / similarity-based RUL | Find past engines with similar histories | ✔ | ✔ | needs many past engines | ✘ | Not chosen — too few engines to compare with |
| LSTM / 1-D CNN (deep learning) | Neural networks reading the raw sequence of sensor readings | ✔✔ | ✘ | **high** (many trajectories) | ✔ | Not chosen now — state of the art in literature, but our 6 training groups and flight-level table do not justify it; future work |
| Physics-informed / hybrid models | Combine the engine model with ML | ✔✔ | ✔ | needs physical model | ✔ | Out of scope; mentioned as outlook |

## 3. Why each chosen model is recommended — in business terms

### 3.0 Two baselines — "is ML worth paying for?"
* **Mean-RUL baseline** answers: *does the model learn anything at all?*
* **Age-based baseline** is the important one: it is exactly how a **fixed-interval planner** thinks ("an engine lives about N flights; this one has flown n"). If a model cannot beat it, **sensor data adds no business value**. Task 8 explicitly asks to train baseline models first.

### 3.1 Ridge regression — "the explainable reference"
* **How:** each feature gets a weight; the prediction is the weighted sum. The ridge penalty keeps weights small and stable when features are correlated (many of our sensors are).
* **Business fit:** a planner or auditor can read *"each +1 K in mean T48 lowers predicted RUL by x flights"*. It is the benchmark for whether added complexity is justified.
* **Limit:** cannot represent the non-linear engine response or the interaction between thrust and wear (toy demo: ~20 % higher RMSE than Random Forest).
* **What was implemented (3 Dec note):** to match the milestone deck, Task 8 used **ordinary linear regression with an intercept** (Selçuk), not Ridge. Ridge (α = 1 and 10) was tested only as a Task 9 enhancement. On real N-CMAPSS data the toy ranking reversed: linear regression generalised better than random forest (validation RMSE 13.60 vs 17.01; test 12.46 vs 14.64). [Task 8 results](../../docs/10-task8-implementation.md#3-assess-initial-training-and-validation-performance)

### 3.2 Random Forest — "the main recommendation for our data" (suggested: Denzel's algorithm)
* **How:** grows hundreds of decision trees ("if T48 > … and altitude < … then …"), each on a random sample of flights and features, and averages their predictions [Breiman, 2001].
* **Why it fits our data:**
  1. **Non-linear engine model** → trees capture curved relationships and interactions automatically (e.g. a temperature rise means more wear at low thrust than at high thrust).
  2. **Small data** → bagging reduces variance; works well without heavy tuning.
  3. **Robust** to correlated features, outliers and different units.
  4. **Explainable enough** → feature importance shows which sensors drive the estimate (useful for engineers' trust).
  5. **Spread across trees** → a rough measure of uncertainty that can enlarge the safety buffer for uncertain engines.
* **Business fit:** in our toy comparison, RF reached the lowest test RMSE (≈ 5.1 vs 7.7 flights for the age baseline) and ≈ 12 % lower cost per flight than a safety-first schedule.
* **Limits:** cannot predict beyond the RUL range seen in training; piecewise-constant predictions; must be validated by engine groups because it can memorise engine-specific patterns.
* **What happened (3 Dec note):** this limit materialised. Training RMSE was 7.97 but fixed-validation RMSE 17.01 — the largest train-to-validation gap of the four Task 8 models — and its frozen booking rule failed on 4 of 7 test engines. The toy-fleet advantage did not carry over to the real data.

### 3.3 Gradient boosting with a cautious quantile — "the enhancement candidate" (Task 9)
* **How:** builds trees sequentially, each fixing the remaining errors [Friedman, 2001]. With **quantile loss (q = 0.3)** it predicts a value the true RUL exceeds about 70 % of the time — a deliberately careful estimate.
* **Business fit:** builds the **asymmetric cost** directly into the model instead of only adding a buffer afterwards. Toy result: late-prediction rate fell from ~59 % (RF) to **~37 %**, with two simulated failures on toy test versus four for RF and one for Ridge, and the lowest scenario cost per flight.
* **Limits:** more hyperparameters; quantile must be chosen on validation, not test.
* **What happened (3 Dec note):** run in Task 9 as `boost_20` and `boost_q30_20` (q = 0.3). The quantile version cut the validation late rate from 37.9 % to 21.3 %, but its RMSE rose to 20.57 and it was not frozen. [Validation analysis](../../docs/11-task9-validation-analysis.md)

### 3.4 Suggested split for "one algorithm per student" (Task 6)
| Student | Algorithm | Story |
|---|---|---|
| Selçuk | Ridge regression (+ baselines) — delivered as ordinary linear regression | Transparency, benchmark |
| Denzel | Random Forest | Non-linearity, flight-profile interactions |
| Joint (Task 9) | Gradient boosting, quantile | Asymmetric business cost |
| Joint (Task 9, added 3 Dec) | Lifetime Ridge | Frozen enhancement; see §3.5 |
The delivered milestone deck presents linear regression and random forest on slides 7 and 12.

### 3.5 Lifetime Ridge — "the age baseline, corrected by sensors" (added in Task 9)

*Addendum, 3 December 2026. Not part of the 26 November draft; recorded here because it became the frozen Task 9 enhancement.*

* **Definition.** Lifetime Ridge predicts an engine's **total lifetime** from the completed-flight features with a Ridge model, then subtracts the cycles already flown: RUL̂ = max(0, L̂(x) − c). Here *x* are the completed-flight features (the same 20-column starting set as the Task 8 regressors), *c* is the completed cycle number and *L̂* is the estimated total lifetime in flight cycles.
* **How it is trained.** For every training flight the target is rebuilt as lifetime = cycle + true RUL. This uses labels **only for the training target**, never as an input. Preprocessing (median imputation, scaling, one-hot encoding) and Ridge are fitted together on training data only. Ridge's penalty α keeps the weights small when sensors are correlated [Hoerl & Kennard, 1970].
* **Why it makes sense.** Plain RUL regression has to learn the countdown from the features. Lifetime Ridge handles the countdown exactly (by subtracting *c*) and asks the sensors a simpler question: *is this engine heading for a shorter or longer life than average?* It is the **age baseline plus a sensor-based correction**: with a very large α the weights shrink to zero, the intercept becomes the flight-weighted mean training lifetime (84.67 cycles), and the model reduces to the age baseline.
* **Settings tried.** α = 10 and α = 100 on the 20-column set, compared with grouped cross-validation on the six training engine groups. α = 100 won (CV NASA 1.25, RMSE 9.33 cycles). [Experiment log](../../reports/results/task9/experiment-log.csv)
* **Results.**

  | Split | MAE | RMSE | Mean NASA | Late rate | Signed bias |
  |---|---:|---:|---:|---:|---:|
  | Fixed validation (343 flights) | 7.92 | 10.11 | 1.11 | 12.0 % | −7.35 |
  | Held-out test (543 flights) | 8.95 | **10.56** (lowest of five) | **1.87** (lowest) | 81.6 % | +7.91 |

  On validation it was the best sensor model but did not beat the age baseline (8.38 / 1.07), so it failed criterion S2 there. On test it had the lowest RMSE and NASA score, but its errors flipped from cautious to optimistic. With its frozen 5-cycle trigger it missed or alerted too late on **5 of 7** test engines and cost 3.0 % more per flight than the fixed schedule. [Validation](../../docs/11-task9-validation-analysis.md) · [Test](../../docs/12-task9-test-evaluation.md) · [Business impact](../../docs/14-task9-business-impact.md)
* **Limits.** A linear lifetime model assumes the sensors shift lifetime additively. It inherits the age baseline's dependence on the training lifetimes, and with only six training groups the estimated lifetime shifted badly for short-flight (class 1) engines, which fixed validation did not contain (+12.0 cycles bias on class 1 test flights).
* **Business lesson.** It confirms §5 below and the Task 2 KPI design: the lowest overall error did not give the best booking decision. A cautious lower-quantile lifetime estimate is the natural next experiment.

## 4. Design decisions that apply to all models

| Decision | Choice | Reason |
|---|---|---|
| Target | RUL in flights; experiment with a **cap** (e.g. 65 flights, common for N-CMAPSS) | Early-life RUL is unreadable from sensors — healthy engines look alike; capping reduces noise. Scores always use the true RUL. |
| Inputs | Task 4's 50 inputs (and the 20-column simpler set as comparison) | Already leakage-checked; flight conditions included |
| Excluded | θ, X_v, unit ID, cycle-as-identity, flight class (diagnostics only), RUL | Unavailable in reality or leakage |
| Preprocessing | Inside a pipeline, fitted on training folds only | No leakage through scaling |
| Output | RUL estimate (+ uncertainty where available) → decision rule | The business value is in the decision |

## 5. Selection rule — how the final model will be picked (Task 9)

1. **Safety gate:** with its trigger tuned on validation, zero in-service failures among validation engines; critical-zone late rate ≤ 30 %.
2. **Accuracy:** lowest validation NASA score, then RMSE / MAE; must beat both baselines (S1, S2).
3. **Business:** lowest cost per flight in the scenario model.
4. **Tie-break:** the simpler, more explainable model.
5. Test set scored **once** for the chosen model and the baselines.

**What happened in Task 9 (addendum, 3 Dec).** The team froze Lifetime Ridge as the enhancement because it had the best validation NASA score among the sensor models, while keeping the age baseline as the validation reference because Lifetime Ridge did not pass step 2. The business step (3) was applied to the booking triggers on validation, where it showed no failures; on the test engines it did not hold. [Decisions](../../docs/decisions.md)

This follows the idea of cost-sensitive model selection: choosing models by the actual business cost rather than a generic quality measure leads to lower maintenance cost [Spiegel et al., 2018].

## 6. What the literature does (context for the professor)

The best-known N-CMAPSS results come from deep learning: the PHM Society 2021 data challenge (on N-CMAPSS) was won and placed by convolutional networks that read variable-length raw flight data. Our choice of classical models is deliberate: smaller data per group, flight-level features, and the need for explainability in a business setting. A good classical model plus a well-designed decision rule is the right first step; deep models are a natural Task 9+/future extension.

---
References: Breiman (2001); Friedman (2001); Hoerl & Kennard (1970); Pedregosa et al. (2011); Heimes (2008) piecewise RUL; Spiegel et al. (2018); Arias Chao et al. (2021); PHM Society (2021). See [`../references.md`](../references.md).
