# Tasks 1–9 — Project evidence and progress audit

**Evidence through 3 December 2026.** The 12 November progress session and 19 November milestone preceded model fitting. Tasks 8 and 9 now have development scores, a frozen test comparison and a planning simulation. The lecturer's overview schedules the final presentation for **21 January 2027**.

This map follows Project Tasks V9.0, pp. 1–3, and the lecturer-supplied ChatGPT and Claude handouts on CRISP-DM Modeling and Evaluation. The next phase is business-impact synthesis and final presentation preparation.

| Requirement | Evidence | What it covers |
| --- | --- | --- |
| Introduction | [Team, domain, glossary and source register](../docs/glossary.md) | Project terms and source limits documented. |
| Task 1 | [Project definition](../docs/01-project-definition.md) | Scope, working roles, success criteria and milestones. |
| Task 2 · Business | [Business case](../docs/02-business-case.md) | Booking decision, stakeholder needs and scenario outcomes. |
| Task 2 · Data | [Data inventory and access](../docs/03-data-inventory-access.md) | Where the two NASA files came from and how to check you have the same copies. |
| Task 3 | [Data understanding](../notebooks/01-data-understanding.ipynb) | What each reading means and how we checked for missing or inconsistent values. |
| Task 4 | [Data preparation](../docs/06-data-preparation.md) | How we summarised each flight and kept related engines together. |
| Task 5 | [Descriptive analysis](../docs/07-task5-descriptive-analysis.md) | How temperature varied as engines approached the end of their useful life. |
| Task 6 | [Milestone presentation](../presentations/milestone/GR05-milestone.pptx) | Editable deck and speaker notes from 19 November. |
| Task 7 | [Solution design](../docs/09-task7-solution-design.md) | Which forecasts to compare and how to judge whether they help a planner. |
| Task 8 | [Model implementation](../docs/10-task8-implementation.md) | How we built two simple forecasts and two that use sensor readings. |
| Task 9 | [Validation and enhancement](../docs/11-task9-validation-analysis.md) | How we compared eleven options and chose the rules before the final test. |
| Task 9 | [Final test](../docs/13-task9-evaluation-and-enhancement.md) | How five forecasts performed on different engines and when the warnings came too late. |
| Task 9 | [Business impact](../business.html) | What each plan cost per flight under our assumptions. |

The business-impact report provides the monetary breakdown. The consistency audit tracks how the earlier papers were reconciled with the final results. [Business impact](14-task9-business-impact.md) · [Consistency audit](15-consistency-audit-tasks-1-8.md)

## What the evidence shows

- DS01 and DS02 contain 14,159,058 raw readings, 1,542 completed-flight rows and 19 dataset-scoped histories. Version `task4-v1-f8ab427897d5` assigns 574 flights to training, 343 to validation, 543 to test and 82 to quarantine.
- Task 5 found T48–RUL correlations between -0.540 and -0.299 in seven training histories. Operating conditions and repeated observations limit interpretation. [Descriptive evidence](07-task5-descriptive-analysis.md)
- The age baseline scored **8.38 cycles RMSE** on fixed validation. The selected enhancement scored **10.56 cycles RMSE** on the held-out test. Its frozen booking policy recorded **5 simulated failures in 7 histories**. [Test metrics and error analysis](12-task9-test-evaluation.md)
- The planning results use hypothetical costs and lead times. Operational maintenance records and an independent fleet would be needed to estimate actual safety and cost outcomes. [Business case](02-business-case.md)

## Reproduce and verify

Use the local Task 4 version for model reproduction and the same environment recorded in the [frozen selection](../reports/results/task9/selection.json).

```bash
python scripts/run_task8_task9.py develop
python scripts/run_task8_task9.py evaluate
python scripts/build_task9_figures.py
python scripts/check_project.py --raw-hashes --write-report
python scripts/build_progress_report.py
```

The development step recreates the saved models and selection. The evaluation step verifies the locked configuration and bundle before using test labels. The project checker also verifies the saved model scores against recorded predictions. Use `--skip-local-data` to review tracked evidence from a clone without the local HDF5 and processed files. [Setup and source provenance](../data/README.md)

Last automated check at 2026-12-10T09:59:44.012782+01:00 with status **passed**. See the [machine-readable results](../reports/results/progress_check.json).

## AI-use declaration

GR05 used OpenAI Codex to assist with updating this audit and generating the evidence page. The audit links to versioned outputs and the accompanying reports. The team is responsible for reviewing the project interpretation and submitted wording. [AI assistance log](ai-use-log.md)
