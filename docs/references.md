# GR05 references and source register

Project references updated 3 December 2026; links and bibliographic details re-checked the same day. The Kaggle source metadata entry records the 11 November snapshot.

| Source | Use / limits |
|---|---|
| Arias Chao, M., Kulkarni, C., Goebel, K., & Fink, O. (2021). *Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics*. Data, 6(1), 5. [DOI](https://doi.org/10.3390/data6010005) | Dataset description; journal Table 5 confirms P2 and units; paper declares dataset CC0 1.0 |
| [NASA PCoE repository](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/), entry 17 "Turbofan Engine Degradation Simulation-2" | Original provider context; local checksums have not been compared with an upstream signed reference |
| [Kaggle redistribution](https://www.kaggle.com/datasets/bishals098/nasa-cmapss-2-engine-degradation) and [public metadata](https://www.kaggle.com/api/v1/datasets/view/bishals098/nasa-cmapss-2-engine-degradation) | Team-reported download source. The 11 November snapshot recorded v1, a 10 August 2025 update, and the U.S. Government Works label. Original download release unverified. |
| Supplied 7-page April 2020 preprint, local `data/Run_to_Failure_Simulation_Under_Real_Flight_Conditions_Dataset.pdf` | DS02-focused source/units; differs from later journal tables, notably P2 omitted |
| Supplied example notebook credited to Manuel Arias, local `data/N-CMAPSS_Example_data_loading_and_exploration.ipynb` | Loading and schema reference; not executed blindly or presented as team-authored analysis |
| Lecturer Project Tasks V6.0, dated 9 November 2026, pp. 1–2, internal heading V12.0 | Requirements used for the milestone stages |
| `IBS6 Industrial Analytics Project Tasks V9.0.pdf`, 26 November 2026, p. 3, internal heading V12.0 | Requirements for Tasks 7–9 |
| Lecturer-supplied `ChatGPT - CRISP_DM_Modeling_and_Evaluation.pdf` and `Claude - CRISP-DM Modeling and Evaluation.pdf` | CRISP-DM teaching handouts for the Task 7 design, Task 8 implementation and Task 9 evaluation |
| Lecturer Semester Overview V1.0 | Week of 9 Nov: Task 6 preparation; week of 16 Nov: milestone |
| Lecturer IA Overview V1.0, slide 9 | Explicit milestone 19 Nov 2026; final 21 Jan 2027 |
| Lecturer milestone-comments handout | Topic coverage, recommended slide counts, creator/presenter labels and slide numbers |
| Lecturer Dataset Scales PPTX, slides 3–4, and Task 3 feature-table notebook | Scale meanings, valid operations, dtype/feature-summary format; statistical scale is not inferred solely from dtype |
| [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) | Training-only fitted transformations and leakage |
| [SimpleImputer](https://scikit-learn.org/stable/modules/generated/sklearn.impute.SimpleImputer.html), [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html), [OneHotEncoder](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html) | Implemented preprocessing components |
| Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. *Technometrics*, 12(1), 55–67. [JSTOR](https://www.jstor.org/stable/1267351) | Ridge penalty used in the Task 9 Ridge and Lifetime Ridge candidates |
| [Linear models](https://scikit-learn.org/stable/modules/linear_model.html#ordinary-least-squares), [random forests](https://scikit-learn.org/stable/modules/ensemble.html#forest), [regression metrics](https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics) | Algorithm and metric definitions used in Tasks 8–9 |
| Air Cargo Week (2025). [The real cost of AOG](https://aircargoweek.com/the-real-cost-of-aog/) | Unplanned removals reported 30–50 % dearer than planned; basis for the 40 % premium in the Task 9 scenario |
| Air Cargo Week (20 March 2026). [The true cost of engine maintenance](https://aircargoweek.com/the-true-cost-of-engine-maintenance/) | Narrow-body performance-restoration shop visit USD 0.5–1.5 M excl. LLPs; context for the USD 2.0 M planned-visit assumption |
| IATA (January 2026). [MCX Executive Report, FY2024 Data, public version](https://www.iata.org/contentassets/8437020db31a4717b70677d9b06b1a45/fy2024-mcx-report_public.pdf) | USD 104 bn MRO spend in 2024, about 11.5 % of airline operating cost; engines about 50 % of MRO spend (pp. 12, 19–20) |
| Spiegel, S., Mueller, F., Weismann, D., & Bird, J. (2018). [Cost-sensitive learning for predictive maintenance](https://arxiv.org/abs/1809.10979). arXiv:1809.10979 | Selecting models on maintenance cost rather than generic accuracy (Task 9 business impact) |
| Denzel's Task 7 register, [denzel-task7/references.md](../denzel-task7/references.md) | Wider literature for the solution design; corrected and re-checked 3 December 2026 |
| [HFU AI guidance](https://www.hs-furtwangen.de/en/hfu-insights/studying-at-hfu/academic-work-including-with-ai-tools) | Confirm permitted use/declaration with lecturer; actual assistance is in the AI log |

The project’s figures, metrics and manifests are generated from the recorded data and code. Use the progress audit to trace them to the task that produced them and the frozen selection to identify the evaluation run. [Progress audit](08-progress-audit.md) · [Frozen selection](../reports/results/task9/selection.json)

## AI-use declaration

GR05 used OpenAI Codex to assist with organizing and updating the reference register. Claude (Anthropic) checked the links and bibliographic details on 3 December 2026 and added the Task 9 business sources. [AI assistance log](ai-use-log.md)
