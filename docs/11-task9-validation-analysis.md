# Task 9 — Validation analysis and enhancement experiments

**GR05 · Industrial Analytics · HFU · 3 December 2026**

This report completes the development-side assessment before the supplied test comparison. Following the lecturer's ChatGPT guide (pp. 1–3, 8) and Claude guide (§§3–4), we used training folds for settings and fixed validation for selection. The metrics, feature sets and candidates were recorded in the [configuration](../config/modeling.json).

## 1. Diagnose the initial result

The initial forest scored **7.97 cycles RMSE in training and 17.01 in fixed validation**. Linear regression had a smaller gap at 13.20 and 13.60 cycles. The age baseline's 8.38-cycle validation RMSE showed that the sensor models should be judged against a strong clock-based reference. Fixed validation covers four histories in three conservative groups, with 94 class 2 flights, 249 class 3 flights and no class 1 flights. Training contains all three classes. [Implementation metrics](../reports/results/task8/implementation-metrics.csv) · [Validation breakdown](../reports/results/task9/validation-error-breakdown.csv)

## 2. Run and record the enhancements

We used six leave-one-conservative-group-out folds within training. Each fold refitted preprocessing and the model. Pooled out-of-fold mean NASA score selected the setting within each model family, with RMSE as the tie-break. The strongest setting from each family then received a fixed-validation evaluation. CV RMSE is pooled across flights, and the per-group file records the spread across held-out groups.

| Experiment | Settings compared | Pooled CV NASA / RMSE | Fixed-validation NASA / RMSE | What we learned |
|---|---|---:|---:|---|
| Ridge | 20 columns, α = 1 | 2.92 / 14.70 | 1.95 / 13.11 | Slight improvement over ordinary linear regression on fixed validation. |
| Ridge | 20 columns, α = 10 | 3.14 / 15.23 | CV only | α = 1 won this family on training folds. |
| Expanded forest | Same forest settings, 50 transformed columns | 5.36 / 18.29 | 5.60 / 19.69 | The extra spreads and history features worsened validation error in this trial. |
| Histogram boosting | 20 columns, squared error, 120 iterations | 4.75 / 16.96 | 3.06 / 15.11 | The added nonlinearity trailed the linear model. |
| Quantile boosting | Same boosting setup, lower quantile 0.30 | 6.48 / 19.80 | 5.63 / 20.57 | Validation late rate was 21.3%, compared with 37.9% for squared-error boosting. Overall accuracy fell. |
| Lifetime Ridge | 20 columns plus age subtraction, α = 10 | 1.89 / 11.17 | CV only | α = 100 won this family on training folds. |
| Lifetime Ridge | Same approach, α = 100 | **1.25 / 9.33** | **1.11 / 10.11** | Best sensor-based candidate by validation NASA score. |

The lifetime model reconstructs lifetime as cycle plus true RUL **only for training targets**. Ridge predicts that lifetime from the flight features. At prediction, the known cycle is subtracted and the result is floored at zero. This retains the age adjustment while allowing the sensor and operating measurements to shift the lifetime estimate. Across held-out training groups, the α = 100 model's RMSE ranged from **3.35 to 14.38 cycles**, which shows how much the result varies by group. [Complete experiment log and parameters](../reports/results/task9/experiment-log.csv) · [Fold scores](../reports/results/task9/cv-by-group.csv) · [Enhanced model code](../src/rul_modeling.py)

## 3. Choose and freeze the comparison

Lifetime Ridge reduced fixed-validation RMSE from **13.60 to 10.11 cycles** relative to ordinary linear regression and reduced its mean NASA score from **2.10 to 1.11**. Its typical error and late rate moved differently. The validation MAE was **7.92 cycles** and the late rate **12.0%**. The simpler age reference had MAE **7.43 cycles**, RMSE **8.38**, and NASA **1.07**. The sensor model therefore missed the criterion of improving on the age reference on both RMSE and NASA. Lifetime Ridge advanced as the strongest sensor-model challenger, and the age forecast remained the preferred reference by the prespecified validation rule.

The validation policy exercise searched integer thresholds from 5 to 45 remaining cycles with a five-cycle lead time. We chose the least costly threshold among those with zero simulated validation failures. The frozen age trigger was **20** cycles and the lifetime Ridge trigger **5** cycles. These settings reflect just four validation histories. [Trigger sweep](../reports/results/task9/validation-trigger-sweep.csv) · [Validation policy table](../reports/results/task9/validation-policy.csv)

The [frozen selection](../reports/results/task9/selection.json) lists both baselines, both initial regressors and the chosen enhancement for test. It records the fitted bundle checksum and the development evidence used for the decision. [Complete train and validation metrics](../reports/results/task9/development-metrics.csv)

## AI-use declaration

GR05 used OpenAI Codex to assist with implementing the enhancement experiments, checking the calculations and drafting this report. The experiment tables come from the versioned Python run. The team is responsible for reviewing the choices, results and submitted wording. [AI assistance log](ai-use-log.md)
