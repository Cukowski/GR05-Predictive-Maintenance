# Task 2 — Business Case Report

**GR05 · Industrial Analytics · WS 2026/27**<br>
**Team:** Selçuk Ata Aksoy and Denzel Gregory Pragassa<br>
**Updated:** 3 December 2026 · decision rule, model comparison and planning scenario.<br>
**Scope:** Offline student research; topic/dataset approved as reported by the team. No externally deployed system or measured economic outcome is claimed.

## Business problem and theoretical context

Maintenance planners balance continued operation against intervention lead time and the consequences of deteriorating equipment. Reactive maintenance responds after a fault; preventive maintenance uses planned intervals; predictive approaches use condition/history to estimate future needs. Diagnosis asks about present condition, while prognosis asks about future evolution or remaining useful life.

Our question is whether operating/sensor histories can estimate the RUL of simulated turbofan engines better than a transparent reference prediction. This is a regression problem, producing remaining flight cycles rather than a yes/no failure flag. The research may identify useful signals and forecasting limitations; it does not establish a maintenance policy for real aircraft.

## Proposed value and stakeholder impact

| Stakeholder | Potential use | Evidence needed before claiming value |
|---|---|---|
| Maintenance planners | Discuss intervention lead time | Independent forecast validation and a defined planning process |
| Reliability engineers | Examine signals and optimistic error cases | Error distributions, operating-context analysis and limitations |
| Operations management | Understand downtime/premature-maintenance trade-offs | Real cost, schedule and intervention data absent from this dataset |
| Analytics team / students | Reproducible baseline-versus-regressor comparison | Traceable features, group splits, scripts and honest reporting |
| Lecturer | Assess understanding, method and individual contribution | Reports, executed notebooks, explanations and presentation |

The industrial stakeholders are illustrative users, not organisations we claim to have consulted. Denzel and Selçuk are the actual project team; proposed responsibilities and review duties are documented in [Task 1](01-project-definition.md).

## Research question and decision scenario

**How accurately can classical regression models estimate engine RUL from operating and sensor data compared with constant and age-based baselines?**

After a completed flight, the planner reviews the RUL estimate. In the decision simulation, an estimate at or below **lead time + buffer** prompts a booking. Longer lead time allows a shop slot and spare engine to be arranged. Overestimation can delay that booking and underestimation can waste usable flights.

The toy-fleet demonstrations illustrate this trade-off. In two runs, the booking policy, using hypothetical costs, was around 16.7–19.1% cheaper per flight than the scenario's safety-first fixed interval, with zero simulated failures in those predictive-policy runs. N-CMAPSS supplies no verified maintenance costs or intervention outcomes. [Scenario inputs and results](../denzel-task7/02_business_case/02_value_and_savings.md)

## KPIs and success criteria

| KPI / check | Meaning | Evidence stage |
|---|---|---|
| MAE in flight cycles | Average absolute prediction error | Reported on validation and test |
| RMSE in flight cycles | Greater emphasis on large cycle errors | Reported on validation and test |
| Baseline-relative difference | Does a regressor improve on the constant mean and age-based references? | All five models compared on the same splits |
| Per-engine errors and macro averages | Give each history a visible contribution to evaluation | Reported on validation and test |
| Mean NASA score and late-prediction rate | Compare the magnitude and frequency of optimistic RUL errors | Reported on validation and test |
| Simulated maintenance outcomes | Count failures, wasted life and hypothetical cost per flight | Triggers selected on validation and evaluated on test |
| Split and preprocessing integrity | No related engine across active splits; training-only learned transforms | Implemented and tested |
| Reproducibility and traceability | Raw identity, versioned features, executed outputs, source limits | Implemented and documented |

No target error threshold or minimum saving has been agreed with the lecturer. Good research requires an honest comparison, including when a regressor fails to beat a baseline. Hypothetical business KPIs (availability, intervention frequency, downtime and cost) cannot be reported as measured numerical project results.

## Data relevance and current feasibility

N-CMAPSS supplies run-to-failure histories, operating conditions, sensor channels and RUL labels. We acquired DS01/DS02 locally and completed data understanding, preparation and descriptive analysis. There are 14,159,058 readings and 1,542 flight rows from 19 dataset-scoped histories; those histories are not proven independent across subsets.

At the selected flight-end prediction point, valid current/earlier sensor and operating features are available. Hidden simulator health parameters, virtual sensors, true RUL and final lifetime are excluded from predictors. Raw/processed datasets remain local; compact audit evidence can be reviewed in Git.

## What has been learned so far

Task 5 uses 574 training flights, seven source histories but six conservative engine groups. T48–RUL correlation is negative in all seven source histories (−0.540 to −0.299). Paired late-minus-early engine-median T48 differs by +13.62 K median. This motivates temperature/context features for later evaluation; it does not prove wear causality, forecast accuracy or savings. Validation was already seen during review; its fixed descriptive check is not blinded confirmation.

On fixed validation, the age baseline had the lowest RMSE at 8.38 cycles. Lifetime Ridge was selected as the sensor-model enhancement and had the lowest held-out RMSE at 10.56 cycles. In the five-cycle-lead-time scenario, its booking rule still produced five simulated failures across the seven test histories. Linear regression produced zero simulated failures and 22.6% lower hypothetical cost per flight than the 62-cycle fixed schedule. These results depend on that fleet, the frozen booking rules and the assumed costs. The two toy-fleet demonstrations above are separate experiments. [Validation analysis](11-task9-validation-analysis.md) · [Held-out planning scenario](12-task9-test-evaluation.md#4-evaluate-the-offline-planning-scenario)

## Boundaries, risks and next work

- Operating profiles are realistic; degradation and sensor responses are simulated.
- Few independent groups and changing operating regimes limit generalization.
- Phase mixing, source indicators and repeated flights may create misleading associations.
- The inventory records Kaggle’s 11 November metadata snapshot and the unresolved original download version.
- The team must review the narrative and be able to explain individual contributions, including AI assistance.

For the final business discussion, report forecast error and simulated booking outcomes side by side. Use independent histories to assess changes to the booking rule or model after this test. [Task 9 final assessment](13-task9-evaluation-and-enhancement.md)

## Sources

Course requirements come from Project Tasks V6.0, pp. 1–2, and the lecturer’s overview slide 9. [Data inventory](03-data-inventory-access.md) · [Task 5 evidence](07-task5-descriptive-analysis.md) · [Arias Chao et al. (2021)](https://doi.org/10.3390/data6010005)

## AI-use declaration

GR05 used OpenAI Codex to assist with this report and its evaluation summary. The project team is responsible for reviewing the interpretation and wording. [AI assistance log](ai-use-log.md)
