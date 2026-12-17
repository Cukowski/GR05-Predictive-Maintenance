"""Generate the Tasks 1–9 progress audit and project evidence page."""

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'reports/results'
meta = json.loads((RESULTS / 'task4/manifest.json').read_text())
insight = json.loads((RESULTS / 'task5/training_insights.json').read_text())
selection = json.loads((RESULTS / 'task9/selection.json').read_text())
check_path = RESULTS / 'progress_check.json'
check = json.loads(check_path.read_text()) if check_path.exists() else None
with (RESULTS / 'task8/baseline-validation.csv').open() as file:
    age = next(row for row in csv.DictReader(file) if row['model'] == 'age_based')
with (RESULTS / 'task9/test-metrics.csv').open() as file:
    enhanced = next(row for row in csv.DictReader(file)
                    if row['model'] == selection['selection']['best_enhancement'])
with (RESULTS / 'task9/test-policy.csv').open() as file:
    policies = {row['model']: row for row in csv.DictReader(file)}
policy = policies[enhanced['model']]
plans = [(policies['fixed_schedule'], 'Fixed schedule'),
         (policies['linear_20'], 'Linear regression'),
         (policies['lifetime_ridge_a100'], 'Lifetime Ridge')]
booking_results = ''.join(
    f"<div><strong>{int(row['engines']) - int(row['failures_in_service'])}/{row['engines']}</strong>"
    f"<span>{label}</span></div>"
    for row, label in plans
)
age_rmse = f"{float(age['rmse_cycles']):.2f}"
test_rmse = f"{float(enhanced['rmse_cycles']):.2f}"
test_flights = int(enhanced['flights'])

rows = [
    ('Introduction', 'Team, domain, glossary and source register',
     'docs/glossary.md', 'Project terms and source limits documented.'),
    ('Task 1', 'Project definition',
     'docs/01-project-definition.md', 'Scope, working roles, success criteria and milestones.'),
    ('Task 2 · Business', 'Business case',
     'docs/02-business-case.md', 'Booking decision, stakeholder needs and scenario outcomes.'),
    ('Task 2 · Data', 'Data inventory and access',
     'docs/03-data-inventory-access.md', 'Where the two NASA files came from and how to check you have the same copies.'),
    ('Task 3', 'Data understanding',
     'notebooks/01-data-understanding.ipynb', 'What each reading means and how we checked for missing or inconsistent values.'),
    ('Task 4', 'Data preparation',
     'docs/06-data-preparation.md', 'How we summarised each flight and kept related engines together.'),
    ('Task 5', 'Descriptive analysis',
     'docs/07-task5-descriptive-analysis.md', 'How temperature varied as engines approached the end of their useful life.'),
    ('Task 6', 'Milestone presentation',
     'presentations/milestone/GR05-milestone.pptx', 'Editable deck and speaker notes from 19 November.'),
    ('Task 7', 'Solution design',
     'docs/09-task7-solution-design.md', 'Which forecasts to compare and how to judge whether they help a planner.'),
    ('Task 8', 'Model implementation',
     'docs/10-task8-implementation.md', 'How we built two simple forecasts and two that use sensor readings.'),
    ('Task 9', 'Validation and enhancement',
     'docs/11-task9-validation-analysis.md', 'How we compared eleven options and chose the rules before the final test.'),
    ('Task 9', 'Final test',
     'docs/13-task9-evaluation-and-enhancement.md', 'How five forecasts performed on different engines and when the warnings came too late.'),
    ('Task 9', 'Business impact',
     'business.html', 'What each plan cost per flight under our assumptions.'),
]
table = '\n'.join(
    f'| {task} | [{name}](../{path}) | {coverage} |' for task, name, path, coverage in rows
)
verification = (
    f"Last automated check at {check['checked_at']} with status **{check['status']}**. "
    "See the [machine-readable results](../reports/results/progress_check.json)."
    if check else "Run `python scripts/check_project.py --raw-hashes --write-report` to record local verification."
)

