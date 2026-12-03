# Task 1 — Project Definition

**Course:** Industrial Analytics · HFU · WS 2026/27<br>
**Group/domain:** GR05 · Manufacturing / Maintenance<br>
**Team:** Selçuk Ata Aksoy and Denzel Gregory Pragassa<br>
**Lecturer:** Prof. Dr. Monika Frey-Luxemburger<br>
**Status, 3 December 2026:** Topic and dataset approved as reported by the team. The project has completed the solution design, model implementation and frozen evaluation. [Tasks 1–9 progress audit](08-progress-audit.md)

## Problem and research question

Unexpected equipment deterioration makes maintenance timing uncertain. The project asks:

**How accurately can classical regression models estimate Remaining Useful Life (RUL) of simulated turbofan engines from operating and sensor data, compared with constant and age-based baselines?**

RUL is a numerical count of remaining flight cycles, not a fault-class label. The selected prediction point is **the end of a completed flight**. A prediction uses that flight's observations and earlier observed flights; it cannot use future measurements, known final lifetime, or simulator-only health state.

## Scope, objectives and constraints

1. Explain N-CMAPSS DS01/DS02 sources, schema, units, scales and quality limitations.
2. Prepare reproducible flight-level features from the two local files, maintaining source identity.
3. Preserve supplied test histories, group equal unit IDs conservatively across subsets, and quarantine DS02 development unit 10 because the same ID is supplied test in DS01.
4. Establish constant and age-based RUL references, then compare linear regression and random forest using development-engine validation.
5. Report errors in cycles, engine-level differences, overoptimistic estimates and limitations.
6. Explain plausible maintenance-planning implications without claiming measured savings or operational suitability.

Tasks 3–5 establish the data and preparation. The integrated representation has 1,542 flight rows, 45 numeric candidates and a 20-column starting set after transformation. Task 7 sets the comparison protocol. Tasks 8–9 compare the two references, linear regression, random forest and one selected enhancement. [Solution design](09-task7-solution-design.md) · [Final evaluation](13-task9-evaluation-and-enhancement.md)

Constraints: two students; few independent engine groups; source/mission shift; simulated degradation and responses; whole-flight phase mixing; unresolved cross-subset identity. Deep learning, production deployment and operational aviation validation are outside the initial scope. No substantial raw dataset is committed to Git.

## Stakeholders and working roles

| Participant / stakeholder | Responsibility / interest | Basis |
|---|---|---|
| Selçuk Ata Aksoy | Proposed coordination, pipeline/reproducibility and linear-regression explanation | Working allocation for progress; team to confirm |
| Denzel Gregory Pragassa | Descriptive-analysis foundation, literature/business explanation and proposed random-forest overview | Task 5 commits establish the analysis foundation; future allocation to confirm |
| Both students | Source checking, interpretation, AI disclosure, joint review, individual understanding and rehearsal | Shared project responsibility |
| Lecturer | Topic/scope feedback and academic assessment | Course context |
| Hypothetical maintenance/reliability/operations users | Lead time, forecast errors and maintenance trade-offs | Business-case stakeholders, not claimed external partners |

These roles do not imply lecturer approval or assert that each person independently authored AI-assisted material. Actual work is traceable through commits and [the AI use log](ai-use-log.md).

## Measurable success criteria

| Criterion | How it is assessed | Current state |
|---|---|---|
| Reproducible input identity | Local raw SHA-256, schema/quality exports, prepared-version manifest | Available |
| Leakage-resistant representation | Flight-end features; no target/hidden health in X; group-separated splits; training-only fitted preparation | Implemented and checked |
| Complete descriptive evidence | Executed notebook, statistics, grouping, charts, documented findings/limits | Available |
| Baseline-relative RUL performance | Compare MAE and RMSE in cycles with both references | Age baseline led fixed validation at 8.38 cycles RMSE. Lifetime Ridge led the five-model test comparison at 10.56 cycles. |
| Engine-level generalization | Per-history errors, macro averages and direction of error | Reported for seven held-out histories, with small-fleet and flight-class limits |
| Business interpretation | Compare booking failures, unused life and cost under explicit scenario assumptions | Reported as an offline simulation in Task 9 |

No numerical MAE/RMSE acceptance threshold has been agreed; none is invented. The research is still informative if a simple model does not outperform its baseline, provided the evaluation and negative result are reported rigorously.

## Project plan and deliverables

| Period / date | Work and evidence | Status |
|---|---|---|
| 15–22 October | Definition, topic approval, business case, dataset access | Documented |
| 22 October | Data understanding notebook and quality evidence | Executed; refreshed for current progress |
| 29 October | Preparation pipeline and local versioned matrices | Implemented; current version recorded in manifest |
| 5–11 November | Denzel's Task 5 draft, review, execution/reporting completion | Available |
| **12 November** | **Progress / Task 6 preparation session** | Historical checkpoint |
| **19 November** | **Milestone presentation** | Submission and presentation files archived |
| 26 November–3 December | Solution design, reference and sensor models, validation and held-out evaluation | Tasks 7–9 documented |
| December–January | Business interpretation and final synthesis | Next project phase |
| **21 January 2027** | **Final presentation**, per lecturer overview | Scheduled in supplied material |

The visual roadmap is in [the milestone assets](../presentations/milestone/assets/roadmap.png); deliverables are mapped individually in [the readiness guide](../presentations/milestone/readiness-guide.md). Future work windows are team planning proposals, not extra lecturer deadlines.

## Method and references

We follow CRISP-DM from business understanding through data understanding, preparation, modeling and evaluation. The evaluation returns to the planner’s decision and its consequences. [Literature notes](literature-notes.md) · [Glossary](glossary.md) · [Decisions](decisions.md) · [References](references.md) · [Business case](02-business-case.md) · [Task audit](08-progress-audit.md)

## AI-use declaration

GR05 used OpenAI Codex to assist with drafting and updating this document. The team is responsible for reviewing the scope and wording. [AI assistance log](ai-use-log.md)
