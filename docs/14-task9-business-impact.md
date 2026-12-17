# Task 9 — Business impact of the evaluated models

**GR05 · Industrial Analytics · HFU · 3 December 2026**<br>
**Prepared by:** Denzel Gregory Pragassa, for team review with Selçuk Ata Aksoy · Web view: [business.html](../business.html)

**When should we book a workshop visit?** Booking too early gives up flights the engine could still complete. Booking too late can mean paying for an unplanned visit. We replayed seven simulated engine histories to see which plan cost least per flight. The [report script](../scripts/build_task9_business_page.py) uses the forecasts and booking rules saved in Task 9.

> **Scenario assumptions.** Arranging a visit takes 5 flights. A planned visit costs USD 2.0 million. An unplanned visit costs 40% more plus USD 0.25 million for disruption. These [hypothetical prices](../config/modeling.json) let us compare plans. Actual airline savings remain unknown.

## 1. How the forecasts compare with a fixed schedule

| | Policy | Result vs fixed schedule |
|---|---|---|
| **Saved** | Linear regression | **−USD 7.89 k per flight (−22.6 %)**, 0/7 failures, 95.4 % of life used. About USD 7.9 M less per 1,000 flights in the scenario. |
| **Extra cost** | Lifetime Ridge (selected on accuracy) | **+USD 1.06 k per flight (+3.0 %)**, 5/7 failures. Unscheduled removals added USD 5.25 M. |
| **Changed** | Lifetime Ridge, validation → test | −19.7 % with 0/4 failures → +3.0 % with 5/7 failures. |

The reference schedules removal after 62 flights, the longest interval with zero simulated failures on the training histories. On test it cost USD 34.92 k per flight, with 1/7 failures and 79.4 % of life used. The earlier toy fleet used its own fixed interval.

![Change in cost per flight versus the fixed schedule](../reports/figures/task9/business-cost-change.svg)

## 2. Why we count the flights

We divide total spending on visits by the number of flights completed before removal. We score forecasts on the full histories, but a plan stops using an engine once it goes to the workshop.

The simplest forecast always predicts the same remaining useful life (Constant RUL). It books every engine after the first flight. That plan and linear regression both spend $14 million on 7 planned visits. The difference is how much flying we get for that money. The constant forecast gives us 42 flights in all, or $333,333 per flight. Linear regression gives us 518 flights, or $27,027 per flight.

The **life effect** measures how cost per flight changes with the number of flights, keeping the fixed schedule’s failure count. The **failure effect** accounts for the change in unplanned visits at USD 1.05 million extra each.

| Policy | Life effect | Failure effect | Net, USD k / flight |
|---|---:|---:|---:|
| Age baseline | −3.30 | +2.21 | **−1.10** |
| Linear regression | −5.86 | −2.03 | **−7.89** |
| Random forest | −6.52 | +5.94 | **−0.58** |
| Lifetime Ridge | −6.79 | +7.85 | **+1.06** |

![Where the money moves](../reports/figures/task9/business-levers.svg)

| Policy | Trigger, cycles | Failures | Life used | Total cost, USD M | Unscheduled extra, USD M | USD k / flight | vs fixed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed schedule | 62 | 1/7 | 79.4 % | 15.05 | 1.05 | 34.92 | Reference |
| Age baseline | 20 | 2/7 | 87.7 % | 16.10 | 2.10 | 33.82 | −3.1 % |
| Linear regression | 5 | 0/7 | 95.4 % | 14.00 | 0.00 | 27.03 | −22.6 % |
| Random forest | 10 | 4/7 | 97.6 % | 18.20 | 4.20 | 34.34 | −1.7 % |
| **Lifetime Ridge** (selected) | 5 | 5/7 | 98.5 % | 19.25 | 5.25 | 35.98 | +3.0 % |
| Constant RUL | 42 | 0/7 | 7.7 % | 14.00 | 0.00 | 333.33 | +854.6 % |

## 3. Forecast error and booking cost

Lifetime Ridge had the lowest held-out RMSE (10.56 cycles). It overestimated remaining life on 81.6 % of test flights, including 83.0 % of flights within 20 cycles of simulated end of life. Linear regression had a higher RMSE (12.46) and a lower rate of overestimation near end of life (47.6 %). The booking results also depend on each frozen trigger and the five-flight lead time. [Held-out test evaluation](12-task9-test-evaluation.md)

![Accuracy versus cost](../reports/figures/task9/business-accuracy-vs-cost.svg)

## 4. Where we stand against the business case

| # | What we expected | Source | What we observed | Verdict |
|---|---|---|---|---|
| H1 | An RUL-based booking policy is cheaper per flight than a fixed schedule, with zero failures (toy fleets: 16.7–19.1 % cheaper). | Task 2 business case; Task 7 value & savings, results 1 and 4 | Linear regression: −22.6 %, 0/7 failures. Selected Lifetime Ridge: +3.0 %, 5/7 failures. | 🟡 Partly supported |
| H2 | Forecast accuracy and maintenance cost can rank policies differently. | Task 7 value & savings, result 3; KPI file §1 | Lifetime Ridge had the lowest test RMSE (10.56 cycles). Its booking policy cost USD 35.98 k per flight. Linear regression cost USD 27.03 k, the lowest in the scenario. Constant RUL cost USD 333.33 k, the highest. | ✅ Supported |
| H3 | Late (optimistic) predictions near end of life are the expensive error. | Task 7 KPI file §1 and S3 | Critical-zone late rate: Lifetime Ridge 83.0 % → 5 failures; random forest 94.6 % → 4; linear 47.6 % → 0. | ✅ Supported |
| H4 | Forecast-based removal recovers engine life that a fixed schedule throws away. | Task 7 value lever 2 | Life used 79.4 % (fixed) vs 95.4 % (linear); mean wasted life 16.0 → 3.6 cycles. | ✅ Supported |
| H5 | With few engines, a trigger tuned on validation may not hold on new engines. | Task 7 value & savings, result 5 | Lifetime Ridge: −19.7 % and 0/4 failures on validation → +3.0 % and 5/7 on test. | 🟡 Supported (risk occurred) |

