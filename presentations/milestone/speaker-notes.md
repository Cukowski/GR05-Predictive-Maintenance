# GR05 milestone speaker scripts

**Thursday 19 November 2026 · 12:23–12:41 (Berlin time)**

Selçuk speaks from 12:23 to 12:30 on slides 1–7. Denzel speaks from 12:30 to 12:37 on slides 8–14. Keep slide 15 on screen from 12:37 to 12:41 for questions. Slides 16–41 support questions and follow-up.

> **Historical script, kept as delivered on 19 November.** Statements such as "we will fit" describe the plan at that date. Task 8 fitted the two references, linear regression and random forest; Task 9 froze Lifetime Ridge as the enhancement. Age baseline led validation (RMSE 8.38); Lifetime Ridge led test (10.56) but its booking rule failed on 5 of 7 test engines; linear regression gave the only clear scenario saving (−22.6 % cost per flight, 0/7 failures). [Final evaluation](../../docs/13-task9-evaluation-and-enhancement.md) · [Business impact](../../docs/14-task9-business-impact.md)

Slide times include a brief pause and slide change. The notes include the same word-for-word scripts as PowerPoint. Read the script text and use the clock cues to guide your delivery.

| Slides | Presenter | Slot | Script length | Average over the slot |
| --- | --- | --- | ---: | ---: |
| 1–7 | Selçuk Ata Aksoy | 12:23–12:30 | 760 words | 109 words/min |
| 8–14 | Denzel Gregory Pragassa | 12:30–12:37 | 762 words | 109 words/min |
| 15 | Both | 12:37–12:41 | Q&A prompts | — |

## Slide 1 · Estimating engine life after each flight

**Selçuk Ata Aksoy · 12:23:00–12:23:45  ·  0:45**

Good afternoon. We are Selçuk Ata Aksoy and Denzel Gregory Pragassa, and our project is about predictive maintenance for aircraft engines. We ask whether the operating conditions and sensor readings available at the end of a flight can help estimate how many flight cycles an engine has left. We call that number remaining useful life, or RUL. We will show the maintenance problem, our evidence, and how we plan to compare two regression methods.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 2 · From condition monitoring to prognosis

**Selçuk Ata Aksoy · 12:23:45–12:24:50  ·  1:05**

Reactive maintenance responds after a fault occurs. Preventive maintenance acts at a planned interval. Predictive maintenance uses information about the asset and its history to estimate when attention may be needed. Diagnosis asks about present condition. Prognosis, our focus, asks what may happen in the future.

Here, the target is a number. In the example on the slide, an engine reaches simulated end of life on cycle one hundred. At cycle thirty the recorded answer is seventy remaining cycles. We can calculate that answer when we have the complete historical record. During a future prediction, the final cycle would be unknown. The model would only see information available through the completed flight.

Evidence: Arias Chao et al. (2021), Data 6(1), 5. https://doi.org/10.3390/data6010005

## Slide 3 · Forecast errors affect maintenance planning

**Selçuk Ata Aksoy · 12:24:50–12:25:50  ·  1:00**

A maintenance planner needs enough lead time to schedule an intervention. A reliability engineer also needs to know where the forecast is unreliable. If a forecast gives an engine too many cycles, someone might delay a check. If it gives too few, the team might schedule work earlier than needed and lose useful operating time.

Our first success criterion is a fair comparison with a simple reference forecast, using errors measured in flight cycles. We will also look at individual engines and at how often the model is too optimistic. The dataset gives us simulated lifetimes and measurements. The impact on maintenance costs and downtime remains a business hypothesis.

Evidence: GR05 Task 2 Business Case Report, docs/02-business-case.md.

## Slide 4 · What we have delivered for the milestone

**Selçuk Ata Aksoy · 12:25:50–12:26:35  ·  0:45**

