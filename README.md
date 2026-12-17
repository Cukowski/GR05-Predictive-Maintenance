# GR05 — Predictive Maintenance

**How many more flights can an aircraft engine complete, and when should a planner book maintenance?** An early visit gives up useful flights. A late one can leave the planner scrambling for a spare. We explored that trade-off using simulated engines from NASA’s N-CMAPSS collection.

**Course:** Industrial Analytics · Hochschule Furtwangen University · WS 2026/27\
**Domain:** Manufacturing / Maintenance\
**Team:** Selçuk Ata Aksoy and Denzel Gregory Pragassa\
**Lecturer:** Prof. Dr. Monika Frey-Luxemburger

## Start with one engine

Imagine you arrange workshop visits. Engine 11 has just landed after flight 52. You need five flights to arrange a visit. One forecast says the engine has no flights left. A second says it has about 26. Which would you follow?

We can check both choices because NASA’s simulation records the ending. This engine reached its limit on flight 59. That gives us **59 − 52 = 7 flights of remaining useful life (RUL)**. In the reports, one *cycle* means one flight.

| Follow this forecast | First warning | Earliest workshop visit | What happens in the simulation |
|---|---|---|---|
| Linear regression estimates flights left directly | Flight 52 | Flight 57 | Two useful flights go unused. |
| Lifetime Ridge estimates total life and subtracts flights already flown | Flight 58 | Flight 63 | The engine reaches its limit four flights before the visit. |

Both plans book when the estimate first reaches five flights or fewer. **Even an inaccurate forecast can give a useful warning.** The first forecast was seven flights too low, yet the workshop could still take the engine in time.