report = f'''# Tasks 1–9 — Project evidence and progress audit

**Evidence through 3 December 2026.** The 12 November progress session and 19 November milestone preceded model fitting. Tasks 8 and 9 now have development scores, a frozen test comparison and a planning simulation. The lecturer's overview schedules the final presentation for **21 January 2027**.

This map follows Project Tasks V9.0, pp. 1–3, and the lecturer-supplied ChatGPT and Claude handouts on CRISP-DM Modeling and Evaluation. The next phase is business-impact synthesis and final presentation preparation.

| Requirement | Evidence | What it covers |
| --- | --- | --- |
{table}

The business-impact report provides the monetary breakdown. The consistency audit tracks how the earlier papers were reconciled with the final results. [Business impact](14-task9-business-impact.md) · [Consistency audit](15-consistency-audit-tasks-1-8.md)

## What the evidence shows

- DS01 and DS02 contain {meta['raw_readings']:,} raw readings, {meta['processed_flights']:,} completed-flight rows and {meta['engine_histories']} dataset-scoped histories. Version `{meta['version_id']}` assigns {meta['matrix_shapes']['train'][0]} flights to training, {meta['matrix_shapes']['validation'][0]} to validation, {meta['matrix_shapes']['test'][0]} to test and {meta['quarantined_flights']} to quarantine.
- Task 5 found T48–RUL correlations between {insight['t48_r_min']:.3f} and {insight['t48_r_max']:.3f} in seven training histories. Operating conditions and repeated observations limit interpretation. [Descriptive evidence](07-task5-descriptive-analysis.md)
- The age baseline scored **{age_rmse} cycles RMSE** on fixed validation. The selected enhancement scored **{test_rmse} cycles RMSE** on the held-out test. Its frozen booking policy recorded **{policy['failures_in_service']} simulated failures in {policy['engines']} histories**. [Test metrics and error analysis](12-task9-test-evaluation.md)
- The planning results use hypothetical costs and lead times. Operational maintenance records and an independent fleet would be needed to estimate actual safety and cost outcomes. [Business case](02-business-case.md)

## Reproduce and verify

Use the local Task 4 version for model reproduction and the same environment recorded in the [frozen selection](../reports/results/task9/selection.json).

```bash
python scripts/run_task8_task9.py develop
python scripts/run_task8_task9.py evaluate
python scripts/build_task9_figures.py
python scripts/check_project.py --raw-hashes --write-report
python scripts/build_progress_report.py
```

The development step recreates the saved models and selection. The evaluation step verifies the locked configuration and bundle before using test labels. The project checker also verifies the saved model scores against recorded predictions. Use `--skip-local-data` to review tracked evidence from a clone without the local HDF5 and processed files. [Setup and source provenance](../data/README.md)

{verification}

## AI-use declaration

GR05 used OpenAI Codex to assist with updating this audit and generating the evidence page. The audit links to versioned outputs and the accompanying reports. The team is responsible for reviewing the project interpretation and submitted wording. [AI assistance log](ai-use-log.md)
'''
(ROOT / 'docs/08-progress-audit.md').write_text(report)

cards = '\n'.join(
    f'<article><span class="quality-index">{html.escape(task)}</span><h3>{html.escape(name)}</h3>'
    f'<p>{html.escape(coverage)}</p><a class="text-link" href="{html.escape(path)}">Open evidence ↗</a></article>'
    for task, name, path, coverage in rows
)
page = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Project progress — GR05</title>
  <meta name="description" content="GR05 Tasks 1–9, from the maintenance problem through the held-out model evaluation.">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/site.css">
  <link rel="stylesheet" href="assets/findings.css">
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header wrap">
    <a class="wordmark" href="index.html">GR05<span class="wordmark-detail"> / PROJECT PROGRESS</span></a>
    <nav aria-label="Main navigation"><a href="analysis.html">Analysis</a><a href="index.html#findings">Results</a><a href="docs/08-progress-audit.md">Audit ↗</a></nav>
  </header>
  <main id="main">
    <section class="findings-hero wrap">
      <div>
        <p class="eyebrow">TASKS 1–9</p>
        <h1>Step by step.</h1>
        <p class="hero-description">How we went from flight records to a maintenance decision.</p>
        <p class="hero-context">We started with a planner’s question, checked the data and compared forecasts. Finally, we asked whether the warnings gave the workshop enough time.</p>
        <a class="button primary" href="docs/08-progress-audit.md">Read the task audit ↗</a>
      </div>
      <aside class="evidence-panel">
        <div class="evidence-label">FINAL TEST <span>3 DEC 2026</span></div>
        <span class="big-count">{test_flights}</span><p>flights on seven simulated engines</p>
        <p>How many visits happened in time?</p>
        <div class="evidence-facts">
          {booking_results}
        </div>
        <p class="evidence-footnote">We allowed {policy['lead_time_cycles']} flights to arrange a visit after a warning. <a href="index.html#project">Try the engine 11 example</a>.</p>
      </aside>
    </section>
    <nav class="chapter-nav" aria-label="Evidence sections">
      <div class="wrap"><a href="findings.html">Data understanding</a><a href="preparation.html">Preparation</a><a href="analysis.html">Descriptive findings</a><a href="docs/13-task9-evaluation-and-enhancement.md">Evaluation</a><a href="business.html">Business impact</a></div>
    </nav>
    <section class="section wrap">
      <div class="section-label"><span>THE REQUIREMENTS AND THE EVIDENCE</span><span>V9.0 · TASKS 1–9</span></div>
      <div class="quality-grid">
{cards}
      </div>
    </section>
    <section class="quality-section">
      <div class="section wrap">
        <div class="section-heading"><h2>Reproducible checks.</h2><p>The checker verifies artifact hashes, engine splits, saved test predictions and report links.</p></div>
        <p><code>python scripts/check_project.py --raw-hashes --write-report</code></p>
        <p class="quality-footnote"><a href="reports/results/progress_check.json">View the verification record ↗</a></p>
      </div>
    </section>
    <section class="section wrap">
      <div class="evidence-downloads">
        <div><p class="eyebrow">PRESENTATIONS</p><h3>Milestone and final.</h3><p>The milestone was on 19 November. The final presentation is scheduled for 21 January 2027.</p></div>
        <div class="download-links"><a href="presentations/milestone/GR05-milestone.pptx" download>Milestone slides and speaker scripts ↓</a><a href="docs/13-task9-evaluation-and-enhancement.md">Evaluation for the final presentation ↗</a><a href="docs/ai-use-log.md">AI assistance disclosure ↗</a></div>
      </div>
    </section>
  </main>
  <footer class="wrap site-footer"><a class="wordmark" href="index.html">GR05</a><p>Evidence through 3 December 2026</p><a href="index.html">Project overview ↗</a></footer>
</body>
</html>
'''
(ROOT / 'progress.html').write_text(page)
print('Generated docs/08-progress-audit.md and progress.html')