The roadmap shows how the work reached this milestone. We first defined the project and its business case. Then we inspected the data, built and checked the preparation pipeline, and explored the resulting flight summaries. The deliverables include the reports, three executed notebooks, the versioned prepared data and the descriptive dashboard. Together they let someone trace a finding back to its input. After the milestone we will fit and evaluate the models, and the final presentation is scheduled for the twenty-first of January.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 5 · Two N-CMAPSS subsets, many readings per flight

**Selçuk Ata Aksoy · 12:26:35–12:27:40  ·  1:05**

We use two subsets of NASA N-CMAPSS, called DS zero one and DS zero two. The links on the slide go to the download and the scientific description. Real flight profiles drive simulated deterioration and sensor responses, with known end points.

One raw reading is a snapshot within a flight. A flight can have thousands of snapshots, and one engine history contains many flights. Across both files we found about fourteen point two million readings, which represent one thousand five hundred forty-two flights and nineteen dataset-scoped histories. The same numeric engine ID can appear in both files. We keep the source in the identity and handle possible related histories carefully when splitting the data.

Evidence: Arias Chao et al. (2021), Data 6(1), 5. https://doi.org/10.3390/data6010005

Open the Kaggle dataset: https://www.kaggle.com/datasets/bishals098/nasa-cmapss-2-engine-degradation
Read the 2021 dataset paper: https://doi.org/10.3390/data6010005

## Slide 6 · Understanding the columns and checking quality

**Selçuk Ata Aksoy · 12:27:40–12:28:55  ·  1:15**

This plot shows operating conditions over one flight. Altitude, speed and throttle change through the mission, so we expect engine measurements to move even over one flight. Of the forty-seven stored fields, operating conditions and physical sensors can supply inputs. Unit ID identifies a history even though it is stored as a number. Flight class is ordered, temperature is a continuous physical quantity, and RUL counts remaining flights. Simulator-only health and the target stay outside the inputs.

We checked array alignment, expected field formats, missing and infinite values, and the consistency of the RUL countdown. The full numeric scan found zero NaNs and infinities. Repeating an engine and flight key is normal because several readings belong to that flight. Duplicate checks covered adjacent records and a sample. We can verify the data structure and labels from these files, while physical accuracy would require an external reference.

Evidence: Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.

## Slide 7 · Linear regression gives an interpretable first model

**Selçuk Ata Aksoy · 12:28:55–12:30:00  ·  1:05**

My proposed algorithm is linear regression. It predicts remaining flight cycles by adding an intercept to a weighted sum of features. During training, the model estimates those weights by minimizing squared errors. For example, it can combine a temperature summary with altitude and throttle, so the prediction can account for several measurements at once.

We can inspect the fitted coefficients. Strongly related features can make individual coefficients unstable, and a linear relationship may be too simple. I will start from the smaller feature set and compare it with a constant prediction learned from the training data. We have prepared the inputs and have model fitting ahead of us. Denzel will explain how we built those inputs and what the descriptive results suggest.

Evidence: https://scikit-learn.org/stable/modules/linear_model.html#ordinary-least-squares (accessed 11 Nov 2026).

## Slide 8 · A prepared row describes one completed flight

**Denzel Gregory Pragassa · 12:30:00–12:31:05  ·  1:05**

Thanks, Selçuk. This example shows the first flight for unit one in DS zero one. The raw file contains almost forty-five hundred readings for that flight. In the prepared row, you can see the same mean temperature converted from Rankine to Kelvin, and the historical label of ninety-nine cycles. We summarize seventeen physical channels and calculate trailing averages and changes from the previous flight.

A previous-flight change is undefined for the first observed flight. That accounts for fifty-seven expected gaps. The model-ready exports store inputs, labels and row identities separately. Both raw and prepared versions are available locally, and the manifest records their hashes.

Evidence: Task 4 manifest: task4-v1-f8ab427897d5; docs/06-data-preparation.md.

## Slide 9 · Keep related engine histories together

**Denzel Gregory Pragassa · 12:31:05–12:32:05  ·  1:00**

