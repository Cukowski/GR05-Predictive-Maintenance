# Milestone presentation — corrected agenda, slide plan and speaker notes

> **Why this file exists:** We already presented, but the professor wants a clearer business case and theoretical background. This file gives an agenda in a **logical order**: anyone opening it sees first *why* the problem matters (theory and business), then *what data* we have, then *how* we plan to solve it. Use it to rework the slides and to rehearse.
>
> **Supports:** Task 6 (all required sections, checked against Project Tasks V12.0), Task 7 preview.
>
> **Timing guide:** ~20 minutes + questions. Speaker split (D = Denzel, S = Selçuk) is a suggestion.

---

## The agenda at a glance (put this on slide 2)

| # | Section | Question answered for the audience | Min | Who |
|---|---|---|---|---|
| 1 | **Introduction** | What are we doing, how, and when? | 3 | S |
| 2 | **Business case — theoretical background** | Why does remaining useful life matter, in theory and in money? | 5 | D |
| 3 | **Dataset** | What data do we have, what did we learn, how did we prepare it? | 5 | S |
| 4 | **Initial descriptive analytics** | What do the data already show? | 2 | S |
| 5 | **ML algorithms** | Which methods will we use, and why do they fit? | 3 | D + S |
| 6 | **Solution plan & next steps** | How will a prediction become a decision, and what happens until the end? | 2 | D |

**Logic of the order:** *problem → theory → money → data → evidence → method → plan.* Every section answers a question that the previous one raises.

---

## Section 1 — Introduction (Task 6: "Explain project ideas, scope and objectives / Visualize tasks and timelines incl. milestones / Describe deliverables")

| Slide | Content | Speaker note |
|---|---|---|
| 1 | Title, team, roles (stakeholder, project manager, data engineer, analyst) | "We are GR05: Selçuk and Denzel. We play four roles between us; the 'stakeholder' is an airline maintenance planner." |
| 2 | Agenda (table above) | "We go from problem to plan." |
| 3 | **Problem in one sentence + project idea** | "Engines are removed either too early, wasting life, or too late, causing expensive surprises. We estimate how many flights each engine has left." |
| 4 | **Scope & objectives** — in/out of scope; SMART objective: *"By the end of the semester, build and evaluate RUL regression models on N-CMAPSS DS01 + DS02 that beat simple baselines on MAE/RMSE and NASA score, and assess their value with a safety-first decision rule."* | Mention constraints: simulated data, two students. |
| 5 | **Method: CRISP-DM** — six phases; map of Tasks 1–9 onto phases; "we are here" marker at Modeling | See [`../01_crisp_dm/`](../01_crisp_dm/CRISP-DM_explained.md). Give one real loop we made (unit-10 quarantine). |
| 6 | **Gantt chart with milestones** (Tasks 1–9, milestone presentation, final submission) | Highlight the milestone we are at and the critical path to Task 9. |
| 7 | **Deliverables summary** — one line per task with status ✔ / in progress | Use [`../deliverables_checklist.md`](../deliverables_checklist.md). |

## Section 2 — Business case: theoretical background (Task 6: "Explain theoretical background of business case and business understanding")

Order matters — each slide builds on the previous:

| Slide | Theory building block | Content | Speaker note |
|---|---|---|---|
| 8 | **2.1 Maintenance strategies** | Reactive → preventive (fixed interval) → condition-based → predictive; one line strength/weakness each | "Predictive maintenance uses the actual condition of *this* engine, not fleet averages." |
| 9 | **2.2 Prognostics & RUL** | Definition: RUL = flights left until end of life; prognostics = predicting it; PHM | "One flight cycle = one take-off and landing." |
| 10 | **2.3 Engine maintenance economics** | MRO ≈ USD 104 bn (2024), ≈ 11.5 % of airline operating cost; engines ≈ 50 % of MRO; shop visits cost millions; unplanned +30–50 %; shop visits can take months | "This is why engines are the right target." Cite IATA (2026). |
| 11 | **2.4 The dilemma** | Too early vs too late diagram; costs are asymmetric | "Being late is far worse than being early — remember this, it drives our metrics." |
| 12 | **2.5 Hidden cost: engines removed/bought before full degradation** | Early removals, early spare purchase/lease, LLP stub life; flight-profile effect | "A flight cycle is not a fair clock: long-haul cycles wear more." |
| 13 | **2.6 Value proposition & stakeholders** | Five value levers; stakeholder table (planner, finance, MRO, OEM under power-by-the-hour, lessor, safety) | Use [`../02_business_case/02_value_and_savings.md`](../02_business_case/02_value_and_savings.md). |
| 14 | **2.7 KPIs & success criteria** | Two layers: model KPIs (MAE, RMSE, NASA score, late rate) and business KPIs (failures, wasted life, cost per flight); targets S1–S6 | "We will not judge a model on RMSE alone." |
| 15 | **2.8 Scenario evidence** (optional, strong) | Script 01 chart: predictive ≈ 19 % cheaper per flight than a safety-first schedule, 0 failures; sensitivity: savings vanish beyond ~30 % error | Say: "toy fleet, hypothetical costs, relative results." |