These are team-proposed criteria. S4 uses the 62-cycle Task 9 reference. S6 calls for a single reproduction command. [Task 7 criteria](../denzel-task7/02_business_case/03_kpis_and_success_criteria.md)

| # | Criterion | Lifetime Ridge (selected) | Linear regression |
|---|---|---|---|
| S1 | RMSE ≥ 40 % below the constant-RUL baseline | ✅ Met: validation −60.3 %, test −55.5 % | ✅ Met: validation −46.6 %, test −47.4 % |
| S2 | RMSE and mean NASA score below the age baseline | 🟡 Partly met: validation RMSE 10.11 vs 8.38, NASA 1.11 vs 1.07; test RMSE 10.56 vs 11.51, NASA 1.87 vs 2.38 | ❌ Not met: validation RMSE 13.60 vs 8.38, NASA 2.10 vs 1.07; test RMSE 12.46 vs 11.51, NASA 2.30 vs 2.38 |
| S3 | 0 validation failures and critical-zone late rate ≤ 30 % | ✅ Met: 0/4 failures, late rate 9.5 % | 🟡 Partly met: 0/4 failures, late rate 34.5 % |
| S4 | Test cost per flight below the fixed schedule | ❌ Not met: +3.0 % with 5/7 failures | ✅ Met: −22.6 % with 0/7 failures |
| S5 | No history with critical-zone MAE > 2× the average | ❌ Not met: worst DS01:9 17.65 vs limit 17.01 cycles | ✅ Met: worst DS01:9 9.52 vs limit 11.91 cycles |
| S6 | Regenerate results from versioned data and code in one command | 🟡 Partly met: Development, evaluation and figure generation run as separate commands. | 🟡 Partly met: Development, evaluation and figure generation run as separate commands. |

**Summary.** Linear regression reduced simulated cost per flight by 22.6 % against the Task 9 schedule with zero failures. This is directionally consistent with the earlier toy scenarios, which used different fleets and booking rules. The result supports testing the linear policy on an independent fleet.

## 5. Scaling the scenario (illustration only)

The Task 7 savings formula ([value and savings §4](../denzel-task7/02_business_case/02_value_and_savings.md)) with the test-scenario failure rates and life used, for a hypothetical operator with 20 removals a year and USD 2.0 M shop visits. Positive = saving per year versus the fixed schedule.

| Policy | Lever 1, avoided unscheduled removals | Lever 2, fewer shop visits | Total, USD M / year |
|---|---:|---:|---:|
| Age baseline | −3.0 | +3.8 | **+0.8** |
| Linear regression | +3.0 | +6.7 | **+9.7** |
| Random forest | −9.0 | +7.5 | **−1.5** |
| Lifetime Ridge | −12.0 | +7.8 | **−4.2** |

This illustration estimates the two effects separately. The failure savings hold removal volume at 20, so the interaction between fewer visits and the failure premium is outside the estimate. Each failure rate comes from seven histories.

## 6. Verdict and next step

For the next modeling cycle, define selection criteria for near-end overestimation, simulated failures, cost and RMSE. Evaluate a lower-quantile lifetime estimate and a larger booking buffer on an independent fleet. Operator cost and lead-time records would be needed to estimate actual savings. [Final evaluation](13-task9-evaluation-and-enhancement.md)

## Data and sources

- Derived tables: [business-impact.csv](../reports/results/task9/business-impact.csv), [business-hypotheses.csv](../reports/results/task9/business-hypotheses.csv). Inputs: [test-policy.csv](../reports/results/task9/test-policy.csv), [validation-policy.csv](../reports/results/task9/validation-policy.csv), [test-metrics.csv](../reports/results/task9/test-metrics.csv), [development-metrics.csv](../reports/results/task9/development-metrics.csv), [test-error-breakdown.csv](../reports/results/task9/test-error-breakdown.csv).
- Air Cargo Week (2025). [The real cost of AOG](https://aircargoweek.com/the-real-cost-of-aog/) — unplanned removals 30–50 % dearer than planned.
- Air Cargo Week (20 March 2026). [The true cost of engine maintenance](https://aircargoweek.com/the-true-cost-of-engine-maintenance/) — narrow-body performance-restoration shop visit USD 0.5–1.5 M excl. LLPs.
- IATA (January 2026). [Maintenance Cost data eXchange (MCX) — Executive Report, FY2024 Data, public version](https://www.iata.org/contentassets/8437020db31a4717b70677d9b06b1a45/fy2024-mcx-report_public.pdf) — USD 104 bn MRO spend in 2024; engines about 50 %.
- Spiegel, S., Mueller, F., Weismann, D., & Bird, J. (2018). [Cost-sensitive learning for predictive maintenance](https://arxiv.org/abs/1809.10979). arXiv:1809.10979.
- Arias Chao, M., Kulkarni, C., Goebel, K., & Fink, O. (2021). [Aircraft engine run-to-failure dataset under real flight conditions for prognostics and diagnostics](https://doi.org/10.3390/data6010005). *Data*, 6(1), 5.
- Full register: [references.md](references.md).

## AI-use declaration

Claude (Anthropic) assisted Denzel with this report, the web page, charts, generator and reference check. OpenAI Codex assisted with the integration review and wording corrections related to the saved Task 9 evidence. The team is responsible for reviewing the interpretation and submitted wording. [AI assistance log](ai-use-log.md)