Flights from a given engine are related. If we split individual flights at random, the model could see earlier and later examples from the same history on both sides. We group histories and retain the supplied test partition. Unit ten in DS zero two shares an ID with a test history in DS zero one, so we set aside its eighty-two flights. The matching ID flags a possible link between histories.

After defining the split, we learned the imputation and scaling parameters on training flights. Dataset membership is encoded as indicators. We have five hundred seventy-four training flights, three hundred forty-three validation flights, and five hundred forty-three test flights. The first model can start with the twenty-column feature set.

Evidence: Task 4 manifest: task4-v1-f8ab427897d5; docs/06-data-preparation.md.

## Slide 10 · T48 and remaining life move in opposite directions

**Denzel Gregory Pragassa · 12:32:05–12:33:05  ·  1:00**

For the descriptive analysis, we asked whether turbine outlet temperature changes with remaining life. T forty-eight is the total temperature at the high-pressure turbine outlet. Each dot in the chart is the correlation between flight-mean temperature and RUL within a source history. All seven dots are negative, from about minus zero point five four to minus zero point three.

On these histories, higher temperature tends to accompany fewer remaining cycles. The strength varies, and the association with core speed changes sign between histories. We have seven source histories in the training data, but only six conservative engine groups. That makes this a useful pattern to investigate within a small sample.

Evidence: Executed Task 5 notebook; reports/results/task5/training_insights.json and accompanying CSV exports.

## Slide 11 · Late-life flights show higher median T48

**Denzel Gregory Pragassa · 12:33:05–12:34:10  ·  1:05**

We also grouped the historical flights by remaining life. Early flights have more than fifty cycles left, middle flights have twenty-one to fifty, and late flights have up to twenty. For each history we compared its median late-flight temperature with its median early-flight temperature. Every paired difference is positive, and the median difference is thirteen point six two Kelvin.

Temperature could help planning if it adds information beyond operating conditions. But altitude, Mach and throttle also vary across these groups, and a whole-flight mean mixes phases. That gives us a specific next test: check whether temperature helps on an engine the model has not seen. The stage categories use historical true RUL and stay outside the feature set.

Evidence: Executed Task 5 notebook; reports/results/task5/training_insights.json and accompanying CSV exports.

## Slide 12 · Random forest can model interactions

**Denzel Gregory Pragassa · 12:34:10–12:35:15  ·  1:05**

My proposed algorithm is random forest regression. A tree learns rules that group examples by features such as throttle and temperature. Each tree predicts a numerical remaining life, and the forest averages the trees' predictions.

The reason to try a forest is that the effect of temperature may change with operating conditions. The forest can represent those interactions, while our first linear model uses additive terms. We will keep the search modest and compare a small set of depth and leaf-size settings. With few engine groups, an overly flexible model could learn the histories or the source collection too closely. We will judge that on separated development histories using the same split and metrics as the linear model.

Evidence: https://scikit-learn.org/stable/modules/ensemble.html#forest (accessed 11 Nov 2026).

## Slide 13 · Judge both models on the same engine groups

**Denzel Gregory Pragassa · 12:35:15–12:36:15  ·  1:00**

Both models will face the same comparison. A constant from the training labels is our reference. We can use the training median for an absolute-error reference and the mean for a squared-error reference. We will measure mean absolute error in cycles, and root mean squared error to give larger errors more weight.

We will also report errors by engine and examine the cases where predicted life exceeds the historical label. Overall scores can hide large errors on individual engines. Development engine groups will guide model choices, with preprocessing refitted inside each fold if we cross-validate. The supplied test set is reserved for the final model evaluation. The results today are descriptive measurements.

Evidence: https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics (accessed 11 Nov 2026).

## Slide 14 · From descriptive findings to model evaluation

**Denzel Gregory Pragassa · 12:36:15–12:37:00  ·  0:45**

In late November we plan to fit the two regressors and their constant references. In December we will compare them on development groups and look at errors by engine and operating conditions. In January we will document the final evaluation and explain what the results could mean for maintenance planning. Our final presentation is scheduled for the twenty-first of January.

