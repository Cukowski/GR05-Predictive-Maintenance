# GR05 glossary — explain the project in plain language

| Term | Meaning in this project |
|---|---|
| Predictive maintenance | Using what we know about an engine to plan a visit before it wears out. We test this idea in a simulation. |
| Sensor | A gauge that records a measurement such as temperature or pressure. NASA’s simulator produces the readings in this study. |
| Machine learning | Giving a computer examples with known answers so it can learn a rule for new examples |
| Model / prediction | A model is the rule we use to make an estimate. A prediction is one answer from that rule, such as “about 26 flights left.” |
| Reactive / preventive maintenance | Responding after faults / intervening on a planned schedule |
| Diagnosis / prognosis | Assessing present condition / estimating future evolution or remaining life |
| RUL | Remaining useful life. Engine 11 in DS02 reaches its limit on flight 59, so after flight 52 it has 59 − 52 = 7 flights left. |
| Regression | Predicting a number, such as how many flights are left |
| Raw reading | One ordered sensor/operating snapshot inside a flight |
| Flight / cycle | We count one flight as one cycle. The cycle number tells us how many flights the engine has completed. |
| Engine / unit | Identifier for a source history, scoped to the dataset; cross-subset independence is unproven |
| Prepared row | One completed flight with features available at flight end |
| HDF5 | A container of named arrays and metadata; the source format of DS01/DS02 |
| N-CMAPSS | The simulated run-to-failure collection driven by realistic flight profiles; not the original 2008 benchmark |
| DS01 / DS02 | Two subsets of N-CMAPSS; not the original and new dataset respectively |
| W | Operating conditions: altitude, Mach, throttle and inlet temperature |
| X_s | Simulator channels representing physically measured sensor quantities |
| X_v / T | Virtual signals / hidden simulator health modifiers; excluded from our sensor-based inputs |
| A / Y | Auxiliary metadata / true historical RUL label |
| X / y | Inputs a future model may see / the target answer stored separately |
| T48 | Total temperature at the high-pressure turbine outlet; converted to Kelvin in preparation |
| Nc / Nf / Wf | Physical core speed / fan speed / fuel flow |
| P2 | Total pressure at fan inlet, psia, confirmed by journal Table 5 |
| LPC / HPC | Low-pressure / high-pressure compressor |
| HPT / LPT | High-pressure / low-pressure turbine |
| Rankine (°R) / Kelvin (K) | Absolute-temperature scales; K = °R × 5/9. Neither is Celsius |
| psia / kPa / rpm | Absolute pressure in pounds per square inch / kilopascals / rotations per minute |
| Feature engineering | Turning valid available measurements into explicit summaries, differences or ratios |
| Mean / standard deviation | Typical numerical level / spread; flight spreads use sample ddof 1 |
| Previous-flight difference | Current mean minus previous mean; undefined on the first observed flight |
| Causal trailing feature | A summary using current/earlier observations only; it does not imply causal scientific inference |
| Imputation | Filling missing predictor values using learned training-set rules; never filling target labels |
| Standardization | Subtracting a training mean and dividing by a training scale; not operating-regime correction |
| One-hot encoding | Turning a category such as DS01/DS02 into separate indicator columns |
| Nominal / ordinal | Labels without inherent order / ordered categories without equal numerical gaps |
| Interval / ratio scale | Meaningful differences / meaningful differences and ratios with a true zero |
| Discrete / continuous | Countable values / values on a continuous measurement scale; separate from measurement scale |
| Data leakage | Giving training or preparation information unavailable at prediction or evaluation time |
| Training / validation / test | Learn from examples, compare possible rules on other histories, then check the chosen rules on engines kept out of both steps. We call the last set “held out.” |
| Fixed validation | The same three development engine groups reserved for comparing fitted models and choosing booking triggers |
| Grouped cross-validation | Repeatedly fit on some training engine groups and score on different training engine groups. Each fold fits its own preprocessing. |
| Conservative group | Equal raw unit IDs linked across subsets for split safety, without proving physical identity |
| Quarantine | Retained data excluded from modeling due to a possible related test history |
| Pearson correlation r | Linear association from −1 to +1; not proof of causation or forecasting skill |
| Retrospective stage | A historical group formed using known true RUL; never an available model input |
| Confounding / regime shift | Other factors can explain an association / held-out operating conditions differ from training |
| MAE / RMSE | Mean absolute error (MAE) averages the size of the mistakes. Root mean squared error (RMSE) gives extra weight to big mistakes. If two predictions miss by 0 and 10 flights, MAE is 5 flights and RMSE is about 7.1 flights. Lower is better for both. |
| Macro average | Compute a score per group and then average the group scores. In the model metrics, each conservative engine group gets equal weight. |
| Baseline | A simple reference used to judge how much a more complex model adds. The constant reference always predicts the training mean RUL. The age baseline subtracts the current cycle from typical training lifetime and floors the result at zero. |
| Linear regression | Learns how much weight to give each input and adds their contributions to estimate flights left directly |
| Random forest | Averages estimates from many decision trees. Each tree asks a series of questions about the flight, such as whether a temperature exceeds a certain value. |
| Lifetime Ridge | First estimates total lifetime, then subtracts the flights already completed. Ridge limits the size of the weights the model learns. We used α = 100 and set negative answers to zero. [Technical definition](09-task7-solution-design.md#model-selection) |
| NASA score / late-prediction rate | The score penalizes large mistakes and gives more weight to overestimates. The rate counts how often a forecast says more flights remain than really do. Many overestimates can occur on one engine. |
| Booking trigger | The forecast that prompts a booking. For linear regression and Lifetime Ridge the planner books the first time the estimate is five flights or fewer. |
| Lead time | The wait between booking and the workshop visit. In this example, a booking after flight 52 gives a visit after flight 57. |
| Simulated failure | The engine reaches its limit before or at the planned visit, or gets no warning at all. We count one outcome per engine. |
| Cost per flight | Total hypothetical cost of visits and disruption divided by the flights completed under that plan. Counting stops when an engine leaves service. |
| CRISP-DM | Business understanding, data understanding, preparation, modeling, evaluation and practical implications |
| Manifest / SHA-256 | A record of version inputs/artifacts / a content hash identifying exact file bytes, not proving upstream authenticity |

Read the source register for sensor definitions, the model report for training choices and the test report for results. [References](references.md) · [Implementation](10-task8-implementation.md) · [Test evaluation](12-task9-test-evaluation.md)

## AI-use declaration

GR05 used OpenAI Codex to assist with drafting and updating these definitions. [AI assistance log](ai-use-log.md)
