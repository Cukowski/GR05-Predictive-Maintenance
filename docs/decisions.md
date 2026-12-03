# GR05 decision and limitation record

Updated 3 December 2026. This records the implemented choices and working proposals.

| Decision / state | Rationale | Evidence / next action |
|---|---|---|
| Predict continuous RUL in flight cycles | Matches available labels and research question | [Task 1 definition](01-project-definition.md) · [Task 9 metrics](12-task9-test-evaluation.md#1-report-the-locked-test-results) |
| Predict at completed-flight end | Makes feature availability and unit of analysis explicit | Task 4; no future data in history features |
| Use DS01 + DS02 with source identity | Compatible schemas and available local files | Integrated flight table; DS01-only refit remains a sensitivity option |
| Link equal IDs conservatively across subsets | Independence is unresolved | Split checker; may over-group different physical engines |
| Quarantine DS02 development unit 10 | Same ID is supplied test in DS01 | 82 retained flights, excluded from fitting/validation/scoring |
| Fixed validation IDs 5, 6, 18 | Preparation policy declared before model selection | [Split configuration](../config/preprocessing.json) · [Training-only grouped CV](11-task9-validation-analysis.md) |
| 17 physical channels retained | Manageable original representation; no hidden simulator variables | P2 excluded initially; definition now confirmed but adding it is a separate feature experiment |
| P2 metadata corrected on 11 November | Journal Table 5 confirms total pressure at fan inlet, psia | Current dictionary/report corrected; output version fingerprint updates, numerical feature representation unchanged |
| Preserve finite unusual values | IQR flags do not establish physical errors | No automatic outlier deletion; invalid-key/label errors fail the pipeline |
| Training-only imputation/scaling | Avoid held-out information influencing preparation | Parameter checks and tests; y stays unchanged |
| Feature history uses current/prior flights only | Respect the prediction point | Future-change invariance test |
| Keep a 20-column baseline selection beside 50 candidates | Manageable comparison for a small fleet | [Feature configurations compared on development](../reports/results/task9/experiment-log.csv) |
| Fit the constant mean and age-based references first | The age reference tests whether operating and sensor features add value beyond counting flights | [Task 8 validation evidence](../reports/results/task8/baseline-validation.csv) |
| Compare ordinary linear regression and random forest on the same features and split | Preserves the milestone model roles and gives a fair comparison | [Task 7 design and Task 9 experiments](09-task7-solution-design.md) |
| Fit on training data and select models and thresholds on development results | Keeps the supplied test set for the locked comparison | [Frozen selection](../reports/results/task9/selection.json) · [Held-out evaluation manifest](../reports/results/task9/test-evaluation.json) |
| Keep age as the validation benchmark and retain Lifetime Ridge as the evaluated enhancement | Age had the lowest validation RMSE. Lifetime Ridge had the lowest test RMSE across the five frozen comparators. | [Validation](11-task9-validation-analysis.md) · [Test scores](12-task9-test-evaluation.md) |
| Report booking outcomes beside forecast errors | A lower test RMSE can accompany more missed or late bookings | Lifetime Ridge’s booking policy produced five simulated failures across seven test histories. [Planning scenario](12-task9-test-evaluation.md#4-evaluate-the-offline-planning-scenario) |
| Task 5 reconstruction is descriptive input only | Cycle means cannot restore within-flight variance | Default tracked source; explicit full Task 4 option |
| H1–H4 assessment is exploratory/descriptive | Dependent flights and few groups do not support independent-observation significance claims | No causal/p-value claims; results motivate future comparisons |
| Prior test/validation inspection is disclosed | Those partitions were already examined for data understanding/review | Not a blinded confirmatory study; avoid adaptive tuning to test |
| Dates: 12 Nov progress, 19 Nov milestone | Lecturer semester schedule and overview slide 9 distinguish the weeks | All current slides/notes corrected; confirm class time/duration separately |
| Working roles/models are proposed | Actual individual assignments cannot be inferred from task files alone | Task 1 role table; both students to confirm and rehearse |
| Record source metadata separately | Journal declares dataset CC0 1.0. The Kaggle snapshot on 11 November recorded U.S. Government Works. | [Provenance and recorded metadata](03-data-inventory-access.md#version-and-license-provenance) |
| Raw and prepared versions stay local | Avoid publishing large raw data or private/local material | Git ignore rules; compact evidence and local hash manifests retained |

The current prepared version is named by [the manifest](../reports/results/task4/manifest.json). Code, configuration and source hashes determine the version; previous local directories remain intact. A metadata/source-definition refresh can create a new version without changing the selected 17-channel numerical representation.

## AI-use declaration

GR05 used OpenAI Codex to assist with documenting the project decisions and linking their evidence. [AI assistance log](ai-use-log.md)