The temperature pattern gives us a concrete feature to test on new histories. Thank you. We are ready for your questions.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 15 · Questions and discussion

**Selçuk Ata Aksoy and Denzel Gregory Pragassa · 12:37:00–12:41:00  ·  4:00**

Keep this slide on screen. Use the backup slides when a question needs a figure or more detail.

Selçuk · Why is the dataset suitable for predictive maintenance?
It supplies simulated end-of-life labels and realistic flight profiles. That makes it useful for comparing methods under a known setup. Operational use would require independent field validation.

Denzel · Why set aside the 82 flights?
They are the DS02 development history with unit ID 10. DS01 uses the same ID in supplied test. We excluded the development history to avoid possible cross-split overlap while retaining those rows and their metadata.

Denzel · Does the T48 pattern prove wear or tell us when to maintain an engine?
It identifies an association in seven source histories. Mission conditions also vary, so the signal is a candidate to test alongside operating context. An intervention policy requires additional evidence.

Selçuk · Where are the accuracy and savings figures?
This milestone reports data understanding, preparation and descriptive findings. Accuracy comes from the upcoming grouped model evaluation. The dataset provides no actual cost or downtime outcomes to estimate savings from.

Selçuk · Why a flight summary instead of every sensor reading?
The prediction point is flight end, and one summary gives each completed flight a row. This simplifies the first model and sacrifices some within-flight detail. The original readings remain available for phase-specific analysis later.

Denzel · Why compare linear regression with random forest?
Linear regression gives an interpretable additive comparison. A forest can capture nonlinear interactions. The shared constant references and group-aware validation help us judge whether the extra flexibility earns its place.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 16 · Our question and scope

**Selçuk Ata Aksoy · Appendix · use if asked**

RUL means remaining flight cycles, not a binary failure alarm. The full fleet history is available retrospectively, but predictor construction uses current and earlier flights only. We aim for a manageable two-student comparison; deep learning and deployment are outside initial scope.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 17 · What exists and what comes next

**Selçuk Ata Aksoy · Appendix · use if asked**

Name the concrete artifacts and distinguish saved preprocessing from a trained predictive model. A clean, finite input matrix does not imply accurate forecasts. The deck itself is an AI-assisted draft requiring team review.

Evidence: Task 4 manifest: task4-v1-f8ab427897d5; docs/06-data-preparation.md.

## Slide 18 · Why maintenance planning is uncertain

**Selçuk Ata Aksoy · Appendix · use if asked**

This frames the business problem qualitatively. We do not have observed repair costs or verified savings. Explain that maintenance planning uses several inputs; an RUL estimate would be one supporting signal, not a standalone safety decision.

Evidence: Arias Chao et al. (2021), Data 6(1), 5. https://doi.org/10.3390/data6010005

## Slide 19 · Degradation is a process

**Selçuk Ata Aksoy · Appendix · use if asked**

The supplied preprint describes simulated degradation with engine-to-engine variability. Avoid implying that a raw sensor signal maps uniquely to wear. The dataset gives run-to-failure histories, allowing retrospective labels.

Evidence: Arias Chao et al. (2021), Data 6(1), 5. https://doi.org/10.3390/data6010005

## Slide 20 · Condition monitoring: what is observed?

**Selçuk Ata Aksoy · Appendix · use if asked**

Draw a simple input-to-response story: the flight puts demands on the engine, and sensor channels describe its response. Measured is the simulator channel label; the readings are not observed real engine failures.

Evidence: Arias Chao et al. (2021), Data 6(1), 5. https://doi.org/10.3390/data6010005

## Slide 21 · Diagnosis and prognosis answer different questions

**Selçuk Ata Aksoy · Appendix · use if asked**

The retrospective simulator health state can help explain data, but would give privileged information to a physical-sensor model. We exclude it from predictors. A health-class label is not the same as a numerical remaining-life estimate.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 22 · RUL is a countdown in flight cycles

