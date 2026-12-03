# Task 9 — Final evaluation and enhancement report

**GR05 · Industrial Analytics · HFU · 3 December 2026**

The lecturer's ChatGPT and Claude handouts map design and implementation to CRISP-DM Modeling. This report evaluates the results, reviews the process and determines the next step.

## 1. Evaluate results against the business objective

The business objective is to give a planner more time to book a shop visit and spare while limiting wasted engine life. We compared two no-sensor forecasts, two initial regressors and one selected enhancement. We measured continuous RUL accuracy and used the same predicted RUL to drive a simulated booking decision.

| Criterion | Observed outcome | Decision |
|---|---|---|
| Beat both no-sensor references on fixed-validation RMSE and mean NASA score | Age scored 8.38 cycles RMSE and 1.07 mean NASA. Lifetime Ridge, the best sensor candidate by validation NASA, scored 10.11 and 1.11. | Keep the age forecast as the validation benchmark. |
| Improve on the initial sensor models | Lifetime Ridge improved both measures over the two initial regressors on validation and on the supplied test split. Its test RMSE was 10.56 cycles. | Retain it as the evaluated enhancement. |
| Translate predictions into earlier, feasible bookings | The five-cycle validation trigger for Lifetime Ridge produced five simulated failures across the seven test histories. Linear regression gave zero failures and a 22.6% lower scenario cost per flight than the fixed schedule on those seven histories. | The score improvement alone did not support the planning objective. The linear scenario is evidence to investigate with an independent evaluation fleet. |

**Final assessment.** Sensor features helped the enhanced model reduce larger held-out errors, and frequent optimistic predictions still led to late booking decisions. The age-based forecast remains the validation reference. The present evidence supports further offline investigation with independent histories and documented maintenance assumptions. [Validation assessment](11-task9-validation-analysis.md) · [Test and business assessment](12-task9-test-evaluation.md)

## 2. Review the process

| Checklist step | Check and evidence |
|---|---|
| Start with the planner's decision | We defined a five-cycle lead time and explicit cost and failure rules for the offline scenario. [Decision assumptions](../config/modeling.json) |
| Establish a traceable dataset | Task 4 recorded flight row identities, source and artifact hashes, feature definitions and group-based splits. [Dataset manifest](../reports/results/task4/manifest.json) |
| Fit before assessment | Baselines use training labels. The transformation and models fit inside each training fold, with six conservative engine groups. [Model implementation](10-task8-implementation.md) |
| Tune and select on development | Eleven settings were logged. We picked family settings by grouped training CV and selected on fixed-validation NASA and RMSE. The booking rule used validation with zero simulated failures as its feasibility check. [Experiment log](../reports/results/task9/experiment-log.csv) |
| Freeze, then test | The saved selection binds the settings, fitted model bundle and development evidence to the held-out results. [Selection](../reports/results/task9/selection.json) · [Test manifest](../reports/results/task9/test-evaluation.json) |
| Review generalization | Per-history, source and flight-class metrics, signed bias, and a 12-cycle alert matrix show where each model struggled. There are only seven test histories. [Error analysis](12-task9-test-evaluation.md#2-investigate-the-errors-and-limits) |

The observation window covers simulated run-to-failure histories. Related source IDs are linked conservatively, and fixed validation covers flight classes 2 and 3. Test scores are used for reporting and diagnosis after freezing the models and thresholds. Estimating operational costs and safety outcomes would require separate evidence from real maintenance operations.

## 3. Determine the next step

Broaden development and independent evaluation to cover short-flight profiles and more engine groups. In the next modeling cycle, predefine a near-end warning target alongside overall RMSE and NASA score. Test whether a cautious lifetime estimate and a more conservative buffer reduce missed bookings without throwing away too much life. Use a fresh independent test fleet for any new selection informed by the results in this report.

## Deliverables against Project Tasks V9.0, p. 3

| Task 9 deliverable | Where to find it |
|---|---|
| Validation Analysis Report | [Validation analysis](11-task9-validation-analysis.md) |
| Enhanced Model Version | [Lifetime Ridge implementation](../src/rul_modeling.py), [saved bundle and parameters](../reports/results/task9/selection.json) |
| Enhancement Log / Experiment Tables | [Experiment log](../reports/results/task9/experiment-log.csv), [grouped CV scores](../reports/results/task9/cv-by-group.csv) |
| Test Evaluation Report | [Held-out test evaluation](12-task9-test-evaluation.md) |
| Error analysis | [Segment errors](../reports/results/task9/test-error-breakdown.csv), [alert confusion counts](../reports/results/task9/test-alert-confusion.csv) |
| Final Evaluation Report and Evaluation & Enhancement Report | This report and its linked validation and test evidence |
| Business evaluation against the business case | [Business impact report](14-task9-business-impact.md), [web view](../business.html) |

## Course materials

- `ChatGPT - CRISP_DM_Modeling_and_Evaluation.pdf`, Handout on Model Design, Implementation and Evaluation, pp. 1–3, 5 and 8.
- `Claude - CRISP-DM Modeling and Evaluation.pdf`, Handout on Model Design, Implementation and Evaluation in CRISP-DM, §§2–4 and 5.2.
- `IBS6 Industrial Analytics Project Tasks V9.0.pdf`, p. 3, 26 November 2026.

## AI-use declaration

GR05 used OpenAI Codex to assist with the analysis workflow, verification and drafting this report. The conclusions are based on the saved experiments from the versioned data and the stated scenario assumptions. The team is responsible for reviewing the interpretation and submitted wording. [AI assistance log](ai-use-log.md)
