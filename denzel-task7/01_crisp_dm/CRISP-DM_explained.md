# CRISP-DM — what it is, how it works, and how we use it

> **Why this file exists:** CRISP-DM is the backbone of our project plan. Every course task (Introduction → Task 9) fits into one of its phases. This file explains the method for someone who has never heard of it, and shows where our project is right now.
>
> **Supports:** Task 1 (project plan / method), Task 6 (Introduction section of the presentation), all later tasks (shows where each deliverable belongs).
>
> **Read time:** 8 minutes. Terms in *italics* are explained in [`../glossary.md`](../glossary.md).

---

## 1. In one sentence

**CRISP-DM** (*CRoss-Industry Standard Process for Data Mining*) is a step-by-step recipe for data projects that starts with the **business problem**, not with the data or the algorithm, and loops back whenever we learn something new [1].

## 2. Where it comes from

* Conceived in 1996 by a consortium of DaimlerChrysler (then Daimler-Benz), SPSS, NCR and the Dutch insurer OHRA, partly funded by the European Commission.
* Version 1.0 published in August 2000 as the *"CRISP-DM 1.0 Step-by-step data mining guide"* [1].
* It was built from practitioners' real project experience, not from theory, which is why it is still the most widely used process model for analytics and data-science projects [2].

## 3. The six phases (plain language)

```mermaid
flowchart LR
    BU[1 Business<br>Understanding] <--> DU[2 Data<br>Understanding]
    DU --> DP[3 Data<br>Preparation]
    DP <--> MO[4 Modeling]
    MO --> EV[5 Evaluation]
    EV --> DE[6 Deployment]
    EV -. "business goal not met?" .-> BU
    DE -. "new questions" .-> BU
```

| # | Phase | The question it answers | Typical outputs (CRISP-DM 1.0) |
|---|-------|------------------------|--------------------------------|
| 1 | **Business Understanding** | *What problem are we solving, for whom, and how will we know we succeeded?* | Business objectives, situation assessment (resources, constraints, risks, costs & benefits), data-mining goals, success criteria, project plan |
| 2 | **Data Understanding** | *What data do we have, is it any good, and what does it already tell us?* | Initial data collection report, data description, exploration report, data quality report |
| 3 | **Data Preparation** | *How do we turn raw data into a clean, fair table a model can learn from?* | Selected, cleaned, constructed (engineered), integrated and formatted data + documentation |
| 4 | **Modeling** | *Which techniques fit, how do we test them fairly, and what do they produce?* | Modelling technique + assumptions, test design, trained models, model assessment |
| 5 | **Evaluation** | *Does the best model actually meet the BUSINESS goal from phase 1?* | Assessment against business success criteria, review of the process, decision on next steps |
| 6 | **Deployment** | *How would the result be used, monitored and maintained?* | Deployment plan, monitoring & maintenance plan, final report, project review |

## 4. How it works — three ideas that matter

1. **Business first, and business last.** Phase 1 defines success in business terms (for us: fewer in-service failures, less wasted engine life, lower cost per flight). Phase 5 checks the model against *those* criteria — not only against RMSE. This is exactly the professor's point about our business case.
2. **It is a loop, not a waterfall.** The phase order is not strict; moving back and forth is normal and expected [2]. The arrows show the most frequent dependencies. A finding during data understanding often changes the business question or the preparation steps.
3. **Every phase leaves documentation behind.** That is why our repository keeps reports, notebooks and a version manifest: anyone can trace a number back to the decision that produced it.

## 5. How the course tasks map onto CRISP-DM

