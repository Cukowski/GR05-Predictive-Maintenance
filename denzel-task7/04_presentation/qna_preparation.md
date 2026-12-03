# Q&A preparation — questions to expect and how to answer them

> **Why this file exists:** If we had to present tomorrow, these are the areas the professor is most likely to probe, given her feedback on the business case and the deliverables. Each answer is short enough to say aloud, with the file that backs it up.
>
> **Supports:** Task 6 (presentation), Task 7 (defending design choices).

---

## A. Business case

**A1. "How exactly does this save a company money?"**
Money is saved at the *decision*, not the prediction. Three main levers: (1) surprise removals become planned ones, avoiding a 30–50 % premium plus disruption; (2) engines fly closer to their real limit, so fewer shop visits are needed per flight flown; (3) spares can be bought or leased later and fewer "just in case". In our scenario model, the RUL policy needed about 19 % less maintenance spend per flight than a safety-first fixed schedule, with zero failures. → `02_business_case/02_value_and_savings.md`, script 01.

**A2. "Your data is simulated. Isn't the business case made up?"**
The cost figures are labelled scenario inputs inside published ranges, and we test them with a sensitivity analysis. The *mechanism* transfers to real fleets; the absolute dollars do not, because N-CMAPSS uses accelerated ageing (~60–100 flights vs thousands of cycles). We report relative results only.

**A3. "Who is the customer?"**
The airline maintenance planner as primary user; finance as budget owner; and — under power-by-the-hour contracts — the engine manufacturer, which carries shop-visit cost and therefore profits from longer safe time on wing. Also MRO shops (capacity planning) and lessors (asset value).

**A4. "What is the problem with engines being removed/bought before complete degradation?"**
Without a reliable remaining-life estimate, operators use conservative fixed intervals and keep spares early. In our simulation a safety-first fixed interval used only ~71 % of engine life — the other ~29 % was paid for but never flown. RUL lets us recover most of that safely (~87 %).

**A5. "What are your KPIs and success criteria?"**
Two layers. Model KPIs: MAE and RMSE in flights, NASA's asymmetric score, late-prediction rate, critical-zone error. Business KPIs: in-service failure rate, wasted life, cost per flight cycle vs a safety-first schedule. Targets S1–S6, e.g. RMSE ≥ 40 % below the naive baseline, zero failures on validation engines with the chosen trigger. → `02_business_case/03_kpis_and_success_criteria.md`.

## B. Data

**B1. "Why N-CMAPSS and not real data?"**
Real run-to-failure engine data is practically unavailable: engines are maintained before failure, failures are rare and confidential. N-CMAPSS adds real flight routes and history-dependent fault onset to NASA's earlier C-MAPSS data, to make models more transferable.

**B2. "What is the difference between raw and processed data?"**
Raw: 14.2 M readings, one per moment of flight, 47 fields, imperial units. Processed: 1,542 flights, one row per completed flight, 45 features + metadata, SI units, scaled on training data only, split by engine. → table in `03_data/03_data_understanding_and_steps_log.md` §4.

**B3. "Why did you exclude θ and X_v?"**
They are the simulator's hidden health parameters and virtual sensors. A real engine does not report them; using them would be like giving the model the answer sheet.

**B4. "What is the unit-10 issue?"**
ID 10 is a test engine in DS01 and a development engine in DS02. We cannot prove they are independent, so DS02 unit 10 (82 flights) is quarantined from training, validation and scoring — a conservative choice against leakage.

**B5. "What does 'non-linear system model' mean, and why should we care?"**
The simulator calculates sensors from flight conditions and hidden wear with coupled non-linear equations. A high temperature can mean a demanding flight *or* a worn engine, and wear shows more strongly at high thrust. So we keep flight conditions as features and include a non-linear model (Random Forest). → `03_data/02_how_the_data_was_made.md`.

**B6. "Why does the flight profile matter?"**
The paper shows fault onset depends on flight profile: DS02 long-haul unit at cycle 19, medium at 24, short at 36. Cycles are not a fair clock, so one fixed interval is wrong for mixed fleets, and we report errors per flight class.

**B7. "You looked at the test data in Task 3 — isn't that a problem?"**
Yes, a small one; we documented it. We never tune on test data: models, hyperparameters and decision triggers are chosen on validation, and test is scored once.

## C. Models (Task 7)

> **Status after Task 9 (3 Dec 2026):** C1 below reflects the 26 November plan. For the final presentation, answer with the result: Task 8 fitted the two references, linear regression and random forest; Task 9 froze Lifetime Ridge as the enhancement. Age baseline led validation (RMSE 8.38); Lifetime Ridge led test (10.56) but its booking rule failed on 5 of 7 test engines; linear regression gave the only clear scenario saving (−22.6 % cost per flight, 0/7 failures).

**C1. "Why these models?"**
Baselines prove ML adds value (mean-RUL and age-based — the second thinks like a fixed schedule). Ridge regression is transparent. Random Forest handles the non-linear, interacting effects of flight conditions and wear and works with little data. Gradient boosting with a cautious quantile is the enhancement candidate because it builds the asymmetric cost into the prediction. → `05_task7_solution_design/01_model_selection.md`.

**C2. "Why not LSTM / CNN — the papers use them?"**
They lead the N-CMAPSS literature, but need many trajectories and raw time series; we have six independent training groups and a flight-level table. They are also harder to explain to a planner. We name them as future work.

**C3. "How do you prevent data leakage?"**
Engines never appear in two splits; scaling and imputation are fitted on training data only (and refitted inside each cross-validation fold); features only use current and past flights; RUL is stored separately; simulator-only variables excluded; test used once.

**C4. "How will you choose the final model?"**
On validation: first safety (late rate, failures under the decision rule), then NASA score and RMSE, then cost per flight in the scenario — not on RMSE alone. Ties go to the simpler, more explainable model.

**C5. "What if the model predicts too late?"**
Three protections: a safety buffer in the decision rule tuned on validation; a cautious quantile model; and the system only *recommends* — the approved maintenance programme and engineers keep authority.

**C6. "Isn't your validation set tiny?"**
Yes — 4 engine histories. So we add engine-grouped cross-validation on the development engines, report per-engine errors, and treat thresholds as uncertain (our toy experiment showed that triggers tuned on few engines can let some test engines fail).

## D. Method & process

**D1. "Where are you in CRISP-DM?"**
Phases 1–3 done (business understanding, data understanding, data preparation) plus the milestone; entering Modeling with Task 7. Real loops: unit-10 quarantine (data understanding → preparation), asymmetric cost → metrics (business → evaluation).

**D2. "Is it reproducible?"**
Raw files unchanged; processed data versioned as `task4-v1-f8ab427897d5` with checksums of data, code, configuration and packages; one command rebuilds it.

---

## Five areas to address proactively tomorrow (don't wait to be asked)

1. **Money mechanism** — show the trade-off chart (script 01) within the first 10 minutes.
2. **Asymmetric cost** — explain "late vs early" and why it changes our metrics (script 02).
3. **Raw vs processed** — have the comparison table on a slide.
4. **Flight profile + non-linear model** — Denzel's notes, with the cycles 19 / 24 / 36 example.
5. **Honest limits** — simulated, accelerated ageing, few engines, test exposure — and what we do about each.
