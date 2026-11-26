# 1 · The problem domain — why engines are removed too early (and sometimes too late)

> **Why this file exists:** The professor's feedback was that our business case was not concrete enough. This file states the business problem in plain language, explains the theory behind it in a logical order, and names who gains what. It is the "Business Understanding" phase of CRISP-DM.
>
> **Supports:** Task 1 (problem statement, scope, stakeholders), Task 2 (business problem/opportunity), Task 6 (Business Case section).
>
> **Read next:** [`02_value_and_savings.md`](02_value_and_savings.md) (how money is saved) → [`03_kpis_and_success_criteria.md`](03_kpis_and_success_criteria.md) (how we measure success).

---

## 1. The problem in one paragraph

An aircraft engine wears a little with every flight. Eventually it must leave the wing for an expensive **shop visit** (overhaul). Today, operators cannot see exactly how much life is left, so they protect themselves with **conservative rules**: remove engines (or modules, or life-limited parts) on fixed schedules, keep **spare engines** bought or leased in advance, and accept that many engines go to the shop **while they still had useful life left**. When the rules are not conservative enough, an engine is removed **unexpectedly**, which is even more expensive and disrupts the airline. **Our project estimates each engine's Remaining Useful Life (RUL) in flight cycles from its sensor data, so that removals and spare engines can be planned just before — but safely before — end of life.**

## 2. Theoretical background, in the order a listener needs it

### 2.1 Four maintenance strategies

| Strategy | Rule | Strength | Weakness |
|---|---|---|---|
| **Reactive / corrective** (run to failure) | Fix it when it breaks | Uses 100 % of life | Unplanned, expensive, unsafe for critical parts |
| **Preventive / time-based** (fixed interval) | Replace after T hours or cycles | Plannable | Ignores actual condition → removes healthy engines, still misses early failures |
| **Condition-based** (CBM) | Act when a measured indicator crosses a limit | Uses actual condition | Reacts late; limits are generic |
| **Predictive / prognostics** (PdM) | Forecast *when* the limit will be reached (RUL) and plan ahead | Plannable *and* condition-aware | Needs data, models, and trust |

Predictive maintenance differs from preventive maintenance because it uses the **actual condition of the specific asset** rather than fleet-average life statistics [Jardine et al., 2006; Lei et al., 2018]. Predicting RUL is called **prognostics** [Goebel et al., 2017].

### 2.2 What RUL means for an engine

**RUL = the number of flight cycles an engine can still fly before reaching its end of life.** One flight cycle = one take-off to landing. In N-CMAPSS, end of life is defined by a health index reaching zero (or 100 cycles), computed from operating margins such as fan/compressor surge margins and the exhaust gas temperature margin (T48) [Arias Chao et al., 2021].

### 2.3 Engine maintenance economics (why this matters financially)

* Airlines spent about **USD 104 billion** on maintenance, repair and overhaul (MRO) in 2024, around **11.5 % of total airline operating costs** [IATA, 2026].
* **Engines are the biggest single block:** engine maintenance rose from 41 % of MRO spend in 2019 to about **50 % in 2024** [IATA, 2026].
* A **shop visit costs millions**: narrow-body performance restorations are reported at roughly USD 0.5–1.5 M and wide-body at USD 3–5 M *excluding* life-limited part replacement [Air Cargo Week, 2025]; full overhauls with life-limited parts can be far higher.
* **Unplanned removals cost more**: about 30–50 % more than planned maintenance, because of emergency logistics and sourcing [Air Cargo Week, 2025], plus the aircraft-on-ground (AOG) disruption.
* **Shop capacity is scarce**: some engine shop visits currently take 200–300 days, forcing airlines to lease replacement engines [Reuters via BNN Bloomberg, 2026]. Planning removals early and accurately has direct value.
* **Engine problems ground aircraft**: in 2024 more than 1,100 aircraft younger than 10 years were in storage, most of them with one engine family affected by inspection campaigns [IATA, 2026].

### 2.4 The core dilemma

```
          remove TOO EARLY                       remove TOO LATE
   ┌─────────────────────────────┐      ┌─────────────────────────────────┐
   │ pay a full shop visit for   │      │ unscheduled removal (+30–50 %)  │
   │ an engine that could have   │      │ aircraft on ground, wet lease,  │
   │ flown longer ("wasted life")│      │ passenger compensation,         │
   │ buy/lease spares too early  │      │ possible safety event           │
   └─────────────────────────────┘      └─────────────────────────────────┘
                 ▲                                     ▲
                 └────── the RUL estimate decides where we land ───────┘
```

The two errors are **not equally expensive** — being late is much worse. This single fact drives our choice of KPIs (asymmetric score, late-prediction rate) and our decision rule (safety buffer). See script `06_code/02_why_rmse_is_not_enough.py`.

## 3. "Engines bought before complete degradation" — the hidden cost we target