**Selçuk Ata Aksoy · Appendix · use if asked**

The example illustrates the convention, not a forecast. All engine-flight labels in Task 3 obeyed the countdown. Different engines have different final cycles, so cycle index alone is not a universal timer.

Evidence: Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.

## Slide 23 · A prediction needs a clock

**Selçuk Ata Aksoy · Appendix · use if asked**

Use the engine diary explanation. A centered rolling window or normalization by final lifetime would violate the boundary. A flight-end prediction contract is essential before selecting features or comparing models.

Evidence: Task 4 manifest: task4-v1-f8ab427897d5; docs/06-data-preparation.md.

## Slide 24 · The two directions of error matter

**Selçuk Ata Aksoy · Appendix · use if asked**

These are possible planning consequences, not observed costs. We will report error distributions and optimistic errors alongside average metrics. We have not designed a deployable intervention threshold.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 25 · CRISP-DM makes the work traceable

**Selçuk Ata Aksoy · Appendix · use if asked**

Relate the course tasks to the process. A new variable definition or a leakage concern can require a new preparation version. We are at the descriptive milestone, moving toward modeling rather than claiming the whole lifecycle is finished.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 26 · Context shift challenges generalization

**Selçuk Ata Aksoy · Appendix · use if asked**

Explain domain shift using short versus long missions. This is a coverage observation, not a measured failure of a model. The small number of engine groups limits confidence and motivates group-aware evaluation.

Evidence: Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.

## Slide 27 · Who would use the output?

**Selçuk Ata Aksoy · Appendix · use if asked**

Distinguish hypothetical industrial stakeholders from actual project participants. We have not interviewed or deployed to an airline. Their interests frame the business case, while the academic users assess reproducibility and understanding.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 28 · How will success be assessed?

**Selçuk Ata Aksoy · Appendix · use if asked**

Define MAE as the average magnitude of error and RMSE as the square root of average squared error. Both remain in cycles. A mean constant is squared-error optimal; a median constant is absolute-error optimal. These are proposed comparisons, not results. Do not invent a numerical success threshold.

Evidence: https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics (accessed 11 Nov 2026).

## Slide 29 · Make the scope feasible for two students

**Selçuk Ata Aksoy · Appendix · use if asked**

Task 4 integrated both collections with source identity and conservative grouping. A DS01-only refit is an appropriate sensitivity comparison later. Complexity should be justified by development-engine performance, not the desire to use more algorithms.

Evidence: Task 4 manifest: task4-v1-f8ab427897d5; docs/06-data-preparation.md.

## Slide 30 · Team responsibilities for the milestone

**Denzel Gregory Pragassa · Appendix · use if asked**

These labels indicate who presents each section. See the repository and AI use log for contributions to the project artifacts.

Evidence: Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.

## Slide 31 · Reading → flight → engine history

**Selçuk Ata Aksoy · Appendix · use if asked**

Say nineteen source histories rather than nineteen proven independent engines. Shared IDs are conservatively linked later. Many rows in a flight are not independent samples. Show a small raw row and a prepared flight row if asked.

Evidence: Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.

## Slide 32 · 47 stored fields have different roles

**Selçuk Ata Aksoy · Appendix · use if asked**

Task 4 selected 17 of the 18 physical channels: P2 was excluded while unresolved in the older local source. The journal now confirms its definition; the feature representation stays unchanged; the metadata refresh creates a new version. Hidden health state, RUL and final lifetime are excluded from model inputs.

Evidence: Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.

## Slide 33 · A number can still be a category

**Selçuk Ata Aksoy · Appendix · use if asked**

Use the lecturer Dataset Scales example. Engine 10 is not twice engine 5. RUL zero means no flight cycles remain under our verified convention. Altitude is treated relative to a datum; cycle is an ordered index. Avoid equating numeric dtype with ratio scale.

Evidence: Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.

## Slide 34 · Engine lifetimes differ