## Section 3 — Dataset (Task 6: "Describe data and list results of EDA / Describe steps to prepare dataset / List difference between raw and preprocessed data")

| Slide | Content | Speaker note |
|---|---|---|
| 16 | **How N-CMAPSS was made** — real flight routes + NASA's non-linear engine model + wear model; why simulated | Denzel's notes: non-linear model; fault onset depends on flight profile (cycles 19 / 24 / 36). See [`../03_data/02_how_the_data_was_made.md`](../03_data/02_how_the_data_was_made.md). |
| 17 | **Data inventory** — source, licence CC0, HDF5, 6 blocks, DS01 + DS02, 19 engines, 14.2 M readings, constraints | [`../03_data/01_data_inventory_and_access.md`](../03_data/01_data_inventory_and_access.md) |
| 18 | **EDA results** — data quality (0 missing/impossible), sensor trends vs RUL, flight-class differences, unit-10 conflict | From `findings.html` |
| 19 | **Preparation steps** — pipeline diagram: convert units → summarise per flight → backward-only features → fill & flag gaps → encode & scale on training only → split by engine → version | "Before a model learns, we decide what it may see." |
| 20 | **Raw vs processed table** | [`../03_data/03_data_understanding_and_steps_log.md`](../03_data/03_data_understanding_and_steps_log.md) §4 — both files are available, as the task requires |

## Section 4 — Initial descriptive analytics (Task 6: "Visualize initial descriptive analytics")

| Slide | Content | Speaker note |
|---|---|---|
| 21 | Dashboard-style visuals: RUL distribution; life length by flight class; key sensor (T48) mean vs RUL by flight class; correlation of features with RUL; segmentation by flight class | Use `analysis.html`: H1 — T48–RUL correlation negative in 7/7 training histories (−0.54 to −0.30); late-minus-early T48 median +13.6 K; H4 — Nc relationship changes sign → no universal threshold. Business line: "one fixed limit cannot fit every engine." |
| 22 | **Data storytelling slide** — one chart, one sentence | e.g. "Long-haul engines reach end of life in fewer flights — a fixed interval in cycles cannot be fair to all routes." |

## Section 5 — ML algorithms (Task 6: "overview of ML algorithms used, per student one ML algorithm")

| Slide | Content | Speaker note |
|---|---|---|
| 23 | **Problem type** — supervised regression; input = 50 flight-level features; output = RUL in flights; baselines first | "Every model must beat a model that knows nothing, and one that only counts flights." |
| 24 | **Algorithm 1 (suggested: Selçuk) — Ridge / linear regression**: how it works (weighted sum + penalty), pros (transparent, fast), cons (cannot model non-linear interactions) | Analogy: "a recipe with fixed weights per ingredient." |
| 25 | **Algorithm 2 (suggested: Denzel) — Random Forest**: many decision trees on random subsets, average their answers; pros (non-linear, interactions, robust, feature importance), cons (cannot extrapolate, larger) | Analogy: "ask 200 experienced planners, each knowing part of the history, and average." Link to non-linear engine model. |
| 26 | **Enhancement candidate — gradient boosting with a cautious (quantile) prediction** | "Predicts a deliberately careful RUL — matches the asymmetric cost." Task 9. |
| 27 | **Why not deep learning (yet)?** — LSTM/CNN are state of the art on N-CMAPSS, but need many trajectories; we have six training groups; less interpretable | Shows we know the literature. |

Matches the milestone deck: slide 34 (Selçuk, linear regression), slide 36 (Denzel, random forest). *3 Dec note: Task 8 implemented ordinary linear regression, not Ridge; for the final presentation add the Task 9 enhancement (Lifetime Ridge) and the business result.*

## Section 6 — Solution plan & next steps (Task 6: "Explain next steps including timeline")

| Slide | Content | Speaker note |
|---|---|---|
| 28 | **System workflow** — data → prediction → decision rule (RUL ≤ lead time + buffer) → planner | "Our output is a recommendation, not just a number." [`../05_task7_solution_design/02_system_workflow.md`](../05_task7_solution_design/02_system_workflow.md) |
| 29 | **Next steps & timeline** — Task 7 (design), Task 8 (baselines → models, validation setup), Task 9 (enhancement, test once, error analysis); risks (few engines, test exposure, simulation gap) | Put dates from our Gantt. |
| 30 | **Key takeaways** (3 bullets) + thank you / questions | 1) Late is costlier than early. 2) The flight profile changes wear. 3) We judge models by decisions, not only by error. |
| Backup | Glossary, references, extra charts (scripts 02–05) | For questions |

---

## Rehearsal checklist

- [ ] Every number on a slide has a source (paper, IATA, our repo) or the label "toy / hypothetical".
- [ ] Each section ends with a one-sentence bridge to the next.
- [ ] Both speakers can explain the dilemma (slide 11) and the raw-vs-processed table (slide 20).
- [ ] Practise the answers in [`qna_preparation.md`](qna_preparation.md).