Without a reliable RUL, an operator protects itself in three ways, each of which spends money on life that is never used:

1. **Early removal / overhaul.** Engines are sent to the shop on conservative schedules while they could still fly. The unused cycles are paid for but not flown. (In script 01, a safety-first fixed interval used only ~71 % of engine life on average.)
2. **Early spare-engine purchase or lease.** Because removals cannot be predicted, spares are bought or leased "just in case" and earlier than necessary. With shop visits taking months, every unnecessary lease day is direct cost.
3. **Early replacement of life-limited parts ("stub life").** Parts are replaced at a convenient shop visit even if they had cycles left, because the next opportunity cannot be predicted. Engine planning tools explicitly analyse this "stub life" trade-off [Boeing EFPAC].

**Our opportunity:** know the RUL → remove closer to the true limit (minus a safety buffer) → fewer shop visits per flight flown, fewer "just-in-case" spares, and fewer surprise removals.

## 4. Why the flight profile matters (Denzel's technical note)

The N-CMAPSS paper shows that **the onset of abnormal wear depends on the flight profile**: in DS02, a long-haul engine started abnormal degradation at cycle 19, a medium-haul one at cycle 24, and a short-haul one at cycle 36 [Arias Chao et al., 2021, §3.4.3]. Long flights put more energy into the engine per cycle.

**Business meaning:** a flight cycle is **not a fair wear clock**. One fixed interval in cycles for a mixed fleet is *too late* for long-haul engines and *too early* for short-haul engines. In our toy simulation (script 04), one fleet-wide interval wasted ~22 flights per short-haul engine, while the only failures were long-haul engines. An RUL model that sees flight conditions can individualise the decision.

## 5. Stakeholders — who gains what

| Stakeholder | Role in decision | What they gain from RUL estimates |
|---|---|---|
| **Airline fleet / maintenance planner** (primary user) | Schedules removals, books shop slots, positions spares | Earlier warning, fewer surprises, fewer early removals |
| **Airline finance / CFO** | Owns maintenance budget | Lower cost per flight cycle, more predictable cash-out |
| **Engine MRO shop** | Performs shop visits | Advance notice → better capacity and parts planning |
| **Engine OEM** (under power-by-the-hour contracts) | Often carries the shop-visit cost and risk in "pay per flight hour" agreements | Directly profits from longer, safer time on wing |
| **Lessor** | Owns the engine asset | Asset value depends on remaining life; better condition knowledge |
| **Safety / airworthiness function** (CAMO, regulator) | Approves the maintenance programme | Additional evidence; never replaces approved limits |
| **Passengers / operations control** | Affected by disruptions | Fewer cancellations from unscheduled removals |

In our project roles (Task 1), the "stakeholder" role represents the airline maintenance planner.

## 6. Scope

| In scope | Out of scope |
|---|---|
| RUL regression in flight cycles on N-CMAPSS DS01 + DS02 | Real airline data, certification, deployment into a live system |
| Flight-level features from sensors and operating conditions | Simulator-only variables (θ health parameters, X_v virtual sensors) as model inputs |
| Baseline + interpretable and non-linear ML models (Task 7) | Deep learning sequence models (future work) |
| Decision rule + scenario-based cost evaluation (hypothetical, labelled) | Claims of measured savings or operational aviation suitability |
| Error analysis by engine and flight class | Fault-type diagnosis (N-CMAPSS supports it, but it is a different question) |

## 7. Constraints and assumptions

* **Simulated data:** N-CMAPSS is generated by NASA's C-MAPSS simulator, not recorded from failing engines — because real run-to-failure data is rare and confidential [Arias Chao et al., 2021].
* **Accelerated ageing:** simulated engines reach end of life in about 60–100 flights; real engines run thousands of cycles. Absolute numbers do not transfer; relative conclusions and the method do.
* **Few independent engines:** 19 engine histories in DS01 + DS02; our training split has only six conservative groups → strong caution about generalisation.
* **Regulated domain:** any real use would support, not replace, the approved maintenance programme.

## 8. Problem statement (for the slide)

> *"Maintenance planners must decide when to remove each engine without knowing how much life it has left. Conservative fixed rules waste engine life and spare capacity, while late removals cause costly unscheduled events. Using NASA's N-CMAPSS simulated run-to-failure data, we will estimate each engine's remaining useful life in flight cycles from its sensor and flight-condition data, compare transparent and non-linear models against simple baselines, and translate predictions into a safety-first removal rule whose value is assessed with business KPIs."*

---
Sources: see [`../references.md`](../references.md) — Arias Chao et al. 2021; IATA MCX FY2024 report (Jan 2026); Air Cargo Week 2025 articles; BNN Bloomberg/Reuters Aug 2026; Jardine et al. 2006; Lei et al. 2018; Goebel et al. 2017; Boeing EFPAC.
