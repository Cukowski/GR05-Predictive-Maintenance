# Data Inventory & Access Report — N-CMAPSS (DS01 + DS02)

> **Why this file exists:** Task 2 requires a *Data Inventory & Access Report (sources, formats, access methods, constraints)*. This is that report in one place, written so a non-technical reader can follow it and a technical reader can reproduce the access.
>
> **Supports:** Task 2 (deliverable), Task 3 (context for EDA), Task 6 (Dataset section).
>
> Cross-checked against `docs/03-data-inventory-access.md` and `data/README.md` on 26 Nov 2026.

---

## 1. Summary card

| Item | Value |
|---|---|
| Dataset | **N-CMAPSS** — "Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions" (a.k.a. *Turbofan Engine Degradation Simulation Data Set-2*) |
| Creators | M. Arias Chao (ETH Zürich), C. Kulkarni (KBR / NASA Ames), K. Goebel, O. Fink (ETH Zürich) |
| Publisher / host | NASA Ames Prognostics Center of Excellence (PCoE) Data Repository |
| Descriptor paper | Arias Chao et al. (2021), *Data* 6(1), 5. doi:10.3390/data6010005 |
| Licence | Paper: **CC0 1.0**; Kaggle page label: *U.S. Government Works* (recorded separately in `docs/03`, not treated as the same statement) |
| Format | **HDF5** (`.h5`), one file per subset |
| Subsets used | **DS01** (10 engines) and **DS02** (9 engines) → 19 engine histories |
| Raw volume (DS01 + DS02) | **14,159,058** ordered readings, 47 stored fields in six aligned blocks (from our Task 4 manifest) |
| Prepared volume | **1,542** completed flights (one row per flight), 45 physical/history features + metadata + RUL |
| Target | RUL in flight cycles (provided as `Y`) |
| Personal data | None (simulated engines) — no GDPR concern |

## 2. Sources

| # | Source | URL / location | Role | Status |
|---|---|---|---|---|
| S1 | NASA PCoE Data Set Repository (current host) | nasa.gov → Intelligent Systems Division → Discovery and Systems Health → PCoE → Data Set Repository | **Official source**; lists "Turbofan Engine Degradation Simulation Data Set-2" | Reference |
| S2 | Original repository address cited in the paper | `https://ti.arc.nasa.gov/tech/dash/groups/pcoe/prognostic-data-repository/` | Historical address; now redirects/moved | Cite as in paper |
| S3 | Kaggle redistribution `bishals098/nasa-cmapss-2-engine-degradation` (v1, updated 10 Aug 2025) | kaggle.com/datasets/bishals098/nasa-cmapss-2-engine-degradation | **Actual acquisition route** | Local hashes recorded; match with NASA original unproven |
| S4 | Descriptor paper (open access) | MDPI *Data* 6(1):5; ETH Research Collection copy (CC BY 4.0) | Variable definitions, generation method, units | Read in full |
| S5 | PHM Society 2021 Data Challenge description | data.phmsociety.org (2021 Data Challenge PDF) | Evaluation metric context (0.5·RMSE + 0.5·NASA score) | Reference only |
| S6 | DASHlink "Flight Data for Tail 687" | NASA DASHlink resource 664 | The real flight recordings used as simulator input | Background only (not downloaded) |

**Provenance risk:** our Task 4 report notes that the *source labels are recorded but matching the local download to an original NASA version remains unproven.* Action: compare file names, sizes and checksums of our local files with the NASA S3 package, and record the result in `reports/results/task4/manifest.json`.

## 3. Formats and structure

Each `.h5` file contains a **development** set (`_dev`) and a **test** set (`_test`), each with six blocks:

| Block | Name in file | Content | Count | Used as model input? |
|---|---|---|---|---|
| W | `W_dev` / `W_test` | **Scenario descriptors** (flight conditions): altitude, Mach, throttle-resolver angle (TRA), fan-inlet temperature T2 | 4 | ✔ (as flight context) |
| X_s | `X_s_dev` / `X_s_test` | **Measured sensors**: fuel flow Wf, fan speed Nf, core speed Nc, temperatures T24/T30/T48/T50, pressures P15/P2/P21/P24/Ps30/P40/P50 | 14 | ✔ (13; P2 excluded in Task 4) |
| X_v | `X_v_dev` / `X_v_test` | **Virtual sensors** (not measured on real engines): e.g. stall margins, internal flows | 14 | ✘ — would not exist in practice |
| T (θ) | `T_dev` / `T_test` | **Hidden health parameters** (efficiency/flow modifiers of fan, LPC, HPC, HPT, LPT) | 10 | ✘ — this is the "answer key" of the simulator |
| Y | `Y_dev` / `Y_test` | **RUL label** in flight cycles | 1 | Target only |
| A | `A_dev` / `A_test` | **Auxiliary**: unit, cycle, flight class Fc, health state hs | 4 | Grouping/ordering only; hs, Fc for diagnostics |

