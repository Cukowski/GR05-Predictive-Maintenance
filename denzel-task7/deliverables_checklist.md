# Deliverables checklist — Project Tasks (internal header V12.0) vs. what exists

> **26 November working checklist.** The current repository audit covers the integrated work through Task 9. [Tasks 1–9 progress audit](../docs/08-progress-audit.md)

> **Why this file exists:** We are at 2.0 and want 1.0. The fastest way there is to make sure **every listed deliverable exists, is easy to find, and visibly meets the wording of the task.** This table maps each deliverable to where it lives (main repo or this branch), its status, and the action needed.
>
> **Checked against the actual repository on 26 Nov 2026** (commit `9715584`). Legend: ✔ exists in repo · ◐ new or strengthened in this branch (needs team review) · ☐ still to do
> Note: the task-sheet PDF filenames change (V3.0, V4.0, V6.0, V9.0) but all carry the internal heading **V12.0**; our docs already cite them that way.

---

## Introduction

| Deliverable | Where | Status | Action |
|---|---|---|---|
| Team created; topic/domain approved | README | ✔ | — |
| Glossary of key terms | `docs/glossary.md` + [`glossary.md`](glossary.md) (plain-language, ~90 terms) | ✔ / ◐ | Merge, or link ours from `docs/glossary.md` |
| Initial business understanding | `docs/02-business-case.md` + [`02_business_case/01_problem_domain.md`](02_business_case/01_problem_domain.md) | ✔ / ◐ | Add our theory order and the "early removal" problem |

## Task 1 — Project Definition

| Deliverable | Where | Status | Action |
|---|---|---|---|
| Problem statement (scope, objectives, outcomes, constraints) | `docs/01-project-definition.md`; ours §6–8 | ✔ / ◐ | Use our one-paragraph problem statement on the slide |
| Stakeholders and roles | `docs/01-project-definition.md`; ours §5 | ✔ (roles need team confirmation) / ◐ | Confirm role allocation together |
| Timeline / roadmap with milestones | `docs/01-project-definition.md`, `presentations/milestone/assets/roadmap.png` | ✔ | Extend roadmap to Tasks 7–9 and the final presentation (21 Jan 2027) |
| Success criteria & KPIs | `docs/01`, `docs/02`; [`03_kpis_and_success_criteria.md`](02_business_case/03_kpis_and_success_criteria.md) | ✔ / ◐ | Agree numeric targets S1–S6 |

## Task 2 — Business Case and Dataset

| Deliverable | Where | Status | Action |
|---|---|---|---|
| Business Case Report (value proposition, stakeholder impact, KPIs) | `docs/02-business-case.md`; ours `02_business_case/` | ✔ / ◐ | **Main gap the professor flagged:** add the quantified scenario (script 01), value levers and asymmetric-cost logic |
| Data Inventory & Access Report | `docs/03-data-inventory-access.md`; [`03_data/01_data_inventory_and_access.md`](03_data/01_data_inventory_and_access.md) | ✔ / ◐ | Ours is the reader-friendly version; the repo doc stays the detailed source |

## Task 3 — Data Understanding

| Deliverable | Where | Status |
|---|---|---|
| Exploratory Analysis Notebook (feature table, visualisations, summary stats, quality report) | `notebooks/01-data-understanding.ipynb`, `findings.html`, `reports/results/*.csv` | ✔ |
| Plain-language summary + step log | [`03_data/03_data_understanding_and_steps_log.md`](03_data/03_data_understanding_and_steps_log.md) | ◐ |

## Task 4 — Data Preparation

| Deliverable | Where | Status |
|---|---|---|
| Cleaned dataset, pipeline, feature documentation, versioned raw-vs-processed | `notebooks/02-preprocessing.ipynb`, `docs/06-data-preparation.md`, `reports/results/task4/`, version `task4-v1-f8ab427897d5` | ✔ |

## Task 5 — Initial Descriptive Analysis

