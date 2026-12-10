# Consistency audit — Tasks 1–8 against the final Task 9 results

**GR05 · Industrial Analytics · HFU · 3 December 2026**<br>
**Requested by:** Denzel Gregory Pragassa, for review with Selçuk Ata Aksoy

This audit compares the earlier project papers with the implemented models and the frozen Task 9 results, and records the corrections made. It covers the work produced before and after AI assistance was used: the team reports in `docs/`, Denzel's Task 7 working folder `denzel-task7/`, the milestone materials in `presentations/milestone/`, the three executed notebooks, the README and the website pages.

**Rule used for every fix.** Papers dated before the result keep their original wording as the historical record. Where a statement no longer matches what was implemented or observed, a clearly marked **3 December note or addendum** is added next to it. Nothing is rewritten so that it appears to have been known earlier. Living documents that already describe the current state (for example `docs/02` and `docs/13`) were only checked.

## 1. Checks run

| Check | Result |
|---|---|
| Every RMSE, MAE and NASA figure in `docs/*.md`, `README.md`, `index.html` and `progress.html` compared with the saved CSVs in `reports/results/task8/` and `task9/` | All matched |
| Internal links in every Markdown file and website page | All resolve |
| Model names, roles, plans and status markers ("planned", "will", "◐", unticked checklists) across Tasks 1–9 | 12 out-of-date or inconsistent statements, fixed with dated notes (section 2) |
| Lifetime Ridge coverage in earlier papers | Added in the companion commit (definition, E10, glossary, Task 8 note) |
| Executed notebooks | Left unchanged, see section 3 |

## 2. Inconsistencies found and how they were handled

| # | Where | What the earlier paper said | What actually happened | Action |
|---|---|---|---|---|
| 1 | `denzel-task7/05_task7_solution_design/01_model_selection.md` §2, §3.1, §3.4; `02_system_workflow.md` diagram | Ridge regression chosen as the Task 8 transparent model (Selçuk) | Task 8 used **ordinary linear regression** with an intercept, matching the milestone deck. Ridge (α = 1, 10) was tested only in Task 9 | Inline 3 Dec notes; diagram label changed to "Linear regression (Ridge tested in Task 9)" |
| 2 | Same file §3.2; `03_data/02_how_the_data_was_made.md` | Random forest recommended as the main model; toy demo ≈ 20 % lower RMSE than linear | On simulated N-CMAPSS histories the ranking reversed. Forest RMSE was 17.01 vs 13.60 on validation and 14.64 vs 12.46 on test. Its booking policy produced four simulated failures in seven test histories. | Dated notes link the N-CMAPSS comparison and distinguish the toy study. |
| 3 | Same file §3.3 | Quantile boosting as the enhancement candidate | Run as `boost_q30_20`; late rate fell (37.9 % → 21.3 %) but RMSE rose to 20.57; not frozen. Lifetime Ridge was frozen instead | Note added |
| 4 | `04_experimental_plan.md` §2 | Grids for E1–E9 (Ridge α grid, RF grid, boosting grid, capping, seeds) | Smaller search: single settings for forest and boosting; **E4 capping and E9 seed stability not run**; E10 added | "Planned vs actually run" table added |
| 5 | `04_experimental_plan.md` §6 | Task 8 definition of done, all unticked | All items delivered, with linear regression in place of Ridge | Ticked, with evidence links |
| 6 | `01_crisp_dm/CRISP-DM_explained.md` | Modeling partly done; Evaluation "Planned" | Tasks 7–9 complete | Status updated with date |
| 7 | `03_data/03_data_understanding_and_steps_log.md` | Log ends at step 14 (Task 7, "this branch") | Tasks 8–9 completed | Step 15 added |
| 8 | `02_business_case/02_value_and_savings.md` | Results 1–5 from the toy fleet only | Task 9 uses seven simulated N-CMAPSS test histories | Result 6 links the Task 9 scenario. Its 62-cycle reference allows zero simulated failures on training; the toy reference allows up to 2%. |
| 9 | `02_business_case/03_kpis_and_success_criteria.md` | S1–S6 "to be agreed" | Not formally agreed with the lecturer, but checked against results | Outcome summary and link added |
| 10 | `deliverables_checklist.md` | Task 7 items "◐"; 26 Nov priorities open | Task 7 integrated in `docs/09`; priorities 1, 2, 5 done | Status updated with date |
| 11 | `04_presentation/qna_preparation.md` C1; `milestone_agenda_and_speaker_notes.md` | Model answers based on the 26 Nov plan (Ridge, quantile boosting) | See rows 1–3 | Status box with the final answer for the January presentation |
| 12 | `presentations/milestone/speaker-notes.md`, `readiness-guide.md` | "We will fit…", "Neither has been fitted here" | Both fitted in Task 8 | Historical-script note and dated qualifier. The 10 December integration moved the note into the speaker-notes generator. |

## 3. Left unchanged on purpose

| Item | Reason |
|---|---|
| Milestone `.pptx`, PDFs and `slide-specification.json` | Submitted on 19 November; `scripts/check_project.py` verifies them against each other |
| Executed notebooks `01`–`03` | Executed evidence for Tasks 3–5. Notebook 03 ends with "next modeling stage: constant baseline, linear regression and random forest", which is what Task 8 did. Editing would require re-execution and change verified outputs |
| `docs/02`, `docs/09`–`14`, `docs/decisions.md` | Already refreshed on 3 December and consistent with the results |
| Toy-fleet results in `denzel-task7/06_code/outputs/` | Illustrative toy results, shown separately from the N-CMAPSS evaluation |

## 4. Open items only the team can settle

1. **Who did what in Tasks 8–9.** `docs/01` still lists working roles "to confirm", and nothing records who built Lifetime Ridge. The lecturer assesses individual contributions, so agree and record this.
2. **Review markers.** `docs/07` ("team review pending") and the README timeline ("team review pending", 29 October) are historical status lines. Remove them only once the review has actually happened.
3. **Success criteria S1–S6.** Decide whether to present them as proposed criteria (current wording) or ask the lecturer to accept them retrospectively.
4. **Experiments not run.** E4 (capping) and E9 (seed stability) can be named as limitations or next steps in the final presentation.
5. **Roadmap.** The milestone roadmap image covers the plan to 19 November; extend it to Tasks 7–9 for the final presentation (26 Nov priority 4).

## AI-use declaration

Claude (Anthropic) assisted Denzel with comparing the documents with the saved results, checking links and figures, and drafting the dated notes. OpenAI Codex assisted with the later integration review. The team is responsible for reviewing the notes before submission. [AI assistance log](ai-use-log.md)
