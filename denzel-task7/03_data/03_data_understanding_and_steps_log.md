# Data understanding & preparation — what we found, what we did, and the record of every step

> **Why this file exists:** Task 3 asks us to understand and analyse the data; the professor wants straightforward records of our steps. This file (a) explains the Task 3/4 results in plain language, (b) keeps a step-by-step log with the reason and evidence file for each step, and (c) gives the raw-vs-processed comparison Task 6 requires.
>
> **Supports:** Task 3, Task 4, Task 6 ("describe data and list results of EDA", "describe steps to prepare dataset", "list difference between raw data source and preprocessed data").
>
> **Detailed sources in the repo:** `findings.html` (Task 3), `preparation.html`, `docs/06-data-preparation.md`, `notebooks/02-preprocessing.ipynb`, `reports/results/task4/`.
> Cross-checked against the repo docs (`docs/05`–`07`) on 26 Nov 2026.

---

## 1. The data in one picture

```
 RAW (one row = one moment in a flight)          PREPARED (one row = one completed flight)
 ───────────────────────────────────────          ──────────────────────────────────────────
 14,159,058 readings · 47 fields · 6 blocks  ──►  1,542 flights · 45 features + metadata + RUL
 altitude, speed, temperatures, pressures …        means, spreads, trailing averages, changes,
 in ft, °R, psia                                    physical ratios · in m, K, kPa, kg/s
```

**Example of one prepared entry:** DS01 · engine 1 · flight 1 summarises **4,498 readings**: mean altitude 2,669.3 m, mean T48 916.7 K, true RUL 99 flights; no "change since previous flight" yet because it is the first flight.

## 2. Key findings in plain language (Task 3 → Task 4)

| # | Finding | Why it matters | What we did |
|---|---|---|---|
| F1 | No missing (non-finite) or physically impossible values in the selected predictors | Clean simulator output | No readings deleted; pipeline stops if keys/labels are inconsistent |
| F2 | Raw readings are moments inside a flight; RUL only changes once per flight | Modelling moments would repeat the same label thousands of times | Summarise to one row per completed flight |
| F3 | Sensor values depend strongly on flight conditions (non-linear engine model) | Raw sensor trends mix "how flown" and "how worn" | Keep flight-condition means; add spreads, trailing means, changes and physical ratios |
| F4 | Fault onset and life length depend on flight class | Cycles are not a fair clock | Flight class kept for coverage diagnostics; errors to be reported per class |
| F5 | P2 is the fan-inlet total pressure (confirmed from journal Table 5) | Task 4 keeps a selected 17-channel representation (4 W + 13 X_s) | P2 excluded from this representation |
| F6 | Simulator-only variables θ (health parameters) and X_v (virtual sensors) are in the files | No real airline can measure them; using them = cheating | Excluded from model inputs |
| F7 | ID 10 is a test engine in DS01 but a development engine in DS02 | Independence cannot be proven → possible leakage | DS02 unit 10 (82 flights) quarantined from training, validation and scoring |
| F8 | Very few independent engine histories (19) | Averages can be dominated by one engine | Validation engines fixed by policy (IDs 5, 6, 18); per-engine reporting |
| F9 | Units are imperial (ft, °R, psia) | Readers and physics checks need SI | Converted to m, K (Rankine → Kelvin, not Celsius), kPa, kg/s; raw files unchanged |
| F10 | Test data was looked at during Task 3 | Slight risk of biased choices | Documented; test used once for final scoring only |

## 3. Step log (traceable record)