| CRISP-DM phase | Course task(s) (Project Tasks V12.0) | Our main deliverables | Status* |
|---|---|---|---|
| 1 Business Understanding | Introduction, **Task 1** Project Definition, **Task 2** Business Case | Glossary, problem statement, roles, Gantt, success criteria & KPIs, Business Case Report | Drafted; strengthened in [`../02_business_case/`](../02_business_case/) |
| 2 Data Understanding | **Task 2** Data Inventory & Access, **Task 3** Data Understanding, **Task 5** Initial Descriptive Analysis | Data Inventory & Access Report, EDA notebook (`findings.html`), descriptive dashboard | Done (`findings.html`, `analysis.html`); reader-friendly summary in [`../03_data/`](../03_data/) |
| 3 Data Preparation | **Task 4** Data Preparation | `preparation.html`, `notebooks/02-preprocessing.ipynb`, `docs/06-data-preparation.md`, version `task4-v1-f8ab427897d5` | Done |
| *(checkpoint)* | **Task 6** Milestone Presentation | Slides | Done; agenda reworked in [`../04_presentation/`](../04_presentation/) |
| 4 Modeling | **Task 7** Solution Design, **Task 8** Implementation | Model selection, architecture, metrics, experimental plan, baseline + models | Done (3 Dec): Task 7 in [`../05_task7_solution_design/`](../05_task7_solution_design/) and [`docs/09`](../../docs/09-task7-solution-design.md); Task 8 in [`docs/10`](../../docs/10-task8-implementation.md) |
| 5 Evaluation | **Task 9** Evaluation & Enhancement | Validation report, enhancement log, test report, error analysis | Done (3 Dec): [`docs/11`–`14`](../../docs/13-task9-evaluation-and-enhancement.md) |
| 6 Deployment | (not a graded task) | Deployment *concept*: how a maintenance planner would use the output | Concept in Task 7 workflow |

\* Status as understood by Denzel on 26 Nov 2026 — confirm with Selçuk.

## 6. Evidence that we really used CRISP-DM (not just named it)

The professor will be more convinced by **loops we actually made** than by the diagram. Examples from our project:

| Loop | What happened | Phases involved |
|---|---|---|
| Unit-10 conflict | During data understanding we found that ID 10 is a *test* engine in DS01 but a *development* engine in DS02. Because we cannot prove they are independent, we went back and changed the preparation: DS02 unit 10 (82 flights) is quarantined from training, validation and scoring. | 2 → 3 |
| "No peeking into the future" | The business situation (a planner only knows past flights) became a preparation rule: only backward-looking features, scaling fitted on training data only, RUL kept separate from inputs. | 1 → 3 |
| Hidden simulator variables | The data contains health parameters (θ) and virtual sensors (X_v) that no real airline can measure. Business realism → they are excluded from model inputs. | 1 → 2 → 3 |
| Asymmetric cost → metrics | Business understanding (late removal is far costlier than early) changed the modelling plan: we add NASA's asymmetric score, a late-prediction rate and a cost simulation to RMSE/MAE. | 1 → 4 → 5 |
| Flight profile | Reading how N-CMAPSS was validated showed that fault onset depends on the flight profile. This changes evaluation: errors will be reported per flight class. | 2 → 5 |

## 7. Where are we now?

We have completed phases 1–3 (Tasks 1–5) and the milestone presentation. **We are entering phase 4 (Modeling) with Task 7.** Before Task 8 starts, phase 1 outputs (success criteria, KPIs) are being made sharper so that phase 5 can check them.

## 8. One limitation worth mentioning

CRISP-DM was written in 2000 and says little about modern concerns such as model monitoring over time, data versioning or responsible AI. We cover these partly ourselves: dataset versioning with checksums (Task 4), an AI-use disclosure (`docs/ai-use-log.md`), and a monitoring idea in the deployment concept. IBM's ASUM-DM (2015) is one extension that adds project-management detail [2].

---

### References
[1] Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide.* CRISP-DM Consortium / SPSS.
[2] Wirth, R., Hipp, J. (2000). CRISP-DM: Towards a standard process model for data mining. *Proc. 4th Int. Conf. on the Practical Applications of Knowledge Discovery and Data Mining*, 29–39. — and Shearer, C. (2000). The CRISP-DM model: the new blueprint for data mining. *Journal of Data Warehousing*, 5(4), 13–22.

Full list: [`../references.md`](../references.md)