| Deliverable | Where | Status | Action |
|---|---|---|---|
| Findings, descriptive report, hypotheses H1–H4 | `notebooks/03-descriptive-analysis.ipynb`, `docs/07-task5-descriptive-analysis.md` | ✔ | — |
| Dashboard | `analysis.html` | ✔ | — |
| Segmentation | Retrospective RUL stages + engine-level comparisons (no clustering) | ✔ (thin) | Optional: add flight-class grouping — supports the flight-profile argument |
| Key insights + storytelling slide | Task 5 report; milestone slides 10–11 | ✔ | Phrase insights in business language ("no universal sensor threshold → one fixed limit cannot fit every engine") |

## Task 6 — Milestone Presentation

| Required content | Where | Status |
|---|---|---|
| All sections, incl. algorithms per student (Selçuk: linear regression, slide 7; Denzel: random forest, slide 12) | `presentations/milestone/` | ✔ presented 19 Nov |
| Clearer theory order + business case | [`04_presentation/`](04_presentation/) | ◐ for the final presentation (21 Jan 2027) |

## Task 7 — Solution Design

| Deliverable | Where | Status |
|---|---|---|
| Model selection (considered & chosen) | [`05_task7_solution_design/01_model_selection.md`](05_task7_solution_design/01_model_selection.md) | ✔ integrated in `docs/09`; 3 Dec notes record what was implemented (linear regression, Lifetime Ridge) |
| System architecture diagram | [`02_system_workflow.md`](05_task7_solution_design/02_system_workflow.md) | ✔ integrated in `docs/09` |
| Evaluation metrics definition | [`03_evaluation_metrics.md`](05_task7_solution_design/03_evaluation_metrics.md) | ✔ applied in Task 9 |
| Experimental plan | [`04_experimental_plan.md`](05_task7_solution_design/04_experimental_plan.md) | ✔ planned-vs-run table added 3 Dec |

The [integrated Task 7 design](../docs/09-task7-solution-design.md) maps all four deliverables and records the current choices.

## Task 8 / Task 9 — 26 November starting points

| Deliverable | Starting point |
|---|---|
| Baselines + models + validation setup | [Fixed-validation baseline runner](../scripts/run_task8_baselines.py); [experimental plan](../docs/09-task7-solution-design.md#experimental-plan) |
| Error analysis ("confusion matrices…") | For regression: per-engine / per-flight-class errors, plus a confusion matrix of **decisions** (removed early / on time / failed) |
| Enhancement log | Template in experimental plan §4; completed as the [Task 9 experiment log](../reports/results/task9/experiment-log.csv), including the added E10 Lifetime Ridge runs |

---

## Follow-up priorities recorded on 26 November

1. **Strengthen `docs/02-business-case.md`** with our value levers, asymmetric-cost logic and the scenario chart (the professor's main criticism).
2. **Adopt the Task 7 design** from this branch as `docs/09-…` and link it from `index.html` / `progress.html` once we agree.
3. **Agree numeric success criteria S1–S6.**
4. **Extend the roadmap** to Tasks 7–9 and the final presentation (21 Jan 2027).
5. **Start Task 8** with the two baselines, then linear regression and random forest.

*Status 3 Dec:* 1, 2 and 5 done; 3 checked against results but not formally agreed with the lecturer; 4 still open for the final presentation. [Consistency audit](../docs/15-consistency-audit-tasks-1-8.md)

## 3 December handoff

The project now has a completed fixed-validation comparison, a frozen enhancement and a held-out evaluation. The evaluation includes per-history and flight-class errors, an alert confusion matrix and simulated booking outcomes. [Task 8 implementation](../docs/10-task8-implementation.md) · [Task 9 evaluation](../docs/13-task9-evaluation-and-enhancement.md)

## AI-use declaration

OpenAI Codex assisted with adding the later handoff and evidence links. [Team AI assistance log](../docs/ai-use-log.md)
