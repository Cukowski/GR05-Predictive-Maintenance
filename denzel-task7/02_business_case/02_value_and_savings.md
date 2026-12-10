# 2 · How an RUL model saves money — value proposition and scenario analysis

> **Why this file exists:** Task 2 asks for the *expected value* (cost savings, efficiency gains, quality improvements). This file explains the mechanisms by which an RUL estimate saves money, quantifies them in a transparent scenario, and states clearly what we can and cannot claim.
>
> **Supports:** Task 2 (Business Case Report: value proposition, stakeholder impact), Task 6 (Business Case section), Task 9 (business evaluation).
>
> **Evidence:** scripts in [`../06_code/`](../06_code/) — every number below can be reproduced in under two minutes.

---

## 1. The value chain: a prediction is worth nothing until it changes a decision

```mermaid
flowchart LR
    S[Sensor + flight data<br>after each flight] --> M[RUL model<br>flights remaining]
    M --> D{Decision rule<br>RUL ≤ lead time + buffer?}
    D -- no --> F[Keep flying<br>re-check after next flight]
    D -- yes --> P[Book shop slot<br>position spare engine]
    P --> V[Planned removal<br>at standard cost]
    F --> S
```

Money is saved at the **decision**, not at the prediction. That is why our evaluation includes a decision rule and a cost simulation, not only accuracy metrics.

## 2. Five value levers

| # | Lever | Mechanism | Who benefits | Measured by (KPI) |
|---|---|---|---|---|
| 1 | **Avoid unscheduled removals** | Warning arrives early enough to plan → removal at standard cost instead of +30–50 % premium plus disruption | Airline, OEM under power-by-the-hour | In-service failure rate |
| 2 | **Recover wasted engine life** | Remove close to the true limit instead of at a conservative fixed interval → fewer shop visits per flight flown | Airline / OEM finance | Mean wasted life, % of life used, cost per flight cycle |
| 3 | **Right-size spare engines** | Removals are forecast → fewer "just-in-case" spares bought or leased, shorter lease periods | Airline, lessor | Spare-engine lease days (not simulated; qualitative) |
| 4 | **Shop capacity planning** | MRO shops get advance notice of incoming engines | MRO, airline | Planning lead time (flights of warning) |
| 5 | **Route-aware decisions** | Model uses flight conditions → long-haul engines get earlier warnings, short-haul engines are not removed too soon | Mixed-fleet operators | Error and failures per flight class |

Safety (fewer in-flight events) is the most important benefit, but we do not put a dollar figure on it.

## 3. Scenario analysis (toy fleet, hypothetical costs)

### Assumptions (all editable in `06_code/pdm_business.py`)

| Assumption | Value | Basis |
|---|---|---|
| Planned shop visit | USD 2.0 M | Inside reported ranges (narrow-body performance restoration ≈ 0.5–1.5 M excl. LLPs; up to several M with workscope) |
| Unscheduled premium | +40 % | Reported 30–50 % more for unplanned removals |
| Disruption per unscheduled removal | USD 0.25 M | **Purely illustrative** (AOG, replacement capacity, compensation) |
| Lead time to act | 5 flights | Time to book a slot / position a spare |
| Safety constraint | ≤ 2 % failures on tuning engines | "Safety first, then cost" |

### Result 1 — policy comparison (script 01, 60 held-out engines)

| Policy | In-service failures | Life used | Cost per flight vs safety-first fixed interval |
|---|---|---|---|
| Corrective (run to failure) | 100 % | 100 % | **+7 %** |
| Fixed interval, cost-optimal (58 flights) | 18 % ← unacceptable | 87 % | −11 % |
| **Fixed interval, safety-first (47 flights)** — realistic benchmark | 2 % | **71 %** | 0 % (reference) |
| **Predictive (RUL-based)** | **0 %** | **87 %** | **−19 %** |
| Oracle (perfect foresight, ceiling) | 0 % | 92 % | −24 % |

**Reading:** fixed schedules can only be safe by throwing life away (29 % unused here). The predictive policy flies most of that life back while keeping failures at zero; it closes about 80 % of the gap between the safe schedule and perfect foresight.

### Result 2 — accuracy is a business KPI (script 01 sensitivity, mean of 5 runs)

| Model error (spread as % of true RUL) | Saving vs safety-first fixed interval |
|---|---|
| 5 % | ≈ 22 % |
| 15 % | ≈ 20 % |
| 25 % | ≈ 12 % |
| 35 % | ≈ −7 % (worse than the schedule) |
| 50 % | ≈ −53 % |

