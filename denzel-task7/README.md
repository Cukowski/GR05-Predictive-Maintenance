# GR05 · Denzel's Task 7 work — start here

**Branch:** `Task-7-Denzel-work` · **Author:** Denzel Gregory Pragassa (SG) · **For:** Selçuk Ata Aksoy and anyone reviewing GR05 · **Date:** 26 November 2026
**Course:** IBS6 Industrial Analytics, HFU, WS 2026/27 · Prof. Dr. Monika Frey-Luxemburger

> This folder adds documentation and code **only**. It does not change the website (`index.html`, `findings.html`, `preparation.html`) or any existing file — we will discuss those changes together first.

---

## The project in 60 seconds (no ML knowledge needed)

**The problem.** Aircraft engines wear a little every flight. Operators cannot see exactly how much life is left, so they remove engines on cautious fixed schedules — paying for life that was never used — and still get expensive surprise removals when an engine wears faster than expected.

**What we do.** Using NASA's N-CMAPSS dataset — simulated engines flying real flight routes until they fail — we teach computer models to estimate each engine's **Remaining Useful Life (RUL)**: how many flights it has left.

**Why it matters.** Engines are the largest share of airline maintenance spending. If planners know the RUL, they can remove engines just before — but safely before — end of life, book workshop slots and spare engines in time, and avoid surprises.

**How we judge success.** Not only "how accurate is the model?" but "what happens if a planner follows it?": fewer failures, less wasted engine life, lower maintenance cost per flight. Being **late** is much worse than being **early**, so our metrics punish late predictions more.

**Honest limits.** The data is simulated, with accelerated ageing (~60–100 flights instead of thousands of cycles). Our cost figures are labelled scenarios. The method transfers; the dollar amounts do not.

---

## Reading order

| Step | Read | Time | What you get |
|---|---|---|---|
| 1 | [`01_crisp_dm/CRISP-DM_explained.md`](01_crisp_dm/CRISP-DM_explained.md) | 8 min | Our method, and where every task fits |
| 2 | [`02_business_case/01_problem_domain.md`](02_business_case/01_problem_domain.md) | 10 min | The problem, theory, stakeholders, scope |
| 3 | [`02_business_case/02_value_and_savings.md`](02_business_case/02_value_and_savings.md) | 8 min | How money is saved — with reproducible scenario numbers |
| 4 | [`02_business_case/03_kpis_and_success_criteria.md`](02_business_case/03_kpis_and_success_criteria.md) | 6 min | KPIs and measurable targets |
| 5 | [`03_data/01_data_inventory_and_access.md`](03_data/01_data_inventory_and_access.md) | 6 min | Sources, formats, access, constraints (Task 2 report) |
| 6 | [`03_data/02_how_the_data_was_made.md`](03_data/02_how_the_data_was_made.md) | 7 min | Non-linear engine model, flight-profile effect |
| 7 | [`03_data/03_data_understanding_and_steps_log.md`](03_data/03_data_understanding_and_steps_log.md) | 6 min | Findings, step log, raw vs processed |
| 8 | [`05_task7_solution_design/`](05_task7_solution_design/) (4 files) | 15 min | Task 7: model selection, architecture, metrics, experiments |
| 9 | [`06_code/README.md`](06_code/README.md) | 5 min | Code that proves the business points + figures |
| 10 | [`04_presentation/`](04_presentation/) | 10 min | Reworked agenda + speaker notes + Q&A prep |
| ref | [`glossary.md`](glossary.md) · [`references.md`](references.md) · [`deliverables_checklist.md`](deliverables_checklist.md) | — | Terms · sources · what's missing for the grade |

**In a hurry before a presentation?** Read the Q&A file, look at the four figures in `06_code/outputs/` (01, 02, 03, 04), and skim the deliverables checklist.

## Folder map

```
denzel-task7/
├── README.md                          ← you are here
├── 01_crisp_dm/                       method (CRISP-DM) and task mapping
├── 02_business_case/                  problem domain · value & savings · KPIs   (Tasks 1–2)
├── 03_data/                           data inventory · how N-CMAPSS was made · findings & step log   (Tasks 2–4)
├── 04_presentation/                   agenda & speaker notes · Q&A preparation   (Task 6)
├── 05_task7_solution_design/          model selection · system workflow · metrics · experimental plan   (Task 7)
├── 06_code/                           runnable scripts + outputs that back the business case
├── glossary.md                        plain-language definitions
├── references.md                      all sources, with what each is used for
└── deliverables_checklist.md          V12.0 deliverables → location → status → action
```

## Five key messages

1. **Late is far more expensive than early** → asymmetric metrics, a safety buffer, and a cautious model option.
2. **The value is in the decision, not the prediction** → we simulate what a planner would do with each model.
3. **A flight cycle is not a fair wear clock** → fault onset depends on the flight profile (N-CMAPSS: cycles 19 / 24 / 36 for long / medium / short-haul examples), so RUL must be engine- and route-specific.
4. **Sensors respond non-linearly to flight conditions and wear** → keep flight-condition features and include a non-linear model.
5. **Accuracy is a business KPI** → in our scenario model, savings of ~20 % vs a safety-first schedule disappear when model error exceeds ~30 %.

## Status and open items for Selçuk

* ✔ Checked against the repo (commit `9715584`): the model choice matches `docs/01` and the milestone deck (Selçuk: linear regression, Denzel: random forest). No Task 7 document existed yet — this branch provides one.
* ☐ Original NASA-vs-Kaggle version match is still unproven (already flagged in `docs/03`).
* ☐ Run `06_code/05_task7_model_comparison.py` on our real Task 4 CSVs (instructions in `06_code/README.md`).
* ☐ Agree on success-criteria targets S1–S6.
* ☐ Decide what (if anything) should move into the website — not changed in this branch.

## Disclosure

Parts of this branch (drafting, code, literature search) were prepared with AI assistance (Claude, Anthropic) and reviewed by Denzel. Add to `docs/ai-use-log.md` when merging.
