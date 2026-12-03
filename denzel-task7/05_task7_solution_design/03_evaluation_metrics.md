# Task 7.3 — Evaluation metrics definition

> Denzel's design draft, 26 November. The [integrated design](../../docs/09-task7-solution-design.md) records the current choices for Tasks 8 and 9.

> **Why this file exists:** Task 7 deliverable **"Evaluation metrics definition"**. The business reasoning behind the metrics and the success targets are in [`../02_business_case/03_kpis_and_success_criteria.md`](../02_business_case/03_kpis_and_success_criteria.md); this file gives the precise formulas the code implements, so Task 8 and Task 9 apply them identically.
>
> **Code:** [`../06_code/rul_metrics.py`](../06_code/rul_metrics.py), [`../06_code/pdm_business.py`](../06_code/pdm_business.py).

---

Notation: for prediction *j* = 1 … m, true RUL *yⱼ*, predicted RUL *ŷⱼ*, error **dⱼ = ŷⱼ − yⱼ** (positive = late).

## 1. Model metrics

| Metric | Formula | Unit | Better |
|---|---|---|---|
| MAE | (1/m) Σ \|dⱼ\| | flights | lower |
| RMSE | √[(1/m) Σ dⱼ²] | flights | lower |
| Bias | (1/m) Σ dⱼ | flights | close to 0 (slightly negative acceptable) |
| NASA score (mean) | (1/m) Σ sⱼ, with sⱼ = e^(dⱼ/10) − 1 if dⱼ > 0, else e^(−dⱼ/13) − 1 | — | lower |
| PHM21 score | 0.5 · RMSE + 0.5 · NASA score (mean) | — | lower |
| Late-prediction rate | (1/m) Σ 1[dⱼ > 0] | % | lower |
| α-band accuracy | (1/m) Σ 1[\|dⱼ\| ≤ max(0.2·yⱼ, 5)] | % | higher |
| Critical-zone versions | the metrics above on {j : yⱼ ≤ 20} | — | — |

**Notes**
* The NASA scoring function was introduced for the PHM08 challenge [Saxena et al., 2008] and is the evaluation metric proposed with N-CMAPSS [Arias Chao et al., 2021]; the PHM Society 2021 challenge combined it with RMSE.
* The *sum* version of the NASA score depends on the number of samples; we report the mean and compare only on the same set.
* If the RUL target is capped during training, metrics are still computed on the **true** RUL.

## 2. Business metrics (decision simulation)

Decision rule: after each flight *t* of engine *i*, if ŷᵢ,ₜ ≤ **τ** (trigger), schedule removal at *t + L* (lead time *L* = 5 flights). Let EoLᵢ be the true end of life.

| Metric | Definition |
|---|---|
| In-service failure | engine *i* fails if no trigger fired, or *t + L* ≥ EoLᵢ |
| Removal point *rᵢ* | *t + L* if not failed, else EoLᵢ |
| Wasted life | EoLᵢ − *rᵢ* (0 if failed) |
| Life used | Σ *rᵢ* / Σ EoLᵢ |
| Cost | C_planned if not failed, else C_planned·(1 + premium) + C_disruption |
| **Cost per flight cycle** | Σ cost / Σ *rᵢ* |
| Cost vs safety-first fixed interval | (cost per cycle / reference − 1) × 100 % |

**Trigger selection:** τ = the cheapest value with failure rate ≤ 2 % on validation engines (or out-of-fold predictions). **Safety-first fixed interval:** the longest interval with ≤ 2 % failures on training engines.

## 3. Reporting rules

1. Every table shows **both baselines**.
2. Validation metrics drive choices; **test metrics are reported once**.
3. Per-engine table and per-flight-class table in every evaluation report.
4. Business results always state the cost assumptions and the words "scenario / hypothetical".