| Step | Task | What | Why | Evidence (repo path) | Result |
|---|---|---|---|---|---|
| 1 | 2 | Select dataset and subsets DS01 + DS02 | Realistic, documented, manageable size | README, this folder | Lecturer approved topic and dataset |
| 2 | 2 | Download from Kaggle, record source labels and hashes | Reproducibility | `reports/results/source_metadata.json`, `task4/manifest.json` | Original NASA version match still unproven |
| 3 | 3 | Inspect HDF5 structure (6 blocks × dev/test) | Know what each array is | `findings.html` | 47 stored fields mapped |
| 4 | 3 | Data types, distributions, missing values, anomalies | Data quality report | `findings.html` | 0 non-finite, 0 impossible values (F1) |
| 5 | 3 | EDA: sensor trajectories vs RUL by engine and flight class | Understand degradation signal | `findings.html` | F3, F4 |
| 6 | 3→4 | Detect unit-10 ID conflict | Avoid leakage | `preparation.html` §03 | Quarantine (F7) |
| 7 | 4 | Unit conversion | Common units | `scripts/prepare_data.py` | SI units (F9) |
| 8 | 4 | Flight-level summarisation: 17 means + 17 spreads + reading count | One row per decision point | `notebooks/02-preprocessing.ipynb` | 1,542 flights |
| 9 | 4 | Backward-only history features: 3 trailing means, 3 previous-flight changes; 4 physical combinations | Capture trends without using the future | `reports/results/task4/feature_catalog.csv` | 45 numeric candidates |
| 10 | 4 | Fill 57 expected gaps (first-flight changes = 3 features × 19 histories) with training medians + 3 missingness indicators | No silent information loss | `docs/06-data-preparation.md` | No missing inputs |
| 11 | 4 | Encode source (DS01/DS02) as 2 indicators; scale with training means/stds only | Fair, leakage-free scaling | same | 50 model inputs; 20-column baseline set |
| 12 | 4 | Split by engine: train 574 / validation 343 / test 543 / quarantine 82 | Engines never in two splits | `preparation.html` §03 | Six conservative training groups |
| 13 | 4 | Version and checksum: `task4-v1-f8ab427897d5` | Reproducibility | `manifest.json` | Changed inputs → new version |
| 13b | 5 | Descriptive analysis on 574 training flights: T48–RUL r negative in 7/7 histories (−0.54 to −0.30); Nc sign varies; no universal threshold | Hypotheses H1–H4 | `docs/07-task5-descriptive-analysis.md`, `analysis.html` | Candidates for modelling |
| 14 | 7 | Design models, metrics, experiments | Next CRISP-DM phase | [`../05_task7_solution_design/`](../05_task7_solution_design/) | This branch |
| 15 | 8–9 | Implement, validate, enhance, test | CRISP-DM Modeling + Evaluation | [`docs/10`](../../docs/10-task8-implementation.md)–[`14`](../../docs/14-task9-business-impact.md) | Done 3 Dec 2026 |

## 4. Raw vs processed — the comparison table (Task 6 requirement)

| Aspect | Raw source (HDF5) | Processed (Task 4 output) |
|---|---|---|
| Row meaning | One ordered reading within a flight | One completed flight |
| Rows | 14,159,058 | 1,542 (train 574 · valid 343 · test 543 · quarantine 82) |
| Columns | 47 stored fields in 6 blocks (W, X_s, X_v, T, Y, A) | 45 physical/history features + metadata + RUL → 50 model inputs after encoding |
| Units | ft, °R, psia, lbm/s | m, K, kPa, kg/s |
| Simulator-only variables | Included (θ, X_v) | Excluded from inputs |
| Target | RUL repeated on every reading | One RUL per flight, stored separately from inputs |
| Missing values | None in selected predictors | 57 structural gaps (first flight has no "previous") filled + flagged |
| Scaling | None | Standardised with training statistics only |
| Partitions | Provided dev / test per subset | Engine-grouped train / validation / test + quarantine |
| Storage | Original `.h5`, never modified, outside Git | Versioned CSVs + labels + metadata, checksum-verified, outside Git |

Full numbers: `reports/results/task4/raw_processed_comparison.csv`.

## 5. Allocation by subset

| Subset | Original partition | Prepared split | Flights | Histories | Original readings |
|---|---|---|---|---|---|
| DS01 | dev | train | 370 | 4 | 2,789,639 |
| DS01 | dev | validation | 183 | 2 | 2,116,997 |
| DS01 | test | test | 341 | 4 | 2,735,232 |
| DS02 | dev | quarantine | 82 | 1 | 952,711 |
| DS02 | dev | train | 204 | 3 | 2,386,597 |
| DS02 | dev | validation | 160 | 2 | 1,924,139 |
| DS02 | test | test | 202 | 3 | 1,253,743 |

## 6. What the data understanding means for Task 7

1. **Regression on a tabular, flight-level table** (not raw time series) → classical ML models fit naturally.
2. **Non-linear sensor response + flight-profile effects** → include a non-linear model; keep flight-condition features.
3. **Few engines** → simple, regularised models; grouped validation; per-engine reporting; be cautious with deep learning.
4. **Healthy early life looks alike** → consider capping the RUL target (experiment E4).
5. **Asymmetric business risk** → evaluate with NASA score, late rate and decision simulation.

---
Numbers in sections 1, 3–5 are taken from our published Task 4 page (`preparation.html`, 2026-11-11).