**Selçuk Ata Aksoy · Appendix · use if asked**

The structural chart includes supplied test histories for data description, not hypothesis selection. Distinguish flight-cycle lifetime from elapsed engine hours; there is no verified timestamp column in the local arrays.

Evidence: Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.

## Slide 35 · From snapshots to one completed flight

**Selçuk Ata Aksoy · Appendix · use if asked**

Each feature is available by current flight end. Previous differences are missing on first observed flights; this is expected. Whole-flight means mix phases. Ratios of means are diagnostic candidates, not calibrated efficiencies.

Evidence: Task 4 manifest: task4-v1-f8ab427897d5; docs/06-data-preparation.md.

## Slide 36 · The hypothesis-building sample

**Denzel Gregory Pragassa · Appendix · use if asked**

The notebook now uses tracked reconstructed means by default and labels provenance. It also supports the hash-verified full Task 4 table. We do not claim a blinded preregistered confirmation because validation was already inspected.

Evidence: Executed Task 5 notebook; reports/results/task5/training_insights.json and accompanying CSV exports.

## Slide 37 · Context and heterogeneity temper the conclusion

**Denzel Gregory Pragassa · Appendix · use if asked**

This is why the business story cannot be a universal temperature threshold. Changes can be noisy while long-term level is informative; only later grouped model validation can assess incremental predictive value. Do not describe H1–H4 as formally statistically validated.

Evidence: Executed Task 5 notebook; reports/results/task5/training_insights.json and accompanying CSV exports.

## Slide 38 · Previous-flight changes and remaining life

**Denzel Gregory Pragassa · Appendix · use if asked**

Use the three histograms to explain how the changes are distributed. This descriptive result leaves their incremental prediction value open.

Evidence: Executed Task 5 notebook; reports/results/task5/training_insights.json and accompanying CSV exports.

## Slide 39 · How we will check the linear model

**Selçuk Ata Aksoy · Appendix · use if asked**

This is an experimental plan. A linear predictor may produce implausible negative RUL, so any clipping policy must be defined consistently and disclosed. Do not tune repeatedly to final test. Scalar errors should be shown in flight cycles.

Evidence: https://scikit-learn.org/stable/modules/linear_model.html#ordinary-least-squares (accessed 11 Nov 2026).

## Slide 40 · Keep the forest comparison modest

**Denzel Gregory Pragassa · Appendix · use if asked**

Keep tuning small and reproducible. More trees do not create more independent training engines. Random forests generally interpolate within observed target patterns; operating shift remains important. Compare a DS01-only refit as a sensitivity case if time permits.

Evidence: https://scikit-learn.org/stable/modules/ensemble.html#forest (accessed 11 Nov 2026).

## Slide 41 · Data, course guidance and methods

**Denzel Gregory Pragassa · Appendix · use if asked**

Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.
GR05 Task 2 Business Case Report, docs/02-business-case.md.
Arias Chao et al. (2021), Data 6(1), 5. https://doi.org/10.3390/data6010005
Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.
Task 4 manifest: task4-v1-f8ab427897d5; docs/06-data-preparation.md.
Executed Task 5 notebook; reports/results/task5/training_insights.json and accompanying CSV exports.
https://scikit-learn.org/stable/modules/linear_model.html#ordinary-least-squares (accessed 11 Nov 2026).
https://scikit-learn.org/stable/modules/ensemble.html#forest (accessed 11 Nov 2026).
https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics (accessed 11 Nov 2026).
AI disclosure: docs/ai-use-log.md. Notebook authorship/review caveats are in the Task 5 report. No full lecturer slides or raw datasets are embedded in this presentation.

Evidence: Arias Chao et al. (2021), Data 6(1), 5. https://doi.org/10.3390/data6010005

Dataset paper: https://doi.org/10.3390/data6010005
Kaggle download: https://www.kaggle.com/datasets/bishals098/nasa-cmapss-2-engine-degradation
Regression metrics: https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics
