# 06_code — Code that vouches for the business case

> **Why this folder exists:** the professor asked for a stronger business case. These scripts show, with numbers you can reproduce in under two minutes, *how* an RUL model turns into maintenance decisions and money. Each script answers one business question and saves a figure you can put on a slide.
>
> **Supports:** Task 2 (value, KPIs), Task 6 (presentation evidence), Task 7 (model selection, evaluation metrics, experimental plan), Task 8/9 (baseline, metric code reused).

## ⚠️ Read this before presenting any number

Scripts 01–04 (and 05 by default) run on a **toy fleet** (`toy_fleet.py`) that copies the *recipe* of N-CMAPSS — flight classes, energy-driven fault onset, linear-then-exponential wear, non-linear sensor response — at a tiny scale. Costs are **hypothetical scenario values** inside publicly reported ranges.

So: **present relative results and logic, never "we will save X dollars".** Good phrasing: *"In a transparent scenario model, an RUL-based policy needed about 17–19 % less maintenance spend per flight than a safety-first fixed schedule, with no in-service failures — and that advantage disappears if model error exceeds roughly 30 %."*

Script 05 can run on our **real Task 4 data** — those are the results that go into the Task 8/9 reports.

## The scripts at a glance

| # | File | Business question | Key figure | Headline (toy run) |
|---|------|-------------------|-----------|--------------------|
| — | `toy_fleet.py` | — (simulator) | — | Fault onset ≈ 37 / 28 / 22 flights for short / medium / long-haul (paper's own example: 36 / 24 / 19) |
| — | `rul_metrics.py` | How do we score a model? | — | MAE, RMSE, NASA score, PHM21 score, late rate, α-band accuracy, critical-zone metrics |
| — | `pdm_business.py` | How does a prediction become cost? | — | 4 policies, decision rule, cost per flight cycle, safety-first tuning |
| 01 | `01_maintenance_policy_cost_simulator.py` | Does predictive maintenance beat what airlines do without a model? | `01_policy_comparison.png`, `01_sensitivity.png` | Predictive ≈ 19 % cheaper per flight than safety-first fixed interval, 0 failures, ~87 % vs ~71 % of life used. Savings turn negative when model error > ~30 % |
| 02 | `02_why_rmse_is_not_enough.py` | Why not judge models by RMSE alone? | `02_same_rmse_different_outcome.png` | Three models with RMSE ≈ 6.5 flights: the optimistic one lets 68 % of engines fail under the same rule |
| 03 | `03_from_prediction_to_decision.py` | What does the planner DO with a prediction? How big a safety buffer? | `03_trigger_tradeoff.png`, `03_planner_view.png` | Cost curve has a sweet spot; chosen trigger = 5 flights lead time + 7 buffer; on test ≈ 17 % cheaper, 0 failures |
| 04 | `04_flight_profile_and_nonlinearity.py` | What do the non-linear engine model and flight profiles mean for maintenance? | `04_flight_profile_and_nonlinearity.png` | One fleet-wide interval: short-haul engines waste ~22 flights each, failures only in long-haul. Random Forest ~20 % lower error than linear |
| 05 | `05_task7_model_comparison.py` | Which Task 7 model do we recommend? | `05_model_comparison_toy.png` | RF / boosting test RMSE ≈ 5.1 vs 7.7 (age baseline); 11–13 % cheaper per flight; cautious quantile model has the fewest late predictions |

## How to run (no experience needed)

```bash
# 1. open a terminal in this folder, then install the four libraries once
pip install -r requirements.txt

# 2. run any script; figures and tables land in outputs/
python 01_maintenance_policy_cost_simulator.py
python 02_why_rmse_is_not_enough.py
python 03_from_prediction_to_decision.py
python 04_flight_profile_and_nonlinearity.py
python 05_task7_model_comparison.py            # toy fleet
python 05_task7_model_comparison.py --cap 50   # same, with an RUL cap (experiment E4)
```

Runtime on a normal laptop: roughly 5–30 seconds per script. All outputs from our run are already committed in `outputs/`, so you can read the results without running anything.

### Running script 05 on our real Task 4 data

```bash
python 05_task7_model_comparison.py \
  --train-csv ../../data/processed/task4-v1-f8ab427897d5/<train file>.csv \
  --valid-csv ../../data/processed/task4-v1-f8ab427897d5/<validation file>.csv \
  --test-csv  ../../data/processed/task4-v1-f8ab427897d5/<test file>.csv \
  --target RUL --group source,unit --cycle cycle --cap 65
```

* Each CSV must hold **features + RUL + engine id + cycle** in one table (the docstring shows a 3-line join if Task 4 stores them separately).
* `--group source,unit` matters: DS01 unit 10 and DS02 unit 10 are different engines and must not be merged by accident.
* Never point `--train-csv` at the quarantine flights.
* Results are written with a `_real` suffix so they never mix with toy outputs.

## What each script proves, and what to say if challenged

**01 – Policy simulator.** *"Fixed intervals avoid failures only by throwing life away. Knowing RUL lets us fly closer to the limit safely."* If asked "aren't these numbers made up?": *"The costs are scenario inputs inside published ranges; we vary them in a sensitivity analysis. The conclusion is robust to the premium; it is NOT robust to model error, which is why accuracy is a business KPI."*

**02 – Same RMSE.** *"Being late is far more expensive than being early, so we use NASA's asymmetric score and the late-prediction rate next to RMSE, and we select models on business cost."*

**03 – Decision.** *"Our system's output is not a number; it is a recommendation: book the shop visit now, or keep flying. The safety buffer is tuned on validation data under a safety constraint, and checked once on test data."*

**04 – Flight profile & non-linearity.** *"A flight cycle is not a fair clock: long-haul cycles wear the engine more (the N-CMAPSS paper shows earlier fault onset for long flights). And sensors respond non-linearly to flight conditions and wear together, which is why we include flight-condition features and a non-linear model."*

**05 – Model comparison.** *"Every model is compared with two baselines — one that knows nothing, and one that thinks like a fixed-interval planner. A model is only recommended if it beats both on validation KPIs and on business cost."*

## Honest limitations (say them before the professor does)

1. The toy fleet is not N-CMAPSS; N-CMAPSS is not a real engine (simulated, accelerated ageing ~60–100 flights vs thousands of cycles in service).
2. Costs are hypothetical; only relative results are meaningful.
3. Triggers tuned on few engines may not hold on new ones: in script 05, models that met ≤ 2 % failures on validation still had 2–4 of 30 test engines fail. With our real data (~4 validation histories) this risk is larger → add margin, prefer the cautious quantile model, report failures per engine.
4. No model here is certified or deployable; aviation maintenance is regulated. The system is a decision-support concept.
