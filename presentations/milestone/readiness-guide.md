# GR05 milestone presentation guide

**Thursday 19 November 2026 · 12:23–12:41 (Berlin time)**

This guide records the milestone route, rehearsal material and the state of the analysis at that point. The project has since completed Tasks 8–9. Task 8 fitted the two references, linear regression and random forest; Task 9 froze Lifetime Ridge as the enhancement. Age baseline led validation (RMSE 8.38); Lifetime Ridge led test (10.56) but its booking rule failed on 5 of 7 test engines; linear regression gave the only clear scenario saving (−22.6 % cost per flight, 0/7 failures). [Current model evaluation](../../docs/13-task9-evaluation-and-enhancement.md) · [Current progress map](../../progress.html)

| Slot | Presenter | Slides | Focus |
| --- | --- | --- | --- |
| 12:23–12:30 | Selçuk Ata Aksoy | 1–7 | Project scope, maintenance theory, business case, project plan, data source and quality, linear regression |
| 12:30–12:37 | Denzel Gregory Pragassa | 8–14 | Raw vs prepared data, split safety, descriptive findings, random forest, evaluation and next steps |
| 12:37–12:41 | Both | 15 | Questions and discussion |

Use the [PowerPoint in Presenter View](GR05-milestone.pptx). The Notes contain the scripts and clock cues, including the handoff at 12:30. The [15-slide PDF](GR05-milestone-short-route.pdf) is the static fallback. Keep [a copy of the scripts](speaker-notes.md) at hand if presenting from PDF. Use slides 16–41 in the [full deck PDF](WS2026_27_IBS6_IA_GR05_Aksoy_Pragassa_MilestonePresentation.pdf) when a question needs more detail.

