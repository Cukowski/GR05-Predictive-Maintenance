# Glossary — every term in this branch, in plain language

> **Why this file exists:** The Introduction task asks for a glossary of key terms, and our goal is that anyone — with or without machine-learning knowledge — can read this project. Terms are grouped by topic and alphabetical within each group.

---

## A. Maintenance & business

| Term | Plain-language meaning |
|---|---|
| **AOG (Aircraft on Ground)** | An aircraft that cannot fly because of a technical problem; very costly (lost flights, replacement aircraft, passenger compensation). |
| **Condition-based maintenance (CBM)** | Acting when a measured condition crosses a limit (e.g. temperature too high). |
| **Corrective / reactive maintenance** | Repair after something breaks ("run to failure"). |
| **Cost per flight cycle** | Total maintenance cost divided by flights flown. Our main business KPI: it rewards using as much engine life as is safe. |
| **Fixed-interval / preventive maintenance** | Maintenance after a fixed number of hours or cycles, regardless of actual condition. |
| **KPI (Key Performance Indicator)** | A number that tells whether we reach a goal. |
| **Lead time** | Flights needed between deciding to remove an engine and actually removing it (booking a shop slot, moving a spare). We assume 5. |
| **Lessor** | Company that owns engines/aircraft and leases them to airlines. |
| **LLP (Life-Limited Part)** | Engine part that must be replaced after a certified number of cycles. |
| **MRO (Maintenance, Repair & Overhaul)** | The maintenance industry and its spending. |
| **OEM (Original Equipment Manufacturer)** | The engine maker (e.g. CFM, Pratt & Whitney, Rolls-Royce). |
| **Power-by-the-hour (PBH)** | Contract where the airline pays the OEM a fixed rate per flight hour and the OEM covers shop-visit costs. |
| **Predictive maintenance (PdM)** | Forecasting *when* maintenance will be needed and planning ahead. |
| **Safety buffer** | Extra flights of margin added to the lead time so that prediction errors don't cause failures. |
| **Safety-first fixed interval** | Our realistic benchmark: the longest fixed interval at which ≤ 2 % of past engines would have failed first. |
| **Shop visit** | Removing an engine and sending it to a workshop for overhaul; costs from hundreds of thousands to millions of USD. |
| **Spare engine** | Engine kept (bought or leased) to replace one that is in the shop. |
| **Stakeholder** | Anyone affected by or deciding about the project (planner, finance, MRO, OEM, lessor, safety). |
| **Stub life** | Remaining life of a part that is thrown away when it is replaced early. |
| **Trigger** | The predicted-RUL value at which a removal is booked (e.g. "RUL ≤ 12 flights"). |
| **Unscheduled removal** | An engine removed unexpectedly; reported to cost about 30–50 % more than a planned removal, plus disruption. |
| **Value proposition** | One sentence saying who benefits from our solution and how. |
| **Wasted life** | Flights an engine could still have flown when it was removed. |

## B. Aircraft engines & N-CMAPSS

| Term | Plain-language meaning |
|---|---|
| **C-MAPSS** | NASA's computer model of a large commercial turbofan engine (Commercial Modular Aero-Propulsion System Simulation). |
| **N-CMAPSS** | The "new" C-MAPSS dataset (2021): simulated engines flying real flight routes until failure. |
| **DASHlink Tail 687** | Real flight recordings from a commercial aircraft, used as the flight conditions in N-CMAPSS. |
| **DS01, DS02** | The two N-CMAPSS subsets we use (10 and 9 engines). |
| **Development / test set (dev/test)** | The two partitions inside each N-CMAPSS file. |
| **Flight class (Fc)** | Route length group: 1 short (1–3 h), 2 medium (3–5 h), 3 long (> 5 h). Each engine flies one class for life. |
| **Flight cycle** | One flight: take-off to landing. RUL is counted in cycles. |
| **Flight profile** | How a flight is flown (length, altitude, speed, thrust). In N-CMAPSS it changes *when* abnormal wear starts. |
| **Fan, LPC, HPC, HPT, LPT** | Engine parts: fan, low-/high-pressure compressor, high-/low-pressure turbine. |
| **Health index (HI)** | A 0–1 number for engine health; end of life when it reaches 0. |
| **Health parameters θ (T block)** | The simulator's hidden efficiency/flow values for each part. Not measurable on real engines → never used as input. |
| **hs (health state)** | 1 = healthy (normal wear), 0 = abnormal degradation has started. |
| **Initial / normal / abnormal degradation** | Wear from manufacturing tolerances / everyday use (linear) / a developing fault (exponential). |
| **Mach** | Speed relative to the speed of sound. |
| **Non-linear system model** | Equations where effects are not simply proportional or additive; here sensors = F(flight conditions, wear). |
| **Onset (t_s)** | Flight at which abnormal degradation starts. |
| **Rankine (°R)** | Absolute temperature scale used in the raw data; converted to Kelvin. |
| **Scenario descriptors W** | Flight conditions: altitude, Mach, throttle angle (TRA), fan-inlet temperature (T2). |
| **Sensors X_s** | The 14 measured signals (temperatures, pressures, speeds, fuel flow). |
| **T48** | Exhaust gas temperature after the high-pressure turbine — a classic engine-health indicator. |
| **TRA (Throttle-Resolver Angle)** | Throttle position, i.e. how hard the engine is pushed. |
| **Virtual sensors X_v** | Quantities the simulator computes but real engines don't measure; excluded. |

