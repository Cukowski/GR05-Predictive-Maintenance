# Task 7 — Solution design

**GR05 · Industrial Analytics · HFU · 3 December 2026**

This design responds to the four Task 7 deliverables on page 3 of the 26 November Project Tasks V9.0 sheet (internal title V12.0). It consolidates Denzel's [Task 7 draft](../denzel-task7/README.md) into one implementation plan.

| Lecturer deliverable | Project evidence |
|---|---|
| Model selection | [Algorithms considered and chosen](#model-selection) |
| System architecture diagram | [From completed flight to planning decision](#system-architecture) |
| Evaluation metrics definition | [Accuracy, error direction, and decision outcomes](#evaluation-metrics) |
| Experimental plan | [Task 8 implementation and Task 9 evaluation](#experimental-plan) |

## Business case and CRISP-DM

A planner needs enough time to arrange a shop visit and a spare before an engine reaches end of life. Removing early wastes useful flights. Overestimating remaining life can delay the booking. In the simulated planning exercise, a prediction at or below **lead time + buffer** prompts a booking. An engine that reaches simulated end of life before the planned removal counts as an in-service failure in that scenario.

In CRISP-DM, the business question determines what success looks like. Data understanding establishes what the simulator records. Preparation makes a leakage-resistant row per flight. Modeling compares estimates, evaluation checks the consequences of errors, and the final stage explains how a planner would use the output. The course checklist records the output and checks from each step. [Business case](02-business-case.md) · [Task checklist](../denzel-task7/deliverables_checklist.md) · [CRISP-DM guide](../denzel-task7/01_crisp_dm/CRISP-DM_explained.md)

## Model selection

The target is continuous Remaining Useful Life (RUL) in flight cycles, estimated at the end of each completed flight.

| Candidate | Decision | Rationale |
|---|---|---|
| Constant training mean | Required reference | Measures how far a single fleet-level estimate gets without flight features. |
| Age-based baseline | Required reference | Subtracts the completed cycle number from the flight-weighted mean training lifetime, floored at zero. Training lifetime is reconstructed as cycle plus training RUL. This is the schedule-style benchmark. |
| Ordinary linear regression with intercept | Selçuk's Task 8 model | Easy to explain and consistent with the milestone. Tests whether a weighted combination of operating and sensor features improves on the baselines. |
| Random forest regression | Denzel's Task 8 model and primary nonlinear candidate | Captures interactions between operation and wear. Start with 200 trees, minimum leaf size 3, 0.5 feature fraction and seed 0. The comparison determines whether the complexity pays off. |
| Ridge, lifetime Ridge and histogram gradient boosting, including a lower-quantile candidate | Task 9 candidates | Ridge tests regularization. Lifetime Ridge estimates the lifetime using the sensor features and subtracts the known age. Boosting tests nonlinearity and, with quantile loss, cautious estimates. |
| Classification, deep sequence models and physics-based fitting | Considered for scope | We have cycle-valued labels, few engine groups, and a flight-summary pipeline. These alternatives would change the target or substantially expand the project. |

**Lifetime Ridge — definition.** For a completed flight with features *x* and completed cycle number *c*, Lifetime Ridge estimates the engine's total lifetime *L̂(x)* with a Ridge regression and returns RUL̂ = max(0, L̂(x) − c). Its training target is the reconstructed lifetime *c* + RUL, so true RUL is used only as a training label, never as an input. Preprocessing and Ridge are fitted together on training data, and the penalty α is chosen by grouped cross-validation. The model is the age baseline with a sensor-based correction: as α grows, the feature weights shrink to zero and the prediction becomes the flight-weighted mean training lifetime minus *c*. It was added as a Task 9 candidate on 3 December, after Denzel's 26 November draft, and α = 100 became the frozen enhancement. [Model code](../src/rul_modeling.py) · [Denzel's model selection §3.5](../denzel-task7/05_task7_solution_design/01_model_selection.md#35-lifetime-ridge--the-age-baseline-corrected-by-sensors-added-in-task-9) · [Validation results](11-task9-validation-analysis.md)

Use the same 20-column Task 4 selection for both initial regressors. Test the 50-column set as a separate Task 9 experiment. Score all variants on uncapped labels. The age reference and lifetime enhancement use the completed cycle number when subtracting age from estimated lifetime. The physical inputs use completed-flight and earlier observations. IDs, future observations, true final lifetime, hidden simulator health parameters, virtual sensors, and true RUL stay out of the predictor matrix. [Feature and split details](06-data-preparation.md)

## System architecture

```mermaid
flowchart LR
    A["DS01 / DS02 HDF5"] --> B["Audit and aggregate one row per completed flight"]
    B --> C["Causal features and conservative engine-group split"]
    C --> D["Versioned Task 4 features, labels and row keys"]
    D --> E["Training-only preprocessing and model fit"]
    E --> F["RUL estimates on development validation"]
    F --> G["Accuracy, direction and per-engine errors"]
    F --> H["Lead time + buffer decision simulation"]
    H --> I["Failures, wasted life and scenario cost per flight"]
    G --> J["Freeze model settings and decision threshold"]
    I --> J
    J --> K["Run the locked comparisons on supplied test"]
```

The Task 4 manifest identifies the local data version and checksums. The planned model outputs are a per-flight prediction table keyed by dataset, unit and cycle, evaluation tables and fitted model artifacts with their input version and settings. The planner-facing output is an offline decision-support example. [Task 4 manifest](../reports/results/task4/manifest.json) · [Detailed workflow](../denzel-task7/05_task7_solution_design/02_system_workflow.md)

## Evaluation metrics

Let error equal predicted RUL minus true RUL. Positive errors overestimate life and can delay maintenance.

| Metric | Definition and reporting |
|---|---|
| MAE and RMSE | Mean absolute error and square root of mean squared error, both in flight cycles. Use the same flights and true RUL for each comparison. |
| Mean NASA score | Average exponential asymmetric penalty. Use `exp(error / 10) − 1` for positive errors and `exp(−error / 13) − 1` otherwise. Lower is better. |
| Late-prediction rate | Share of predictions with positive error. Also report signed bias and the late rate and MAE within the retrospective RUL ≤ 20 cycles band. |
| Error breakdown | Report per-history errors and an engine-group summary. Show flight class and source subset where sample sizes support the comparison. |
| Scenario outcomes | Count simulated in-service failures and report wasted life and hypothetical cost per flight against a fixed-interval policy. Record costs, lead time, buffer and the number of histories. |

Fit or tune a decision trigger using development predictions. Use zero simulated failures on development as a scenario feasibility check, then compare cost per flight among feasible triggers. Report an infeasible policy if no threshold qualifies. The small fleet, simulated costs and lack of an operational validation dataset limit the decision claims. A lower quantile can be tested for cautious predictions and its coverage must be measured.

The 16.7–19.1% lower cost per flight reported in the branch comes from two **toy-fleet** examples. The saving changed sign between the relative noise settings of 25% and 35% in the sensitivity run. This gives a worked business example for the course. [Policy comparison](../denzel-task7/06_code/outputs/01_policy_comparison.csv) · [Sensitivity table](../denzel-task7/06_code/outputs/01_sensitivity.csv) · [Planning example](../denzel-task7/06_code/outputs/03_test_policy_comparison.csv)

## Experimental plan

**Fixed split.** Train on 574 flights from six conservative groups. Use the 343 flights from four dataset-scoped histories and three conservative groups for fixed validation. The 543 supplied test flights are held for the locked comparison. DS02 development unit 10 contributes 82 quarantined flights and is excluded from all model experiments. The earlier descriptive review inspected holdout structure. In any grouped cross-validation, group by `conservative_group` and fit the preprocessing inside each training fold from the pre-transform flight table. Keep the fixed validation groups outside this tuning.

| Stage | Experiment and check | Deliverable evidence |
|---|---|---|
| Task 8 · E0 | Fit both baselines from training labels. Verify the row and label hashes, aligned keys and disjoint groups before scoring fixed validation. | [Runner](../scripts/run_task8_baselines.py) and [validation CSV](../reports/results/task8/baseline-validation.csv) |
| Task 8 · E1–E2 | Fit linear regression and random forest on the same features and split. Compare both baselines, inspect per-engine errors, record settings and save predictions and fitted models. | Reproducible model code, fixed validation setup, initial metrics and model artifacts |
| Task 9 · E3–E5 | Compare Ridge, the expanded forest, boosting, a cautious quantile, and the lifetime model as separate runs. Use grouped CV on training for tuning and report selected variants on fixed validation. | [Validation analysis, enhanced code and experiment log](11-task9-validation-analysis.md) |
| Tasks 8–9 · Final | Freeze both references, initial models, the chosen enhancement, and any decision thresholds before running the supplied test comparison. Report the initial and enhanced results on the same flights, with final validation scores and error and limitation analysis. | Test evaluation, final evaluation, and evaluation and enhancement reports |

For model selection use validation mean NASA score, then RMSE as a tie-break, with MAE, late rate and per-engine results shown beside it. Compare each candidate against both references, including when neither is beaten. Report a decision-outcome table for early removal, planned removal and simulated failure. In the booking-alert confusion matrix, compare predictions and observed RUL against the same scenario threshold. State that the reference action is defined by this rule. Team business KPI thresholds beyond the scenario check remain proposals.

### Task 8 starting point

Run from the repository root with the verified local Task 4 exports available.

```sh
python scripts/run_task8_baselines.py
```

| Fixed validation benchmark | MAE | RMSE | Mean NASA score | Late predictions |
|---|---:|---:|---:|---:|
| Mean training RUL | 21.89 | 25.48 | 11.87 | 49.0% |
| Age-based | 7.43 | 8.38 | 1.07 | 20.7% |

The exported fitted references are 41.83 cycles for constant RUL and 84.67 cycles for the flight-weighted lifetime. The age rule also achieved the lowest RMSE among the five forecasts evaluated on this validation split. [Baseline evidence](../reports/results/task8/baseline-validation.csv) · [Validation comparison](11-task9-validation-analysis.md)

The design was executed in the [Task 8 implementation](10-task8-implementation.md) and [Task 9 evaluation](13-task9-evaluation-and-enhancement.md), following the lecturer's ChatGPT and Claude handouts on CRISP-DM Modeling and Evaluation.

## AI-use declaration

GR05 used OpenAI Codex to assist with integrating and revising this design. Denzel's source materials include his disclosed Claude assistance. The team is responsible for reviewing the design choices and submitted wording. [AI assistance log](ai-use-log.md)
