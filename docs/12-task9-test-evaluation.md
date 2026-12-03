# Task 9 — Held-out test evaluation and error analysis

**GR05 · Industrial Analytics · HFU · 3 December 2026**

The comparison uses **543 flights from seven held-out histories**. The fitted bundle, model list, thresholds and scoring rules were recorded before evaluation, and the evaluation command verified their checksums. Earlier data understanding included an inspection of test-set structure. All model and threshold choices for this comparison were made from development results. [Frozen selection](../reports/results/task9/selection.json) · [Test evaluation manifest](../reports/results/task9/test-evaluation.json)

## 1. Report the locked test results

| Model | Test MAE, cycles | Test RMSE, cycles | Test R² | Mean NASA score | Late predictions |
|---|---:|---:|---:|---:|---:|
| Constant RUL | 20.26 | 23.69 | −0.015 | 10.90 | 54.1% |
| Age baseline | **8.81** | 11.51 | 0.761 | 2.38 | 67.0% |
| Linear regression | 9.77 | 12.46 | 0.719 | 2.30 | **53.8%** |
| Random forest | 11.64 | 14.64 | 0.613 | 3.51 | 68.3% |
| Lifetime Ridge | 8.95 | **10.56** | **0.799** | **1.87** | 81.6% |

Lifetime Ridge reduced test RMSE by **8.3%** and the mean NASA score by **21.5%** relative to the age baseline. It overpredicted more frequently, and the age baseline retained the lower MAE. The largest positive error fell from **25.67 cycles** for age to **20.76 cycles** for Lifetime Ridge. A frequency measure counts any positive error, while the NASA score also responds to its magnitude. [Test metrics](../reports/results/task9/test-metrics.csv) · [Per-flight predictions](../reports/results/task9/test-predictions.csv)

![Training, validation and test RMSE and mean NASA score](../reports/figures/task9/model-comparison.svg)

## 2. Investigate the errors and limits

- **Fleet lifetime varies.** The age model gives DS02 unit 11 the same training lifetime as every other history. That engine reaches simulated end of life at cycle 59, so the age rule overestimated by about **25.67 cycles**. Its DS02 test RMSE was **18.01** cycles, compared with **4.32** in DS01.
- **The apparent advantage varies by flight class.** Fixed validation lacked class 1. On the 246 class 1 test flights, Lifetime Ridge averaged **+12.00 cycles** signed bias and overestimated every prediction. Its class 2 and class 3 RMSEs were **7.37** and **8.92** cycles. Flight class and history effects are intertwined in this small fleet.
- **Errors near failure differ from overall fit.** Across the 147 test flights with true RUL ≤ 20 cycles, linear regression had MAE **5.95** and a **47.6%** late rate. Lifetime Ridge had MAE **8.51** and an **83.0%** late rate. A single overall accuracy score would obscure this difference.
- **The near-end shift was material.** Lifetime Ridge's overall signed bias changed from **−7.35 cycles** in fixed validation to **+7.91** on test. Few independent groups, different flight-class coverage and the use of simulated full histories limit generalization. [Test error breakdown](../reports/results/task9/test-error-breakdown.csv)

![Test RMSE and signed bias by engine history](../reports/figures/task9/test-history-errors.svg)

[Observed and predicted RUL trajectories for all seven test histories](../reports/figures/task9/test-trajectories.svg)

## 3. Check how errors affect a warning

For this diagnostic, the reference alert is true RUL ≤ **12 cycles**, and the model alert is predicted RUL ≤ 12. The counts are per flight, with 91 positive reference flights out of 543. The policy simulation below uses separate thresholds chosen on validation.

| Model | True positives | False negatives | False positives | True negatives | Recall |
|---|---:|---:|---:|---:|---:|
| Constant RUL | 0 | 91 | 0 | 452 | 0.0% |
| Age baseline | 48 | 43 | 9 | 443 | 52.7% |
| Linear regression | 76 | 15 | 3 | 449 | 83.5% |
| Random forest | 44 | 47 | 0 | 452 | 48.4% |
| Lifetime Ridge | 32 | 59 | 3 | 449 | 35.2% |

This is a confusion matrix for a derived alert, using a defined scenario rule. RUL remains a regression target. [Confusion matrices and precision](../reports/results/task9/test-alert-confusion.csv)

## 4. Evaluate the offline planning scenario

The fixed schedule came from training lifetimes. The booking triggers came from fixed validation, with five flights from booking to removal. A missing alert or a removal at or after simulated end of life counts as a failure. The assumed planned visit costs USD 2 million, with a 40% unplanned premium and USD 0.25 million disruption cost. Wasted life is counted as zero for an in-service failure, so read that column alongside the failure count.

| Policy | Frozen interval or trigger, cycles | Failures / 7 histories | Mean wasted life, cycles | Hypothetical cost / flight, USD thousands | Relative to fixed schedule |
|---|---:|---:|---:|---:|---:|
| Fixed schedule | 62 | 1 / 7 | 16.00 | 34.92 | Reference |
| Constant RUL | 42 | 0 / 7 | 71.57 | 333.33 | +854.6% |
| Age baseline | 20 | 2 / 7 | 9.57 | 33.82 | −3.1% |
| Linear regression | 5 | 0 / 7 | 3.57 | 27.03 | −22.6% |
| Random forest | 10 | 4 / 7 | 1.86 | 34.34 | −1.7% |
| Lifetime Ridge | 5 | 5 / 7 | 1.14 | 35.98 | +3.0% |

Lifetime Ridge's trigger produced three histories with no booking alert and two with only one cycle of warning. Linear regression triggered with a median of eight cycles to simulated end of life. The linear policy merits another independent study. This result is one scenario on seven simulated histories, with no evidence of achieved airline savings or operational safety. [Policy output and lead-time statistics](../reports/results/task9/test-policy.csv)

## Reproduce the locked comparison

Run from the repository root with the saved development bundle.

```sh
python scripts/run_task8_task9.py evaluate
python scripts/build_task9_figures.py
```

The lecturer's ChatGPT guide (pp. 2, 5, 8) and Claude guide (§4) inform this reporting step. The [final evaluation](13-task9-evaluation-and-enhancement.md) connects the results to the course deliverables and the business decision.

## AI-use declaration

GR05 used OpenAI Codex to assist with evaluation code, checks, figures and drafting this report. The results are calculated from the frozen model run and supplied N-CMAPSS split. The team is responsible for reviewing the calculations, conclusions and submitted wording. [AI assistance log](ai-use-log.md)