The illustrated turbine on slide 1 runs for 8 seconds and the reading-to-flight illustration on slide 8 runs for 6 seconds in desktop PowerPoint Slide Show. The slides advance on click. Preview slides 1 and 8 on the presentation machine. [PowerPoint playback guidance](https://support.microsoft.com/en-us/powerpoint/add-an-animated-gif-to-a-slide).

## Lecturer recommendations and slide coverage

The table follows `WS2026_27_IBS6_IA_CommentsMilestonePresentations.pdf` and the V6 task sheet. The 14 speaking slides cover the sequence within the time slot. The appendix supplies the recommended depth, with 10 theory slides and 5 business-case slides across the full deck.

| Focus area | Recommended slides | Slides in the full deck | Evidence |
| --- | ---: | --- | --- |
| Idea, scope and objectives | 2–3 | 1, 16 | [Project definition](../../docs/01-project-definition.md) |
| Tasks, milestones and dates | 1 | 4 | Dated project roadmap |
| Deliverables | 1–2 | 17, summarized live on 4 | [Tasks 1–5 audit](../../docs/08-progress-audit.md) |
| Theoretical background | 10–12 | 2, 18–26 | [Literature notes](../../docs/literature-notes.md) |
| Business understanding | 5–8 | 3, 27–30 | [Business case](../../docs/02-business-case.md) |
| Dataset source and link | 1 | 5 | Clickable dataset and paper links |
| Columns, scales and quality | 5–8 | 6, 31–34 | [Data understanding notebook](../../notebooks/01-data-understanding.ipynb) |
| Preparation and versioning | 3–5 | 8–9, 35 | [Preparation notebook](../../notebooks/02-preprocessing.ipynb) and [manifest](../../reports/results/task4/manifest.json) |
| Descriptive analysis visuals | 5–8 | 10–11, 36–38 | [Task 5 report](../../docs/07-task5-descriptive-analysis.md) and [dashboard](../../analysis.html) |
| One algorithm per presenter | 3–5 | 7, 12–13, 39–40 | Linear regression for Selçuk and random forest for Denzel, with a shared evaluation plan |
| Next steps and timeline | 1 | 14 | Late November, December and January modeling plan |
| Creator, presenter and slide number | Every slide | 1–41 | Visible in each footer |

The charts use the saved analysis outputs. Both modeling slides explain methods we plan to fit. The V6 milestone asks for an algorithm overview. Model scores will come from the later group-separated evaluation.

## The 90-second project explanation

“We are investigating whether sensor and operating data can estimate remaining useful life of simulated aircraft engines. The operating profiles are realistic, but degradation and sensor responses are simulated. Our two local N-CMAPSS subsets contain about 14.16 million readings. We turn those into 1,542 completed-flight entries because our prediction would be made at flight end.

We keep engine histories separate, fit preprocessing on training data only, and exclude hidden simulator health information. A possible cross-subset test-history link led us to quarantine 82 DS02 flights. We now have 574 training, 343 validation and 543 test flights.

Our descriptive analysis finds a negative association between T48 temperature and RUL in all seven training source histories, with correlations between −0.540 and −0.299. Operating context and a small number of engine groups limit what that means. Next we will compare simple constant baselines with linear regression and random forest. We have not yet measured RUL prediction accuracy or business savings.”

Practise this without memorizing every number. Be able to explain why each number matters.

## Numbers to know and what they mean

| Number | Meaning |
|---|---|
| 14,159,058 | Ordered readings across both local HDF5 files |
| 47 | Stored fields across W, X_s, X_v, T, Y, A; not all valid predictors |
| 19 | Dataset-scoped source histories, not proven independent engines |
| 1,542 | Dataset-engine-flight rows |
| 17 | Physical channels retained in the frozen Task 4 version (P2 excluded then) |
| 45 | Numeric candidate features before missingness/source indicators |
| 50 | Finite candidate model columns; 20-column simpler selection available |
| 574 / 343 / 543 / 82 | Training / validation / provided test / quarantine flights |
| 7 / 6 | Training source histories / conservative unit-ID groups |
| 57 | Expected first-flight missing differences across all 19 histories, not raw sensor NaNs |
| 567 | Nonmissing training values per previous-flight difference |
| −0.540 to −0.299 | T48–RUL per-training-history Pearson r |
| +13.62 K | Median paired late-minus-early T48 engine-stage median contrast across 7 histories |

## Likely questions — answers you should understand

**What is a raw row?** One aligned snapshot of flight conditions and sensor responses. Several readings share an engine, flight cycle and RUL label. They are not automatically duplicate errors.

**What is a prepared row?** One completed flight, using its own readings and earlier flights only. Prediction is explicitly at flight end.

**What is X versus y?** X is the allowed input information; y is true historical RUL in cycles. We store them separately so a model cannot read the answer.

**What does RUL zero mean?** The final simulated cycle under the verified convention. RUL equals final observed cycle minus current cycle. That final cycle is known retrospectively and excluded from predictors.

**Which inputs matter?** Physical operating conditions and sensor channels are candidates. T48 shows a descriptive association, but we have not demonstrated which features improve held-out predictions.

**Why not use all 47 fields?** They include the answer, IDs, labels and privileged simulator quantities. More columns can cause leakage, not better learning.

**Is this real failure data?** No. Real flight profiles drive simulated engine degradation and responses. We cannot claim real-world validation.

**What are T48, Nc and Wf?** T48 is total temperature at the high-pressure turbine outlet; Nc is physical core shaft speed; Wf is fuel flow. Prepared units are K, rpm and kg/s.

**What happened to P2?** The older local preprint omitted it, so the frozen preparation excluded it. We have now confirmed its definition in the 2021 journal Table 5: total pressure at fan inlet, psia. It can be reconsidered as a separate feature experiment. The source-definition refresh updates version identity without adding this channel.

**Why summarize by flight?** That matches the prediction point and makes a manageable dataset. It loses transient details and mixes phases, so it is a first representation rather than a universal optimum.

**What did cleaning remove?** No actual selected raw predictor values needed removal in this run. We checked validity and consistency, converted units and handled engineered gaps. We do not manufacture cleaning problems or delete IQR outliers blindly.

**Why missing values if the raw data has no NaNs?** A first-flight change has no previous flight. Three such differences across 19 histories produce 57 legitimate missing feature cells. Training medians and indicators handle them.

**What is scaling?** Subtract a training mean and divide by a training standard deviation so numeric ranges are comparable. It does not isolate degradation or make held-out values follow the training distribution.

**Why engine-based splits?** Random flight/reading splits could share the same history on both sides. All linked engine groups stay in one active split.

**Why quarantine unit 10?** That ID is supplied test in DS01 and development in DS02. Independence is unresolved, so the DS02 development history is retained but excluded from fitting/validation/scoring.

**What did Task 5 validate?** It assessed exploratory hypotheses descriptively. It did not conduct an independent-subject significance test, prove causation, or establish predictive value. Validation was already seen during branch review, so its check is not blinded confirmation.

**Can the RUL-stage groups be model inputs?** No; they require the true target. We use them retrospectively to explain historical patterns, not for deployment.

**Why is temperature higher late in life?** It is consistent with a candidate degradation-related pattern, but changing operating conditions and engine/source composition remain alternatives. We did not isolate a causal effect.

**What about the other sensors?** Their correlations differ; core speed even changes sign across training histories. A universal threshold is not justified. Small pooled delta correlations do not prove the absence of nonlinear predictive information.

**Why linear regression and random forest?** Linear regression is transparent; random forest is a manageable nonlinear comparison. Neither has been fitted here *(as of 19 November; both were fitted in Task 8)*. Both must be compared on the same group-aware protocol against simple constants.

**What is MAE/RMSE?** MAE averages absolute cycle errors; RMSE emphasizes larger errors and remains in cycles. Report per-engine and macro-average errors as well as overall results.

**Have we saved money?** No observed economic outcomes exist. Savings and maintenance consequences remain qualitative scenarios.

**Can this be used on an aircraft?** No operational validation or certification is claimed. This is an offline student experiment.

## Rehearse the handoff and questions

1. Time slides 1–7 and 8–14 in Presenter View. Start the second block at 12:30 and move to slide 15 at 12:37. Use the scripts' per-slide times to include chart pauses and slide changes.
2. Open the PowerPoint and fallback PDF on the presentation machine. Check that you can view Notes and jump to the relevant appendix slides without displaying the script.
3. Keep the local raw and prepared files available if asked. Slide 8 shows their comparison from saved evidence. [Local file locations](../../data/README.md).
4. Review the Q&A cues in slide 15's Notes. To answer a question with evidence, use slides 31–35 for data and preparation or slides 36–40 for findings and models.

## AI-use declaration

GR05 used OpenAI Codex to assist with the milestone guide and its current evidence links. [AI assistance log](../../docs/ai-use-log.md)