[Try both choices on the homepage](index.html#project) · [Check the forecasts for DS02 engine 11](reports/results/task9/test-predictions.csv) · [Look up a term](docs/glossary.md)

## What we learned from seven test engines

We showed a computer examples of completed flights, including measurements such as temperature and pressure, and how many flights remained. Learning a rule from these examples is **machine learning**. We then checked the forecasts on 543 flights from seven different engine histories kept out of training.

| Maintenance plan | Visits in time | Simulated cost per flight |
|---|---:|---:|
| Fixed visit after 62 flights | 6 of 7 | $34,919 |
| Follow linear regression | 7 of 7 | $27,027 |
| Follow Lifetime Ridge | 2 of 7 | $35,981 |

Lifetime Ridge had the lowest overall error score (RMSE), which gives extra weight to large mistakes. But two warnings came too late and three never came. Linear regression gave enough warning on all seven histories. It cost **22.6% less per flight** than the fixed schedule under our assumed prices and waiting time. The sample is small and the costs are hypothetical. Actual airline savings remain unknown.

[Compare all five forecasting methods](docs/12-task9-test-evaluation.md) · [See the cost calculation](docs/14-task9-business-impact.md)

## Current status

The lecturer approved the topic and dataset. Task 1 and both Task 2 reports document the scope, working roles, success criteria and source constraints. **Tasks 3–5** have executed notebooks, reproducible evidence, and separate findings, preparation and analysis pages. Task 4 produced versioned local flight datasets and fitted preprocessing. The milestone PDF and standalone Python submission are available below.

DS01 and DS02 are available locally under `data/raw/`. Task 4 prepares 1,542 flight rows across training (574), validation (343), test (543), and quarantine (82). It produces a 20-column starting set and a 50-column set for later experiments. The original local download-version match and cross-subset independence remain unproven.

**Tasks 7–9** cover the design, training and comparison of the forecasts. We used one set of histories to choose the rules (validation) and another to assess them (test). The age-based reference scored best on validation RMSE at **8.38 flights**. Lifetime Ridge led on test RMSE at **10.56 flights**. The two scores describe different sets of engines. [Task 8 implementation](docs/10-task8-implementation.md) · [Task 9 final evaluation](docs/13-task9-evaluation-and-enhancement.md) · [Task 9 business impact](business.html)

## Milestone presentation archive

**Thursday 19 November 2026, 12:23–12:41.** The planned route allocated slides 1–7 to Selçuk, slides 8–14 to Denzel and slide 15 to the four-minute Q&A. The remaining slides support questions and cover the lecturer’s recommended topics in more detail.

- [Editable PowerPoint with complete scripts in Notes](presentations/milestone/GR05-milestone.pptx)
- [Milestone submission PDF](presentations/milestone/WS2026_27_IBS6_IA_GR05_Aksoy_Pragassa_MilestonePresentation.pdf) and [standalone Python submission](presentations/milestone/WS2026_27_IBS6_IA_GR05_Aksoy_Pragassa_MilestonePresentation.py)
- [15-slide PDF for the live talk](presentations/milestone/GR05-milestone-short-route.pdf)
- [Speaker scripts and timing](presentations/milestone/speaker-notes.md) and [lecturer guidance mapped to slides](presentations/milestone/readiness-guide.md)
- [Task 5 dashboard](analysis.html) and [completed descriptive report](docs/07-task5-descriptive-analysis.md)

The 12 November session was for progress and preparation. The milestone files capture the descriptive findings and modeling plan at the time. The task checklist links the work completed since then. [Tasks 1–9 progress audit](docs/08-progress-audit.md)

## Start with the notebook

Use Python 3.12 (the executed environment) from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab
```

On Windows, activate with `.venv\Scripts\Activate.ps1` in PowerShell. Select the project `.venv` Python kernel/interpreter in Jupyter or VS Code. Open [notebooks/01-data-understanding.ipynb](notebooks/01-data-understanding.ipynb) and run all cells from top to bottom. File placement/download guidance is in [data/README.md](data/README.md).

The notebook explains HDF5, every variable's meaning/unit/scale, the lecturer-style feature description table, engine vs flight vs reading, RUL, operating regimes, sensors, distributions, correlations, and quality checks. It includes presentation questions to help both team members explain the results. It reads approximately 5 GB in chunks plus a checksum pass; runtime depends on hardware. Raw files are opened read-only.

After executing it, regenerate the Task 3 report and findings page:

```bash
python scripts/build_task3_report.py
```

The figures and compact CSV/JSON evidence are exported by the notebook. The page/report generator reads those exports, so the human-facing numbers remain traceable. Primary package versions are pinned in `requirements.txt`; `requirements-lock.txt` records the full installed environment. To reproduce that complete dependency set, install the latter instead.

## Task 4 — prepare the modeling dataset

Open [notebooks/02-preprocessing.ipynb](notebooks/02-preprocessing.ipynb) and run it top to bottom. It explains snapshots vs flights vs engines, the relevant inputs, physical units, missing values, engineering, engine-group splits, and how X (inputs) differs from y (the answer). Each prepared row is one **completed flight**, with a prediction made at its end. Future flights, final lifetime, IDs and hidden health state are excluded from predictors.

Command-line workflow:

```bash
python scripts/prepare_data.py
# Run notebooks/02-preprocessing.ipynb for the guided examples and charts.
python scripts/build_task4_report.py
python -m unittest discover -s tests -v
```

The actual current version is identified by [reports/results/task4/manifest.json](reports/results/task4/manifest.json). Its directory under `data/processed/` contains physical-unit features, finite `X_train.csv` / `X_validation.csv` / `X_test.csv`, separate RUL labels and row identities, quarantine rows, and `preprocessor.joblib`. Raw and processed data remain local and ignored by Git. Read the [Task 4 report](docs/06-data-preparation.md) or [preparation page](preparation.html) for the complete results and feature catalog.

Numeric preparation uses training-only median imputation with missingness indicators and standardization. The source collection DS01/DS02 is one-hot encoded. No raw predictor repair was needed in these files; 57 engineered first-flight gaps are handled explicitly. P2 remains excluded to keep the selected 17-channel representation stable; its definition/unit is now confirmed from journal Table 5. Both datasets are integrated, but equal unit IDs are linked conservatively across subsets: DS02 development unit 10 is quarantined because unit 10 is test in DS01. Validation IDs 5, 6, and 18 are fixed in configuration, independently of model performance.

The version fingerprint includes raw hashes, code, configuration, Python and relevant package versions. The pipeline verifies existing outputs and places changed inputs in a new version. Task 9 refits preprocessing within each training fold. [Validation protocol](docs/11-task9-validation-analysis.md)

## Task 5 — descriptive findings

Execute [notebooks/03-descriptive-analysis.ipynb](notebooks/03-descriptive-analysis.ipynb). It builds its default input from tracked Task 3 aggregates, preserving Task 4 split assignments. It cannot reconstruct within-flight variances; its source manifest labels that limitation. An explicit `SOURCE='full_task4'` option reads the hash-verified local version instead.

```bash
python scripts/build_task5_inputs.py
# Run notebooks/03-descriptive-analysis.ipynb top to bottom.
python scripts/build_task5_report.py
```

The executed training findings show T48–RUL Pearson r between −0.540 and −0.299 across seven source histories (six conservative groups). Paired late-minus-early engine-median T48 differs by +13.62 K median. These are exploratory associations from simulated data; operating-regime effects and dependence remain. No causal or prediction-performance claim follows. Validation was previously seen during branch review, so the fixed check is not blinded confirmation.

The 2021 paper's Table 5 now confirms P2 as total pressure at the fan inlet, psia (checked 11 November). Its exclusion remains part of the frozen Task 4 version; the source-definition/code refresh creates a new version identity without changing the selected numerical feature representation. Previous local version directories remain intact.

To regenerate the presentation, install optional dependencies with `python -m pip install -r requirements-presentation.txt`, then run `python scripts/build_milestone_presentation.py`. The analysis environment itself does not require PowerPoint tooling.

## Tasks 8–9 — reproduce the model comparison

Prepare the versioned data first. Development fits the reference models and the initial regressors, compares eleven configurations and saves the selected enhancement and planning triggers. Evaluation checks the saved bundle and selection before scoring the supplied test histories.

```bash
python scripts/run_task8_task9.py develop
python scripts/run_task8_task9.py evaluate
python scripts/build_task9_figures.py
python scripts/build_task9_business_page.py
```

The tracked CSV and JSON files support review without rerunning training. For a separate model run, pass the same `--output-root` directory to both model commands and to the figure script. The business-impact builder reads the saved results in the repository. [Task 8 implementation](docs/10-task8-implementation.md#4-save-the-models-and-hand-off-to-evaluation) · [Frozen selection](reports/results/task9/selection.json) · [Held-out evaluation](docs/12-task9-test-evaluation.md)

## Problem and approach

**How accurately can machine-learning regression models estimate the remaining useful life of simulated aircraft engines using N-CMAPSS sensor and operational data, compared with a simple baseline?**

We follow **CRISP-DM** from the planner’s maintenance decision through data understanding, preparation, modeling and evaluation. Using DS01 and DS02, we compare linear regression, random forest and one frozen enhancement against the same constant and age-based baselines. We predict after each completed flight, separate related histories across splits and fit preprocessing on training data.

Operating conditions come from real flight profiles; engine degradation and sensor responses are **simulated**. This is an offline academic project. Real-world aviation suitability and demonstrated financial benefits are outside scope. Dataset-scoped engine histories across subsets must not automatically be treated as independent engines.

## Dataset and sources

- [Arias Chao et al. (2021), Data 6(1), 5](https://doi.org/10.3390/data6010005): wider N-CMAPSS collection.
- [NASA Prognostics Center of Excellence](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/): original provider, “Turbofan Engine Degradation Simulation Data Set 2.”
- [Kaggle redistribution](https://www.kaggle.com/datasets/bishals098/nasa-cmapss-2-engine-degradation): source reported by the team for the local files. The supplied accompanying preprint is dated April 2020 and focuses on DS02.
- Local task sheet, lecturer slides, Dataset Scales PPTX, and feature-table example notebook guide Task 3; source references and their limitations are recorded in the notebook/report.

## Repository guide

| Path | Purpose / status |
|---|---|
| [docs/01-project-definition.md](docs/01-project-definition.md) | Research question, objectives, and scope |
| [docs/02-business-case.md](docs/02-business-case.md) | Current business case, stakeholders, KPIs and illustrative value scenario |
| [docs/03-data-inventory-access.md](docs/03-data-inventory-access.md) | Sources, formats, access, exact local volumes and provenance limits |
| [docs/04-dataset-evaluation.md](docs/04-dataset-evaluation.md) | Historical dataset proposal |
| [docs/05-data-understanding.md](docs/05-data-understanding.md) | Task 3 findings and six-dimension quality report |
| [docs/07-task5-descriptive-analysis.md](docs/07-task5-descriptive-analysis.md) | Task 5 numerical findings, hypothesis assessment, caveats and sources |
| [notebooks/03-descriptive-analysis.ipynb](notebooks/03-descriptive-analysis.ipynb) | Executed descriptive analysis with source options and training-only hypotheses |
| [analysis.html](analysis.html), `presentations/milestone/` | Descriptive dashboard and milestone slides/notes/readiness guide |
| [docs/06-data-preparation.md](docs/06-data-preparation.md) | Task 4 report, feature engineering, integration and version comparison |
| [notebooks/02-preprocessing.ipynb](notebooks/02-preprocessing.ipynb) | Executed Task 4 tutorial, transformations and checks |
| [src/preprocessing.py](src/preprocessing.py), [config/preprocessing.json](config/preprocessing.json) | Flight preparation and explicit split/feature policies |
| [scripts/prepare_data.py](scripts/prepare_data.py), [scripts/build_task4_report.py](scripts/build_task4_report.py) | Create/verify local data versions and rebuild Task 4 report/page |
| [docs/08-progress-audit.md](docs/08-progress-audit.md), [progress.html](progress.html) | Task-by-task checklist and evidence through Task 9 |
| [docs/09-task7-solution-design.md](docs/09-task7-solution-design.md) | Task 7 deliverables and Tasks 8–9 experimental plan |
| [docs/10-task8-implementation.md](docs/10-task8-implementation.md), [scripts/run_task8_task9.py](scripts/run_task8_task9.py) | Train the references and regressors, assess on fixed validation and save the fitted models |
| [docs/11-task9-validation-analysis.md](docs/11-task9-validation-analysis.md), [experiment log](reports/results/task9/experiment-log.csv) | Grouped CV, eleven configurations and the frozen selection |
| [docs/12-task9-test-evaluation.md](docs/12-task9-test-evaluation.md), [docs/13-task9-evaluation-and-enhancement.md](docs/13-task9-evaluation-and-enhancement.md) | Held-out errors, booking-alert confusion counts, business scenario and final assessment |
| [docs/14-task9-business-impact.md](docs/14-task9-business-impact.md), [business.html](business.html), [scripts/build_task9_business_page.py](scripts/build_task9_business_page.py) | Cost per flight and missed visits for each plan, compared with the business case and success criteria |
| [docs/15-consistency-audit-tasks-1-8.md](docs/15-consistency-audit-tasks-1-8.md) | Tasks 1–8 papers checked against the final results, with dated corrections and open team items |
| [docs/glossary.md](docs/glossary.md), [docs/decisions.md](docs/decisions.md), [docs/references.md](docs/references.md), [docs/literature-notes.md](docs/literature-notes.md) | Plain-language terms, explicit decisions and source register |
| [scripts/run_notebooks.py](scripts/run_notebooks.py), [scripts/build_reports.py](scripts/build_reports.py), [scripts/check_project.py](scripts/check_project.py) | End-to-end execution, report rebuilding and repeatable validation |
| [docs/ai-use-log.md](docs/ai-use-log.md) | Concise AI assistance and review disclosure |
| [notebooks/01-data-understanding.ipynb](notebooks/01-data-understanding.ipynb) | Executed guided analysis and presentation questions |
| [src/data_understanding.py](src/data_understanding.py) | Reusable read-only chunked audit and feature definitions |
| [data/README.md](data/README.md) | Data placement, source follow-up, exact sizes and hashes |
| `reports/figures/`, `reports/results/` | Figures, compact data summaries, model scores and the frozen evaluation evidence |
| [scripts/build_task3_report.py](scripts/build_task3_report.py) | Rebuilds the Task 3 report and findings HTML from exports |
| `tests/` | Data quality, feature and split checks, plus model and decision-metric tests |
| [index.html](index.html), [findings.html](findings.html), [preparation.html](preparation.html), `assets/` | GitHub Pages overview, modeling highlights, data findings and preparation |

Document numbers indicate reading order. The implemented structure follows.

```text
GR05-Predictive-Maintenance/
├── README.md
├── requirements.txt
├── requirements-lock.txt
├── index.html
├── findings.html
├── preparation.html
├── analysis.html
├── business.html
├── progress.html
├── config/
├── assets/
├── docs/
│   ├── 01-project-definition.md
│   ├── 02-business-case.md
│   ├── 03-data-inventory-access.md
│   ├── 04-dataset-evaluation.md
│   ├── 05-data-understanding.md
│   ├── 06-data-preparation.md
│   ├── 07-task5-descriptive-analysis.md
│   ├── 08-progress-audit.md
│   ├── 09-task7-solution-design.md
│   ├── 10-task8-implementation.md
│   ├── 11-task9-validation-analysis.md
│   ├── 12-task9-test-evaluation.md
│   ├── 13-task9-evaluation-and-enhancement.md
│   ├── 14-task9-business-impact.md
│   ├── 15-consistency-audit-tasks-1-8.md
│   ├── glossary.md
│   ├── literature-notes.md
│   ├── decisions.md
│   ├── references.md
│   └── ai-use-log.md
├── data/
│   ├── README.md
│   ├── raw/                         # Local only; ignored by Git
│   └── processed/                   # Versioned prepared data; local only
├── notebooks/
│   ├── 01-data-understanding.ipynb
│   ├── 02-preprocessing.ipynb
│   └── 03-descriptive-analysis.ipynb
├── src/
│   ├── data_understanding.py
│   ├── descriptive_analysis.py
│   ├── preprocessing.py
│   ├── rul_modeling.py
│   └── rul_evaluation.py
├── scripts/
├── tests/
├── reports/
│   ├── figures/
│   └── results/
└── presentations/
    ├── milestone/
    └── final/                       # Planned
```

Create planned files when actual work needs them. Course PDFs/slides and downloaded example material remain local source references; avoid accidentally publishing course material or large downloads.

## Check the complete progress package

```bash
python scripts/run_notebooks.py --tasks 3 4 5
python scripts/build_reports.py --presentation
python -m unittest discover -s tests -v
python scripts/check_project.py --raw-hashes --write-report
python scripts/build_progress_report.py
```

Install `requirements-presentation.txt` for deck regeneration; omit `--presentation` when only rebuilding reports/pages. The checker validates execution state, source/code/artifact hashes, count reconciliation, matrix alignment, split isolation, training-only preparation, website/document links and corrected dates. The resulting [progress check JSON](reports/results/progress_check.json) records what was checked. A fresh clone without ignored data can use `--skip-local-data`, which explicitly does not verify local artifacts.

## Project website

The [homepage](index.html) summarizes the project and presents the [main modeling findings](index.html#findings). The [data findings](findings.html), [preparation walkthrough](preparation.html) and [descriptive dashboard](analysis.html) cover the earlier analysis in detail. The [progress map](progress.html) links every task through Task 9 to its evidence, and the [business-impact page](business.html) shows what each model saved or cost in the planning scenario. All pages use static HTML. Optional JavaScript handles turbine motion and engine-table filters, with support for reduced-motion preferences.

Open `index.html` locally. To publish from the repository root on GitHub Pages, select **Settings → Pages → Deploy from a branch → main → /(root)**. The default Pages address for this repository is `https://cukowski.github.io/GR05-Predictive-Maintenance/`. [Publishing-source instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## Next steps and milestones

1. Review the [Task 9 conclusions](docs/13-task9-evaluation-and-enhancement.md) and check the technical and planning outcomes against the business case.
2. Use the held-out evidence in the final presentation. Explain the trade-off between forecast error, booking lead time, simulated failures and hypothetical cost.
3. Keep the existing test comparison frozen. Use independent engine histories to evaluate future enhancements informed by these results.

| Date | Milestone |
|---|---|
| 22 October 2026 | Local DS01/DS02 descriptive feasibility completed |
| 29 October 2026 | Task 4 pipeline executed; prepared local version and model matrices available, team review pending |
| 12 November 2026 | Progress / Task 6 preparation session |
| 19 November 2026 | Milestone presentation, per lecturer overview slide 9 |
| 3 December 2026 | Task 7 design integrated and Tasks 8–9 modeling and evaluation recorded |
| 21 January 2027 | Final modeling, evaluation, business discussion, and presentation |

Planning: [Google Sheet roadmap](https://docs.google.com/spreadsheets/d/17AP7LQW_lRiLAHCcqhy8QmZdgw_bXJETPD5y3_tOEiU/edit).

## Working practices and AI disclosure

Keep changes and commits meaningful. Do not commit raw datasets, credentials, environments, or notebook checkpoints. Verify claims, distinguish observation from interpretation, and preserve reproducibility. Follow [HFU AI guidance](https://www.hs-furtwangen.de/en/hfu-insights/studying-at-hfu/academic-work-including-with-ai-tools), agree the declaration format with the lecturer, and record substantive assistance and review in the [AI use log](docs/ai-use-log.md).

## AI-use declaration

GR05 used AI assistance for parts of the project documentation and code, including OpenAI Codex for the Tasks 8–9 workflow, figures and reports, and Claude (Anthropic) for the Task 9 business-impact page and the reference check. The team is responsible for reviewing the methods, results and submitted wording. [AI assistance log](docs/ai-use-log.md)
