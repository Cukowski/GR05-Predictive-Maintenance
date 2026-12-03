# Task 7.2 — System workflow: from raw engine data to a maintenance decision

> Denzel's design draft, 26 November. The [integrated design](../../docs/09-task7-solution-design.md) records the current choices for Tasks 8 and 9.

> **Why this file exists:** Task 7 requires us to *design the system workflow from input data to prediction / output*. Deliverable: **"System architecture diagram"**. The diagrams below render automatically on GitHub (Mermaid). The key design idea: **the output of our system is a maintenance recommendation, not just a number.**
>
> **Supports:** Task 7 (architecture), Task 8 (implementation blueprint), Task 6 slide 28.

---

## 1. Big picture (for non-technical readers)

```mermaid
flowchart LR
    A["✈️ Engine flies<br>(sensors record)"] --> B["🧹 Clean & summarise<br>the flight"]
    B --> C["🧠 Model estimates<br>flights remaining"]
    C --> D{"⚖️ Is RUL ≤<br>lead time + safety buffer?"}
    D -- "No" --> A
    D -- "Yes" --> E["📅 Planner books shop slot<br>& positions spare engine"]
    E --> F["🔧 Planned removal<br>(standard cost, no surprise)"]
    F --> G["📝 Shop findings feed<br>back into the data"]
    G --> C
```

## 2. Technical architecture (offline project + deployment concept)

```mermaid
flowchart TB
    subgraph S1["1 · Data layer (Task 2–4)"]
        R[("Raw N-CMAPSS HDF5<br>DS01, DS02<br>never modified")] --> V["Validation checks<br>keys, labels, finite values"]
        V --> U["Unit conversion<br>ft→m, °R→K, psia→kPa"]
        U --> AGG["Flight-level summary<br>means, spreads, reading count"]
        AGG --> FE["Causal feature engineering<br>trailing means, Δ previous flight,<br>physical ratios"]
        FE --> SPL["Engine-grouped split<br>train / validation / test / quarantine"]
        SPL --> VER[("Versioned dataset<br>task4-v1-f8ab427897d5<br>+ checksums")]
    end

    subgraph S2["2 · Modelling layer (Task 7–8)"]
        VER --> PIPE["Pipeline: impute + scale<br>(fitted on training only)"]
        PIPE --> M0["Baselines<br>mean RUL · age-based"]
        PIPE --> M1["Linear regression<br>(Ridge tested in Task 9)"]
        PIPE --> M2["Random Forest"]
        PIPE --> M3["Gradient boosting<br>(cautious quantile)"]
        PIPE --> M4["Lifetime Ridge<br>(added in Task 9)"]
        M0 & M1 & M2 & M3 & M4 --> CV["Engine-grouped CV +<br>fixed validation engines"]
    end

    subgraph S3["3 · Evaluation layer (Task 7–9)"]
        CV --> KPI["Model KPIs<br>MAE, RMSE, NASA score,<br>late rate, critical zone"]
        CV --> DEC["Decision simulation<br>trigger = lead time + buffer<br>(safety first, then cost)"]
        DEC --> BIZ["Business KPIs<br>failures, wasted life,<br>cost per flight"]
        KPI & BIZ --> SEL["Model selection rule"]
        SEL --> TEST["Test set — scored ONCE"]
        TEST --> ERR["Error analysis<br>per engine, per flight class"]
    end

    subgraph S4["4 · Deployment concept (not built)"]
        SEL --> SRV["Scoring after each flight"]
        SRV --> DASH["Planner view<br>RUL, uncertainty, alert"]
        DASH --> MON["Monitoring: drift in<br>sensors, error vs findings"]
        MON -. retrain .-> PIPE
    end
```

## 3. Step-by-step description

| # | Step | Input | Output | Owner (role) | Implemented in |
|---|---|---|---|---|---|
| 1 | Validate raw data | HDF5 files | Pass/fail report | Data engineer | `scripts/prepare_data.py` |
| 2 | Convert units | Raw arrays | SI arrays | Data engineer | same |
| 3 | Summarise each flight | ~thousands of readings per flight | 1 row per flight | Data engineer | same |
| 4 | Engineer causal features | Flight rows | 45 features | Analyst | same; catalogue in `feature_catalog.csv` |
| 5 | Split by engine | Feature table | train/valid/test/quarantine | Analyst | same |
| 6 | Version & checksum | Splits | `task4-v1-…` + manifest | Data engineer | `manifest.json` |
| 7 | Fit pipeline + model | Training split | Trained model file | Analyst | Task 8 notebook; prototype `06_code/05_…py` |
| 8 | Predict RUL | Validation/test features | RUL per flight (+ uncertainty) | Analyst | same |
| 9 | Apply decision rule | Predicted RUL, lead time, buffer | "book removal" / "keep flying" | Stakeholder (planner) | `06_code/pdm_business.py` |
| 10 | Evaluate | Predictions + decisions | Model + business KPIs | Analyst / PM | `06_code/rul_metrics.py`, `pdm_business.py` |
| 11 | Report | KPIs, error analysis | Task 8/9 reports | Project manager | repo docs |

## 4. Interfaces (what goes in and out)

**Input per completed flight (model features):** flight-condition means/spreads (altitude, Mach, throttle angle, inlet temperature), 13 sensor means/spreads, reading count, trailing means and previous-flight changes (T48, Nc, Wf), four physical ratios/differences, two source indicators, three missingness flags → **50 numbers**.

**Model output:** `predicted_RUL` (flights), optionally `RUL_lower` (cautious quantile) and tree spread.

**Decision output (what the planner receives):**

| Field | Example |
|---|---|
| Engine | DS01-unit-7 |
| After flight | 52 |
| Predicted RUL | 14 flights (cautious: 11) |
| Trigger | 12 = 5 lead time + 7 buffer |
| Recommendation | Keep flying — re-check after next flight |
| Confidence note | Uncertainty above fleet average → engineer review |

## 5. Design principles

1. **No future information:** every feature uses only the current and earlier flights.
2. **Fit on training only:** imputation and scaling live inside the model pipeline.
3. **Engines never cross splits;** related IDs quarantined.
4. **Safety first, then cost:** triggers tuned under a failure constraint.
5. **Human in the loop:** the system recommends; engineers and the approved maintenance programme decide.
6. **Reproducible:** versioned data, fixed random seeds, one-command scripts.

## 6. What a real deployment would add (outlook, not graded)

Streaming ingestion from the aircraft, integration with the maintenance information system / work-order planning, model monitoring and retraining when sensors drift or when shop findings disagree with predictions, and regulatory acceptance as decision support within the approved maintenance programme.