**Reading:** the savings are robust to the unscheduled premium (20 % vs 60 % changes little) but **not** to model error. A poor model forces such a wide safety margin that a simple schedule is cheaper. → This justifies an accuracy target in our success criteria.

### Result 3 — same RMSE, different money (script 02)

Three models with RMSE ≈ 6.5 flights under the same rule (remove at predicted RUL ≤ 10): the optimistic model let **68 %** of engines fail; the cautious and unbiased ones had **0 %** failures. → We select models on asymmetric and business KPIs, not on RMSE alone.

### Result 4 — real trained model (script 03, Random Forest, 20 test engines)

Trigger tuned on validation engines = 5 flights lead time + 7 flights buffer. On untouched test engines: **0 failures, 89 % of life used, −17 % cost per flight** vs safety-first fixed interval (75 % of life used).

### Result 5 — Task 7 shortlist (script 05, 30 test engines)

| Model | Test RMSE (flights) | Late predictions | Cost/flight vs safe fixed interval | Test failures |
|---|---|---|---|---|
| Age-based baseline (= how a schedule thinks) | 7.7 | 62 % | 0 % | 3 |
| Ridge regression | 5.9 | 61 % | −10 % | 1 |
| Random Forest | 5.1 | 59 % | −12 % | 4 |
| Gradient boosting | 5.2 | 58 % | −12 % | 3 |
| Gradient boosting, cautious (q = 0.3) | 5.5 | **37 %** | **−13 %** | 2 |

**Honest reading:** all ML models beat both baselines on accuracy and cost. But triggers tuned to ≤ 2 % failures on validation engines did not fully hold on test engines (2–4 of 30 failed; the safety-first schedule also had 3). With few engines, thresholds are uncertain → our design adds margin and favours the cautious model (see Task 7 docs).

### Result 6 — N-CMAPSS simulated test histories (Task 9, added 3 Dec 2026)

Results 1–5 come from the toy fleet. The same cost model on the seven real held-out N-CMAPSS histories gave: linear regression **−22.6 %** cost per flight with 0/7 failures; the selected Lifetime Ridge **+3.0 %** with 5/7 failures; random forest −1.7 % with 4/7. The fixed reference here is a 62-cycle schedule learned from training lifetimes (1/7 failures), not the ≤ 2 % safety-first interval used in the toy runs, so the percentages are not directly comparable. The direction of the toy result held for the cautious model; the toy ranking of models did not. [Business impact](../../docs/14-task9-business-impact.md)

## 4. From scenario to a company: the savings formula

Because N-CMAPSS uses accelerated ageing, absolute dollars per cycle do not transfer. The *structure* of the saving does. For a real operator:

```
Annual saving ≈  R × [ Δp_fail × (C_premium + C_disruption) ]        (lever 1: avoided surprises)
              +  R × C_shopvisit × (1 − L_fixed / L_pred)              (lever 2: fewer shop visits per flight)
              +  Δspares × C_spare_per_year                            (lever 3: spares)

R            removals per year in the fleet
Δp_fail      reduction in probability that a removal is unscheduled
L_fixed/pred average share of life used under fixed vs predictive policy
```

**Worked illustration (hypothetical operator, labelled assumptions):** 20 engine removals per year, shop visit USD 2.0 M, life used rises from 71 % to 87 % (script 01).
Lever 2 alone: 20 × 2.0 M × (1 − 0.71/0.87) ≈ **USD 7.4 M per year** of shop-visit spend avoided for the same flying. Even if a real model only recovered a quarter of that improvement, the order of magnitude (low single-digit millions per year) would be large relative to the cost of a data-science team.

> ⚠️ Present this as *"what the method could be worth under stated assumptions"*, never as a measured result.

## 5. What we can and cannot claim

| We CAN say | We CANNOT say |
|---|---|
| "In a transparent scenario model, an RUL-based policy beat fixed intervals by ~17–19 % in cost per flight with no failures." | "Airlines will save 19 %." |
| "The advantage depends strongly on model accuracy; beyond ~30 % error a fixed schedule is cheaper." | "Our model is ready for aircraft." |
| "The method transfers; the absolute numbers do not." | Any figure from N-CMAPSS as a real-world dollar amount. |

## 6. Value proposition (for the slide)

> **For airline maintenance planners who must decide when to remove engines, our RUL model provides an engine-specific, route-aware estimate of remaining flights, turning surprise removals into planned ones and recovering engine life that fixed schedules throw away — evaluated not only on accuracy but on failures avoided, life used and cost per flight.**

---
Sources: see [`../references.md`](../references.md). Scenario code: [`../06_code/`](../06_code/).