Plus name arrays (`W_var`, `X_s_var`, …) that label the columns.

**Units in the raw files:** altitude ft, temperatures °R (Rankine), pressures psia, flows lbm/s or pps. Task 4 converts to metres, **Kelvin** (not Celsius — Rankine is an absolute scale), kPa and kg/s; the raw files are never modified.

## 4. Volume and coverage per subset

| Subset | Engines | Failure modes (paper) | Flight classes | Rows in paper | Our prepared flights |
|---|---|---|---|---|---|
| DS01 | 10 (dev 6, test 4) | 1 — high-pressure turbine (HPT) degradation | 1, 2, 3 | 7.6 M | 894 (370 train + 183 valid + 341 test) |
| DS02 | 9 (dev 6, test 3) | 2 — HPT; and HPT + low-pressure turbine (LPT) | 1, 2, 3 | 6.5 M | 648 (204 train + 160 valid + 202 test + 82 quarantine) |
| **Total** | **19 histories** | | | ≈ 14.1 M | **1,542** |

DS02's split (training units 2, 5, 10, 16, 18, 20; test units 11, 14, 15) is stated in the paper.

## 5. Access method (how to reproduce)

1. Download the N-CMAPSS package from the NASA PCoE repository (or the Kaggle mirror, then verify).
2. Place `N-CMAPSS_DS01-005.h5` and `N-CMAPSS_DS02-006.h5` under `data/raw/` (see `data/README.md`) (git-ignored — raw data never goes into Git).
3. Read with Python `h5py` (block by block — the files are large; do not load everything into memory at once).
4. Run `python scripts/prepare_data.py` → creates the versioned folder `data/processed/task4-v1-f8ab427897d5/` with checksums.
5. `reports/results/task4/manifest.json` records hashes of raw bytes, code, configuration and package versions; changed inputs create a new version.

## 6. Constraints

| Type | Constraint | Consequence / mitigation |
|---|---|---|
| **Legal** | CC0 1.0 (paper) / U.S. Government Works (Kaggle label) — both permit academic use | Cite Arias Chao et al. (2021); keep both labels recorded |
| **Technical** | Large HDF5 arrays (millions of rows at sub-flight resolution) | Chunked reading; flight-level summarisation in Task 4; raw data outside Git |
| **Technical** | Reading count per flight is a proxy for flight length, not verified seconds | Used as `n_readings`, not as hours |
| **Scientific** | **Simulated** data (C-MAPSS non-linear model), not real failures | All conclusions labelled as simulation-based |
| **Scientific** | **Accelerated ageing**: ~60–100 flights to end of life vs thousands of cycles in service | Report relative results; no absolute cost claims |
| **Scientific** | Only flow/efficiency faults of rotating components; no vibration or oil sensors | Scope limited to gas-path degradation |
| **Scientific** | Very few independent engines (19; six conservative training groups) | Grouped validation, per-engine reporting, caution on generalisation |
| **Scientific** | Same ID in two subsets (unit 10: DS01 test, DS02 dev); independence unresolved | DS02 unit 10 quarantined (82 flights) |
| **Scientific** | Simulator-only variables (θ, X_v) present in files | Excluded from inputs — would be leakage / unrealistic |
| **Process** | Test data was viewed during Task 3 exploration | Documented; test used once for final scoring; no tuning on test |
| **Organisational** | Team of two, semester timeline | DS01 + DS02 only (not all eight subsets) |
| **Ethical** | No personal data; results not suitable for operational aviation use | Stated in every report |

## 7. Why DS01 + DS02 (and not all subsets)?

* **DS01**: single, clear failure mode (HPT) → easier to understand degradation signals.
* **DS02**: adds a second failure mode and is the subset the authors used for data-driven prognostics [Arias Chao et al., 2020, cited in the 2021 paper] → literature comparison.
* Together ≈ 14 M raw rows — large enough to be realistic, small enough for laptops and a semester project.
* Same schema → they can be integrated (Task 4 "integrate multiple datasets").

---
Sources: Arias Chao et al. (2021); NASA PCoE Data Set Repository; PHM Society 2021 Data Challenge; our Task 4 report and manifest. See [`../references.md`](../references.md).
