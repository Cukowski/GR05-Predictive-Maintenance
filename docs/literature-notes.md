# Focused literature and source review

Updated 3 December 2026. This focused review covers the sources used to design the semester project and interpret its results.

## Scientific dataset description

Arias Chao et al. (2021), [Data 6(1), 5](https://doi.org/10.3390/data6010005), supplies the scientific basis for the dataset choice. It distinguishes real operating profiles from simulated deterioration/responses, describes variable families and provides physical definitions. This supports RUL regression and explains why operating context belongs beside sensor features.

The older local April 2020 preprint focuses on DS02 and differs from later tables. We used actual file metadata to establish local structure and checked the journal for missing definitions, notably P2. The paper does not establish our models' performance, a business saving, or deployment suitability.

## Course concepts applied

The supplied Industrial Analytics/Data Science slides distinguish descriptive analysis from predictive modeling and emphasize a systematic, context-aware process. Dataset Scales and the lecturer's feature-table notebook guide measurement scales and meaningful operations. We distinguish numeric storage from labels/categories and preserve grouping for dependent engine histories.

Task 5 grouping uses historical RUL for explanation only. It does not make the group label available to a predictive model, and repeated flight observations do not become independent engines merely because they form many rows.

The lecturer’s two CRISP-DM modeling and evaluation handouts guide the sequence from technique selection and test design through training, model assessment and a business review. The Task 9 report follows that sequence and traces each step to project evidence. [Source register](references.md) · [Final evaluation](13-task9-evaluation-and-enhancement.md)

## Technical implementation references

Official scikit-learn documentation guides training-only transformations, imputation, standardization and encoding. Its linear-model and ensemble references explain the algorithms used in the Task 8 implementation. The fitted estimates and validation scores come from our saved project run. [References](references.md) · [Task 8 implementation](10-task8-implementation.md)

## Lifetime Ridge and the literature

Lifetime Ridge combines two established ideas rather than a single published method: Ridge regression's penalty for correlated inputs (Hoerl & Kennard, 1970) and the age-based reference, which estimates remaining life as typical lifetime minus age. The team has not found a source describing this exact construction for N-CMAPSS, so the reports present it as the team's own Task 9 variant and do not cite a source for it. Its value is judged only by the project's own validation and test evidence. [Definition](09-task7-solution-design.md#model-selection) · [Results](12-task9-test-evaluation.md)

## What this review changes in our project

1. Treat operating conditions as context rather than assume every sensor change is wear.
2. Exclude simulator-only health and target information from physical-sensor predictors.
3. Use engine-group-aware evaluation and explicit feature availability at flight end.
4. Prefer simple baseline comparisons before advanced model complexity.
5. Preserve limits: simulation, small groups, source shift and uncertain cross-subset independence.

## AI-use declaration

GR05 used OpenAI Codex to assist with summarizing sources and connecting them to project methods. The underlying source references remain the basis for the team's review. [AI assistance log](ai-use-log.md)