## C. Data & process

| Term | Plain-language meaning |
|---|---|
| **CRISP-DM** | Six-phase process for data projects: business understanding, data understanding, data preparation, modelling, evaluation, deployment. |
| **Data leakage** | When a model accidentally gets information it would not have in real life (e.g. the future, or the answer) — makes results look too good. |
| **EDA (Exploratory Data Analysis)** | First look at the data: structure, distributions, quality, patterns. |
| **Feature** | One input column for the model (e.g. mean T48 in a flight). |
| **Feature engineering** | Creating new, more informative features (e.g. trailing averages, pressure ratios). |
| **HDF5 (.h5)** | File format for large numerical arrays. |
| **Imputation** | Filling missing values (we use training medians + a "was missing" flag). |
| **Quarantine** | Data kept aside and used for nothing, because it might leak (DS02 unit 10). |
| **Raw vs processed data** | Original files vs the cleaned, summarised, versioned table the model uses. |
| **Scaling / standardisation** | Putting features on comparable scales (mean 0, std 1) using training statistics only. |
| **Trailing mean / causal feature** | Average over the current and previous flights only — never future ones. |
| **Versioned dataset** | Dataset with an ID and checksums so results can be reproduced exactly (`task4-v1-f8ab427897d5`). |

## D. Machine learning & evaluation

| Term | Plain-language meaning |
|---|---|
| **α-band accuracy** | Share of predictions within ±20 % of the true RUL. |
| **Baseline model** | A deliberately simple model every real model must beat. |
| **Bias (of a model)** | Average error direction: positive = tends to be late/optimistic. |
| **Critical zone** | Flights where true RUL ≤ 20 — where removal decisions are made. |
| **Cross-validation (grouped)** | Repeatedly training on some engines and testing on others, so no engine is in both. |
| **Decision tree** | Model of if-then splits ("if T48 > x and altitude < y then …"). |
| **Deep learning (LSTM, CNN)** | Neural networks that can read raw time series; powerful but data-hungry and harder to explain. |
| **Early / late prediction** | Predicting fewer / more flights left than reality. Late is the dangerous one. |
| **Gradient boosting** | Trees added one by one, each correcting the previous errors. |
| **Hyperparameter** | A setting chosen before training (e.g. number of trees). |
| **Lifetime Ridge** | Our Task 9 enhanced model: a Ridge model predicts the engine's total lifetime from flight features, then the flights already flown are subtracted to give RUL. Think of it as the age baseline corrected by sensors. |
| **Late-prediction rate** | Share of predictions that are late. |
| **MAE** | Mean absolute error — average size of the error in flights. |
| **NASA score** | Asymmetric error score that punishes late predictions more than early ones. |
| **Overfitting** | Model memorises training engines and performs worse on new ones. |
| **PHM** | Prognostics and Health Management — the field of predicting and managing asset health. |
| **Prognostics** | Predicting the future condition / remaining life of an asset. |
| **Quantile regression (q = 0.3)** | Predicts a value the truth exceeds ~70 % of the time — a cautious estimate. |
| **Random Forest** | Average of many decision trees trained on random samples; handles non-linear effects. |
| **Regression** | Predicting a number (vs classification = predicting a category). |
| **Ridge regression** | Linear model with a penalty that keeps weights stable. |
| **RMSE** | Root mean squared error — like MAE but punishes big misses more. |
| **RUL (Remaining Useful Life)** | Flights an engine can still fly before end of life. |
| **RUL cap (piecewise-linear target)** | Training target limited to a maximum (e.g. 65) because early-life RUL cannot be read from sensors. |
| **Supervised learning** | Learning from examples where the right answer (label) is known. |
| **Train / validation / test split** | Data for learning / for choosing / for the final, one-time check. |
