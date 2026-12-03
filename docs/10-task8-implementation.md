# Task 8 — Model implementation and validation setup

**GR05 · Industrial Analytics · HFU · 3 December 2026**

In CRISP-DM, this work covers **Build Model** and **Assess Model** within Modeling. Following the lecturer's ChatGPT guide (pp. 1–3, 5, 8) and Claude guide (§§2–3, 5.2), we defined the holdout, fitted the baselines first, fitted preprocessing with the model, assessed the development results and saved the models for test. The Task 8 requirements are on p. 3 of the Project Tasks V9.0 sheet, dated 26 November.

## 1. Define the inputs and split before fitting

One row describes a completed flight. The target is remaining useful life (RUL) in flight cycles. A planner needs a sufficiently early warning to book a shop visit and arrange a spare. We check how far forecasts miss and how often they overestimate life.

| Split | Flights | Dataset-scoped histories | Conservative engine groups | Role |
|---|---:|---:|---:|---|
| Training | 574 | 7 | 6 | Fit preprocessing, regressors and baselines. Use grouped CV within training for enhancement settings. |
| Fixed validation | 343 | 4 | 3 | Assess fitted models, choose the candidate and tune scenario booking triggers. |
| Supplied test | 543 | 7 | 7 | Evaluate the frozen comparison. |
| Quarantine | 82 | 1 | — | Exclude DS02 development unit 10 because the same unit number occurs in DS01 test. |

The run verifies the Task 4 file checksums and matches feature rows and labels by exported order and the dataset, unit and cycle keys. Equal unit numbers across subsets are grouped conservatively. Fixed-validation IDs are 5, 6 and 18. [Task 4 manifest](../reports/results/task4/manifest.json) · [Task 7 design](09-task7-solution-design.md)

## 2. Build the baseline and initial models

| Model | Input and settings | Check |
|---|---|---|
| Constant RUL | Mean of training labels, **41.83 cycles** | A common forecast for every flight. |
| Age baseline | Flight-weighted training lifetime **84.67 cycles** less the known cycle number | Tests what an age-based rule can infer without sensors. |
| Ordinary linear regression | Task 4 starting set and an intercept | Tests additive relationships. Correlated inputs limit interpretation of individual coefficients. |
| Random forest regression | Same starting set, 200 trees, minimum leaf size 3, feature fraction 0.5, seed 0 | Tests nonlinear relationships and interactions on the same flights. |

For the regressors, the starting set uses 17 physical-channel means, reading count and two one-hot dataset indicators. Flight age is available to the age baseline. Engine identifiers, RUL, flight class, simulator health parameters, and future readings stay outside the sensor feature matrix. The pipeline reads the pre-transform flight table and fits median imputation, scaling and encoding from the training partition of each fit. Every left-out fold is a conservative engine group. Predictions are floored at zero for every split. [Model configuration](../config/modeling.json) · [Pipeline code](../src/rul_modeling.py)

## 3. Assess initial training and validation performance

MAE and RMSE are in cycles. R² compares squared error with a constant at the evaluation split's own mean. The mean NASA score penalizes a positive error more than a negative one of the same size. Late rate is the share of predictions above true RUL.

| Model | Train RMSE | Validation MAE | Validation RMSE | Validation R² | Validation NASA | Validation late rate |
|---|---:|---:|---:|---:|---:|---:|
| Constant RUL | 25.87 | 21.89 | 25.48 | −0.002 | 11.87 | 49.0% |
| Age baseline | 14.33 | 7.43 | **8.38** | **0.892** | **1.07** | **20.7%** |
| Linear regression | 13.20 | 10.03 | 13.60 | 0.715 | 2.10 | 40.2% |
| Random forest | 7.97 | 12.87 | 17.01 | 0.553 | 3.90 | 49.9% |

The forest's RMSE more than doubled from training to fixed validation. That gap is consistent with sensitivity to the histories used for fitting. The linear model generalized better than the forest on this split. The age reference beat both on validation RMSE and NASA score, which sets the target for Task 9. [Implementation metrics](../reports/results/task8/implementation-metrics.csv)

## 4. Save the models and hand off to evaluation

| Task 8 deliverable | Evidence |
|---|---|
| Implemented baselines and regressors, with settings and model logic | [Model runner](../scripts/run_task8_task9.py), [baseline code](../denzel-task7/06_code/baselines.py), [configuration](../config/modeling.json) |
| Validation setup | [Verified Task 4 split and feature exports](../reports/results/task4/manifest.json), [per-group CV](../reports/results/task9/cv-by-group.csv) |
| Trained models and predictions | The local joblib bundle includes fitted preprocessing and models. The [selection manifest](../reports/results/task9/selection.json) records its path, hash, input version, settings, and software versions. [Validation predictions](../reports/results/task9/validation-predictions.csv) preserve row identity. |
| Reproducible comparison on supplied test | The initial models and references were scored together with the frozen enhancement in [the test report](12-task9-test-evaluation.md). |

Task 8 implemented only the two references and the two initial regressors above. The enhanced model, Lifetime Ridge, uses the same pipeline and starting features but was added in Task 9: it predicts total lifetime and subtracts the completed cycle. [Definition](09-task7-solution-design.md#model-selection) · [Validation and selection](11-task9-validation-analysis.md)

Run from the repository root with the locked Python dependencies installed and the Task 4 version available locally. [Environment and data setup](../README.md)

```sh
python scripts/run_task8_task9.py develop
```

This command writes the training and validation evidence and saves the fitted bundle under the ignored `.cache/models/rul/` directory. A separate evaluation command checks the saved selection and fitted bundle before it loads the supplied test labels.

## AI-use declaration

GR05 used OpenAI Codex to assist with the Python implementation, checks and drafting of this report. The reported numbers were generated by the versioned analysis code. The team is responsible for reviewing the methods, results and submitted wording. [AI assistance log](ai-use-log.md)
