# 4 · Success criteria in business language (S3, S4 and lead time)

> **Why this file exists:** The professor asked for a stronger business case. Our success criteria S1–S6 ([03_kpis_and_success_criteria.md](03_kpis_and_success_criteria.md)) are correct but read like technical tests. This file restates the two business-facing criteria (S3 Safety, S4 Economic) and proposes a target for the planning lead-time KPI. Each one is tied to a business objective, uses a plain target and names a reference point.
>
> **Status:** Draft proposal for discussion with Selçuk and the professor. Not yet linked from the website or other docs. Numbers come from [`reports/results/task9/business-impact.csv`](../../reports/results/task9/business-impact.csv) and [`docs/14-task9-business-impact.md`](../../docs/14-task9-business-impact.md).

---

## S3 — Safety

**Before (technical)**
> 0 in-service failures among validation engines with the chosen trigger; late rate in critical zone ≤ 30 %.

**After (business language)**
> **Business objective:** No engine fails in service before its planned shop visit.
> **Success criterion:** Following the model's alerts, **no engine reaches end of life before it is booked in**, and the model **overestimates remaining life in at most 3 of every 10 flights** during an engine's last 20 flights.

## S4 — Economic

**Before (technical)**
> Cost per flight lower than the safety-first fixed interval in the scenario model.

**After (business language)**
> **Business objective:** Spend less on maintenance per flight than today's fixed schedule.
> **Success criterion:** Booking shop visits from the forecast costs **less per flight than replacing every engine at a fixed 62-flight interval (USD 34.92k per flight in our test scenario)**, **with no more failures than that schedule**.

Note: the fixed 62-flight schedule itself had 1 failure in 7 test histories, so "no more failures than the schedule" means at most 1/7.

## Proposed — Planning lead time (KPI without a target so far)

> **Business objective:** Planners get enough warning to arrange a shop slot and spare engine.
> **Success criterion:** Alerts arrive **at least 5 flights before end of life** (the scenario lead time) plus the safety buffer.

## How the Task 9 test results read against this wording

| Criterion | Lifetime Ridge (selected) | Linear regression |
|---|---|---|
| S3 Safety (validation) | ✅ 0/4 engines failed; overestimated in about 1 of 10 late-life flights (9.5 %) | 🟡 0/4 failed, but overestimated in about 3.5 of 10 (34.5 %) |
| S4 Economic (test) | ❌ 3.0 % *more* expensive than the fixed schedule (USD 35.98k vs 34.92k per flight), 5/7 engines failed | ✅ 22.6 % cheaper (USD 27.03k per flight), 0/7 failed |
| Lead time (test, median warning) | ❌ 4 flights, below the 5-flight lead time | ✅ 8 flights |

**Key message:** the model that looked safest on validation broke both business promises on new engines (hypothesis H5). For the next cycle, model selection should use these business criteria, not RMSE alone.

## Framing for the presentation

"Ideal upper bound vs. what the model achieved": the toy-fleet scenarios showed 16.7–19.1 % savings with zero failures. On the real test engines, the linear policy achieved 22.6 % with zero failures, while the RMSE-best model lost money. All costs are scenario assumptions, and each failure rate rests on seven test histories.
