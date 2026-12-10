"""Build the timed GR05 milestone deck, speaker notes and offline PDFs."""
from pathlib import Path
from io import BytesIO
import base64
import json
import re
import pandas as pd
from pypdf import PdfWriter
from pptx import Presentation
from milestone_visuals import (
    DPI, HEIGHT, LINK_H, LINK_STEP, LINK_W, LINK_X, LINK_Y, WIDTH, inches, render_slide,
)
from milestone_talk import (
    SELÇUK as S, DENZEL as D, CREATORS, START, SPEAKER_SECONDS, QUESTION_SECONDS,
    QUESTIONS, clock_at, duration_label, live_slides,
)

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'presentations/milestone';ASSETS=OUT/'assets';ASSETS.mkdir(parents=True,exist_ok=True)
i=json.loads((ROOT/'reports/results/task5/training_insights.json').read_text())
m=json.loads((ROOT/'reports/results/task4/manifest.json').read_text())
task3=json.loads((ROOT/'reports/results/task3_summary.json').read_text())
SOURCES={
 'course':'Supplied Project Tasks V6.0, pp. 1–2 (9 Nov 2026); milestone comments handout.',
 'business':'GR05 Task 2 Business Case Report, docs/02-business-case.md.',
 'dataset':'Arias Chao et al. (2021), Data 6(1), 5. https://doi.org/10.3390/data6010005',
 'task3':'Task 3 executed notebook + reports/results/task3_summary.json; figures generated from local DS01/DS02.',
 'task4':'Task 4 manifest: '+m['version_id']+'; docs/06-data-preparation.md.',
 'task5':'Executed Task 5 notebook; reports/results/task5/training_insights.json and accompanying CSV exports.',
 'linear':'https://scikit-learn.org/stable/modules/linear_model.html#ordinary-least-squares (accessed 11 Nov 2026).',
 'forest':'https://scikit-learn.org/stable/modules/ensemble.html#forest (accessed 11 Nov 2026).',
 'metrics':'https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics (accessed 11 Nov 2026).',
}
# Visual draft roadmap: future dates are team targets, not lecturer deadlines.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
roadmap=[('Business & definitions (review pending)','2026-10-15','2026-11-11',False),
         ('Data understanding','2026-10-22','2026-10-29',False),
         ('Preparation version','2026-10-29','2026-10-30',False),
         ('Descriptive analysis','2026-11-05','2026-11-11',False),
         ('Baseline + regression (proposed)','2026-11-20','2026-12-03',True),
         ('Grouped evaluation (proposed)','2026-12-04','2027-01-07',True),
         ('Final synthesis (proposed)','2027-01-08','2027-01-21',True)]
fig,ax=plt.subplots(figsize=(11,4.6))
for j,(label,start,end,planned) in enumerate(roadmap):
    a=mdates.date2num(datetime.fromisoformat(start));b=mdates.date2num(datetime.fromisoformat(end))
    ax.barh(j,b-a,left=a,color='#c3441f' if planned else '#386757',alpha=.7 if planned else 1)
ax.set_yticks(range(len(roadmap)),[r[0] for r in roadmap]);ax.invert_yaxis()
ax.xaxis_date();ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'))
ax.axvline(mdates.date2num(datetime(2026,11,12)),color='#1e2926',ls='--',lw=1)
ax.axvline(mdates.date2num(datetime(2026,11,19)),color='#c3441f',ls='--',lw=1)
ax.set_title('19 November milestone → 21 January final presentation', fontsize=15)
ax.tick_params(labelsize=11)
ax.spines[['top','right']].set_visible(False);fig.tight_layout()
fig.savefig(ASSETS/'roadmap.png',dpi=170);plt.close(fig)
reference = {}


def add_reference(number, section, title, bullets, notes, presenter=S, source='course', figure=None, dark=False):
    reference[number] = dict(section=section, title=title, bullets=bullets, notes=notes,
                             presenter=presenter, source=source, figure=figure, dark=dark)


add_reference(2, 'INTRODUCTION','Our question and scope',[
 'Can simple regression estimate RUL better than a transparent baseline?',
 'Prediction point: end of each completed flight.',
 'Scope: local DS01 + DS02; offline simulated-data study.',
 'Deliverable now: explainable evidence and prepared inputs.'],
 'RUL means remaining flight cycles, not a binary failure alarm. The full fleet history is available retrospectively, but predictor construction uses current and earlier flights only. We aim for a manageable two-student comparison; deep learning and deployment are outside initial scope.')
add_reference(4, 'DELIVERABLES','What exists and what comes next',[
 'Executed notebooks: understanding, preparation, descriptive analysis.',
 'Versioned local inputs, fitted preprocessing, audit CSVs and charts.',
 'Reports and local static pages: findings, preparation, analysis dashboard.',
 'Pending: human review, model training, MAE/RMSE and business evaluation.'],
 'Name the concrete artifacts and distinguish saved preprocessing from a trained predictive model. A clean, finite input matrix does not imply accurate forecasts. The deck itself is an AI-assisted draft requiring team review.',source='task4')
# Ten theory slides, as recommended by the separate presentation comments.
add_reference(5, 'THEORY 01 / 10','Why maintenance planning is uncertain',[
 'Equipment condition changes during operation.',
 'Planners balance intervention lead time against continued operation.',
 'Sensor records can inform that decision, but uncertainty remains.'],
 'This frames the business problem qualitatively. We do not have observed repair costs or verified savings. Explain that maintenance planning uses several inputs; an RUL estimate would be one supporting signal, not a standalone safety decision.',source='dataset')
add_reference(7, 'THEORY 03 / 10','Degradation is a process',[
 'A history records evolving condition rather than isolated failures.',
 'Different engines can have different initial health and lifetimes.',
 'Operating profiles can affect the signals we observe.'],
 'The supplied preprint describes simulated degradation with engine-to-engine variability. Avoid implying that a raw sensor signal maps uniquely to wear. The dataset gives run-to-failure histories, allowing retrospective labels.',source='dataset')
add_reference(8, 'THEORY 04 / 10','Condition monitoring: what is observed?',[
 'Flight context: altitude, speed, throttle and inlet temperature.',
 'Response: temperatures, pressures, shaft speeds and fuel flow.',
 'Together they describe the engine operating under a mission.'],
 'Draw a simple input-to-response story: the flight puts demands on the engine, and sensor channels describe its response. Measured is the simulator channel label; the readings are not observed real engine failures.',source='dataset')
add_reference(9, 'THEORY 05 / 10','Diagnosis and prognosis answer different questions',[
 'Diagnosis: what condition or fault may exist now?',
 'Prognosis: how might condition evolve, or how long remains?',
 'GR05 targets prognosis through continuous RUL regression.'],
 'The retrospective simulator health state can help explain data, but would give privileged information to a physical-sensor model. We exclude it from predictors. A health-class label is not the same as a numerical remaining-life estimate.')
add_reference(10, 'THEORY 06 / 10','RUL is a countdown in flight cycles',[
 'Observed label: final cycle − current cycle.',
 'Example: final 100, current 30 → RUL 70 cycles.',
 'Final cycle is used to audit y, never supplied in X.'],
 'The example illustrates the convention, not a forecast. All engine-flight labels in Task 3 obeyed the countdown. Different engines have different final cycles, so cycle index alone is not a universal timer.',source='task3')
add_reference(11, 'THEORY 07 / 10','A prediction needs a clock',[
 'At flight end: the current completed flight is known.',
 'Previous flights are known; future flights are not.',
 'Our summaries and rolling features respect that boundary.'],
 'Use the engine diary explanation. A centered rolling window or normalization by final lifetime would violate the boundary. A flight-end prediction contract is essential before selecting features or comparing models.',source='task4')
add_reference(12, 'THEORY 08 / 10','The two directions of error matter',[
 'Optimistic RUL: estimates more remaining life than the label.',
 'Pessimistic RUL: estimates less remaining life than the label.',
 'Possible implications: delayed vs premature maintenance.'],
 'These are possible planning consequences, not observed costs. We will report error distributions and optimistic errors alongside average metrics. We have not designed a deployable intervention threshold.')
add_reference(13, 'THEORY 09 / 10','CRISP-DM makes the work traceable',[
 'Business → data understanding → preparation.',
 'Modeling → evaluation → business implications.',
 'Each stage can send us back to improve an earlier decision.'],
 'Relate the course tasks to the process. A new variable definition or a leakage concern can require a new preparation version. We are at the descriptive milestone, moving toward modeling rather than claiming the whole lifecycle is finished.')
add_reference(14, 'THEORY 10 / 10','Context shift challenges generalization',[
 'A signal can change with mission as well as degradation.',
 'DS02 development has class 3; test also has classes 1 and 2.',
 'A result on repeated flights may not generalize to unseen engines.'],
 'Explain domain shift using short versus long missions. This is a coverage observation, not a measured failure of a model. The small number of engine groups limits confidence and motivates group-aware evaluation.',source='task3')
# Five business-understanding slides.
add_reference(15, 'BUSINESS 01 / 05','Who would use the output?',[
 'Maintenance planners: lead time and intervention timing.',
 'Reliability engineers: degradation patterns and error interpretation.',
 'Operations: downtime and premature-maintenance trade-offs.',
 'Our users today: students and lecturer reviewing evidence.'],
 'Distinguish hypothetical industrial stakeholders from actual project participants. We have not interviewed or deployed to an airline. Their interests frame the business case, while the academic users assess reproducibility and understanding.')
add_reference(17, 'BUSINESS 03 / 05','How will success be assessed?',[
 'MAE: typical absolute error in flight cycles.',
 'RMSE: highlights larger cycle errors.',
 'Compare against constant training-RUL baselines.',
 'Also show per-engine and macro-average errors.'],
 'Define MAE as the average magnitude of error and RMSE as the square root of average squared error. Both remain in cycles. A mean constant is squared-error optimal; a median constant is absolute-error optimal. These are proposed comparisons, not results. Do not invent a numerical success threshold.',source='metrics')
add_reference(18, 'BUSINESS 04 / 05','Make the scope feasible for two students',[
 'Start with simple baselines and classical regression.',
 'Use the 20-column baseline selection before 50 candidates.',
 'Evaluate on separate engine groups.',
 'No deep learning or live aircraft deployment in initial scope.'],
 'Task 4 integrated both collections with source identity and conservative grouping. A DS01-only refit is an appropriate sensitivity comparison later. Complexity should be justified by development-engine performance, not the desire to use more algorithms.',source='task4')
add_reference(19, 'BUSINESS 05 / 05','Team responsibilities: proposed, not assumed',[
 'Selçuk: present data preparation and linear regression overview.',
 'Denzel: present descriptive findings and random forest overview.',
 'Both: review business claims, rehearse and understand all evidence.',
 'Confirm presenter allocation and individual contributions together.'],
 'This is a proposed speaking allocation for readiness, not an invented statement about who completed all implementation. Existing git evidence credits Denzel with the Task 5 draft; the log records AI-assisted completion. Individual grading means each student must understand and explain their algorithm and contributions.',presenter=D)
add_reference(21, 'DATA 01 / 05','Reading → flight → engine history',[
 '14,159,058 ordered readings.',
 '1,542 dataset-engine-flight pairs.',
 '19 dataset-scoped source histories.',
 'Across-subset independence is not established.'],
 'Say nineteen source histories rather than nineteen proven independent engines. Shared IDs are conservatively linked later. Many rows in a flight are not independent samples. Show a small raw row and a prepared flight row if asked.',source='task3')
add_reference(22, 'DATA 02 / 05','47 stored fields have different roles',[
 'W 4 + X_s 14: physical channel candidates.',
 'X_v 14 + T 10: hidden or virtual simulator quantities.',
 'Y 1: target; A 4: metadata.',
 'Stored fields are not all legitimate predictors.'],
 'Task 4 selected 17 of the 18 physical channels: P2 was excluded while unresolved in the older local source. The journal now confirms its definition; the feature representation stays unchanged; the metadata refresh creates a new version. Hidden health state, RUL and final lifetime are excluded from model inputs.',source='task3')
add_reference(23, 'DATA 03 / 05','A number can still be a category',[
 'Unit ID: nominal label, despite float64 storage.',
 'Flight class: ordered category (short / medium / long).',
 'RUL: discrete ratio count; absolute temperature: continuous ratio.',
 'Units and statistical meaning guide valid comparisons.'],
 'Use the lecturer Dataset Scales example. Engine 10 is not twice engine 5. RUL zero means no flight cycles remain under our verified convention. Altitude is treated relative to a datum; cycle is an ordered index. Avoid equating numeric dtype with ratio scale.',source='task3')
add_reference(25, 'DATA 05 / 05','Engine lifetimes differ',[
 'DS01 histories: 75–100 flight cycles.',
 'DS02 histories: 59–89 flight cycles.',
 'Longer missions create more readings, not more engines.'],
 'The structural chart includes supplied test histories for data description, not hypothesis selection. Distinguish flight-cycle lifetime from elapsed engine hours; there is no verified timestamp column in the local arrays.',source='task3',figure='reports/figures/task5/engine_lifetimes.png')
add_reference(26, 'PREPARATION 01 / 03','From snapshots to one completed flight',[
 '17 channel means + 17 within-flight spreads + reading count.',
 '3 causal trailing means + 3 previous-flight differences.',
 '4 physical combinations; 45 numeric candidates.',
 'Physical units: m, K, kPa, kg/s, rpm.'],
 'Each feature is available by current flight end. Previous differences are missing on first observed flights; this is expected. Whole-flight means mix phases. Ratios of means are diagnostic candidates, not calibrated efficiencies.',source='task4',figure='presentations/milestone/assets/task4-2.png')
add_reference(29, 'DESCRIPTIVE 01 / 05','The hypothesis-building sample',[
 f"{i['training_flights']} flights · {i['source_histories']} source histories · {i['conservative_groups']} conservative groups.",
 f"Training RUL: {i['rul_min']}–{i['rul_max']} cycles; mean {i['rul_mean']:.2f}.",
 'No test/quarantine sensor hypotheses.',
 'Validation is a descriptive check already seen in review.'],
 'The notebook now uses tracked reconstructed means by default and labels provenance. It also supports the hash-verified full Task 4 table. We do not claim a blinded preregistered confirmation because validation was already inspected.',presenter=D,source='task5',figure='reports/figures/task5/01_train_rul_histogram.png')
add_reference(32, 'DESCRIPTIVE 04 / 05','Context and heterogeneity temper the conclusion',[
 'Nc–RUL correlations span −0.153 to +0.199.',
 'Operating-condition medians differ across RUL stages.',
 'Previous-flight changes show weak pooled linear associations.',
 'H2 added predictive value and H3 causal effects remain untested.'],
 'This is why the business story cannot be a universal temperature threshold. Changes can be noisy while long-term level is informative; only later grouped model validation can assess incremental predictive value. Do not describe H1–H4 as formally statistically validated.',presenter=D,source='task5',figure='reports/figures/task5/05_operating_conditions.png')
add_reference(33, 'DESCRIPTIVE 05 / 05','Observation → interpretation → next decision',[
 'Observe: late-life T48 is higher in this historical sample.',
 'Interpret: temperature and mission context merit investigation.',
 'Decide next: compare baseline and simple regressors on held-out engines.',
 'Do not infer savings or maintenance actions from correlation alone.'],
 'This is the required data-storytelling slide. In one minute: there is a repeatable descriptive signal; context and tiny group counts limit the inference; our next step is testable baseline-versus-regression evaluation. No model claim is hidden inside the story.',presenter=D,source='task5',dark=True)
add_reference(35, 'ALGORITHM / SELÇUK','How we will check the linear model',[
 'Start with 20 baseline columns and constant mean/median references.',
 'Use development-engine validation; fit preparation in each fold.',
 'Report MAE/RMSE, per-engine errors and optimistic RUL.',
 'Check extrapolation, correlated predictors and residual patterns.'],
 'This is an experimental plan. A linear predictor may produce implausible negative RUL, so any clipping policy must be defined consistently and disclosed. Do not tune repeatedly to final test. Scalar errors should be shown in flight cycles.',source='linear')
add_reference(37, 'ALGORITHM / DENZEL','Keep the forest comparison modest',[
 'Predeclare a small depth/leaf-size search on development groups.',
 'Compare identical targets, splits and metrics with the baseline.',
 'Watch overfitting, collection effects and limited extrapolation.',
 'Feature importance would not prove causality.'],
 'Keep tuning small and reproducible. More trees do not create more independent training engines. Random forests generally interpolate within observed target patterns; operating shift remains important. Compare a DS01-only refit as a sensitivity case if time permits.',presenter=D,source='forest')
add_reference(40, 'SOURCES / QUESTIONS','Questions to carry into the next stage',[
 'Can the descriptive signal improve held-out-engine RUL estimates?',
 'How much is operating context versus degradation?',
 'Would a simpler DS01-only model be more defensible?',
 'Sources and AI assistance are documented in the repository.'],
 '\n'.join(SOURCES.values())+'\nAI disclosure: docs/ai-use-log.md. Notebook authorship/review caveats are in the Task 5 report. No full lecturer slides or raw datasets are embedded in this presentation.',presenter=D,source='dataset',dark=True)
# Add focused views of the two results used in the live data story.
task5_results = ROOT / 'reports/results/task5'
correlations = pd.read_csv(task5_results / 'train_per_engine_correlations.csv')
t48 = correlations.loc[correlations.sensor.eq('T48_K_mean')].sort_values('engine_id')
stages = pd.read_csv(task5_results / 'train_life_stage_engine_medians.csv')
paired = stages.pivot(index='engine_id', columns='life_stage', values='T48_K_mean')
differences = (paired['Late'] - paired['Early']).reindex(t48.engine_id)
assert len(t48) == i['source_histories'] and differences.notna().all()
assert abs(differences.median() - i['late_minus_early_T48_K_median']) < 1e-8

fig, ax = plt.subplots(figsize=(8.9, 4.8))
ax.scatter(t48.r_with_RUL, t48.engine_id, s=88, color='#386757', zorder=3)
ax.axvline(0, color='#58635d', linewidth=1.2)
ax.set(xlim=(-0.65, 0.06), xlabel='Pearson r for T48 and historical RUL',
       title='Training histories · One correlation per history')
ax.invert_yaxis()
ax.grid(axis='x', alpha=.22)
fig.tight_layout()
fig.savefig(ASSETS / 't48-correlations.png', dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8.9, 4.8))
ax.barh(differences.index, differences, color='#386757', height=.60)
ax.axvline(differences.median(), color='#c3441f', linestyle='--', lw=2,
           label=f"Median +{differences.median():.2f} K")
ax.set(xlim=(0, 20), xlabel='Late-stage median minus early-stage median [K]',
       title='Training histories · Paired T48 contrast')
ax.invert_yaxis()
ax.legend(loc='upper right', frameon=False)
ax.grid(axis='x', alpha=.22)
fig.tight_layout()
fig.savefig(ASSETS / 't48-stage-contrast.png', dpi=180)
plt.close(fig)

prepared = pd.read_csv(ROOT/'reports/results/task4/prepared_preview.csv').iloc[0]
cycles = pd.read_csv(ROOT/'reports/results/cycles.csv')
raw_flight = cycles.set_index(['dataset', 'unit', 'cycle']).loc[
    prepared.dataset, prepared.unit, prepared.cycle
]
assert raw_flight.readings == prepared.n_readings and raw_flight.RUL_min == prepared.RUL
flight_panels = [
    ('Raw input · HDF5',
     f'{prepared.dataset} · Unit {prepared.unit}, flight {prepared.cycle} · {raw_flight.readings:,.0f} readings. '
     f'Mean T48 in source units is {raw_flight.T48_mean:,.2f} °R.'),
    ('Prepared output · CSV',
     f'One row for the same flight. Mean T48 is {prepared.T48_K_mean:.2f} K. '
     f'The historical RUL label is {prepared.RUL:.0f} cycles.'),
]

# Slides beyond the live route supply the detail recommended in the handout.
slides = live_slides(i, task3['totals']['readings'], task3['totals']['flights'], flight_panels)
elapsed = 0
for index, slide in enumerate(slides):
    slide.update(section=slide['category'], presenter=S if index < 7 else D,
                 elapsed=elapsed, kind='talk')
    elapsed += slide['seconds']
    if index == 6:
        assert elapsed == SPEAKER_SECONDS
assert elapsed == 2 * SPEAKER_SECONDS
slides.append(dict(
    category='Q&A', section='Questions', title='Questions and discussion',
    presenter=f'{S} and {D}', source='course', dark=True, kind='questions',
    elapsed=elapsed, seconds=QUESTION_SECONDS,
    bullets=[
        '12:37–12:41 · Four minutes for questions',
        'Data and preparation evidence · Slides 31–35',
        'Descriptive findings and model details · Slides 36–40',
    ],
    notes='Keep this slide on screen. Use the backup slides when a question needs a figure or more detail.\n\n'
          + '\n\n'.join(f'{presenter} · {question}\n{answer}' for presenter, question, answer in QUESTIONS),
))

backup_sections = [
    ('Introduction', [2]),
    ('Deliverables', [4]),
    ('Theory', [5, 7, 8, 9, 10, 11, 12, 13, 14]),
    ('Business case', [15, 17, 18, 19]),
    ('Data understanding', [21, 22, 23, 25]),
    ('Data preparation', [26]),
    ('Descriptive analysis', [29, 32, 33]),
    ('Algorithms', [35, 37]),
    ('Sources', [40]),
]
for category, numbers in backup_sections:
    for n in numbers:
        slide = reference[n].copy()
        slide.update(category=category, section=f'Appendix · {category}', kind='backup')
        slides.append(slide)

# Keep the extra descriptive slide focused on the history features and leave
# role labels grounded in the actual speaking plan.
next(slide for slide in slides if slide['title'].startswith('Observation →')).update(
    title='Previous-flight changes and remaining life',
    bullets=[
        '567 available changes per channel across training flights',
        'First observed flights have no previous-flight change',
        'Pooled linear correlations with RUL are close to zero',
    ],
    notes='Use the three histograms to explain how the changes are distributed. '
          'This descriptive result leaves their incremental prediction value open.',
    figure='reports/figures/task5/06_previous_flight_changes.png',
)
next(slide for slide in slides if slide['title'].startswith('Team responsibilities')).update(
    title='Team responsibilities for the milestone',
    bullets=[
        'Selçuk · Business case, source, data checks and linear regression',
        'Denzel · Preparation, descriptive findings and random forest',
        'Both · Present evidence and answer questions',
    ],
    notes='These labels indicate who presents each section. '
          'See the repository and AI use log for contributions to the project artifacts.',
)
slides[-1].update(
    title='Data, course guidance and methods',
    bullets=[
        'Arias Chao et al. (2021), Data 6(1), 5 · N-CMAPSS',
        'Kaggle redistribution · DS01 and DS02 HDF5 files',
        'HFU Project Tasks V6.0 and Milestone Presentations handout',
        'scikit-learn documentation · Linear regression, random forest and metrics',
    ],
    links=[
        ('Dataset paper', 'https://doi.org/10.3390/data6010005'),
        ('Kaggle download', 'https://www.kaggle.com/datasets/bishals098/nasa-cmapss-2-engine-degradation'),
        ('Regression metrics', 'https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics'),
    ],
)
live_count = sum(slide['kind'] != 'backup' for slide in slides)

# Decode only the executed notebook figures that appear in the deck.
figure_paths = {slide.get('figure') for slide in slides}
for filename, prefix in [
    ('01-data-understanding.ipynb', 'task3'),
    ('02-preprocessing.ipynb', 'task4'),
]:
    notebook = json.loads((ROOT/'notebooks'/filename).read_text())
    images = (
        output['data']['image/png']
        for cell in notebook['cells']
        for output in cell.get('outputs', [])
        if 'image/png' in output.get('data', {})
    )
    for index, png in enumerate(images):
        asset = ASSETS/f'{prefix}-{index}.png'
        if asset.relative_to(ROOT).as_posix() in figure_paths:
            asset.write_bytes(base64.b64decode(''.join(png)))

prs = Presentation()
prs.slide_width, prs.slide_height = inches(WIDTH), inches(HEIGHT)
rendered = []


def time_cue(slide):
    start = clock_at(slide['elapsed'])
    finish = clock_at(slide['elapsed'] + slide['seconds'])
    return f"{start}–{finish}  ·  {duration_label(slide['seconds'])}"


notes = [
    '# GR05 milestone speaker scripts',
    '\n**Thursday 19 November 2026 · 12:23–12:41 (Berlin time)**',
    '\nSelçuk speaks from 12:23 to 12:30 on slides 1–7. Denzel speaks from 12:30 to '
    '12:37 on slides 8–14. Keep slide 15 on screen from 12:37 to 12:41 for questions. '
    'Slides 16–41 support questions and follow-up.',
    '\n> **Historical script from 19 November.** The script describes the modeling plan at the milestone. '
    'Tasks 8–9 later implemented that comparison. '
    '[Final evaluation](../../docs/13-task9-evaluation-and-enhancement.md) · '
    '[Business impact](../../docs/14-task9-business-impact.md)',
    '\nSlide times include a brief pause and slide change. The notes include the same '
    'word-for-word scripts as PowerPoint. Read the script text and use the clock cues '
    'to guide your delivery.',
    '\n| Slides | Presenter | Slot | Script length | Average over the slot |',
    '| --- | --- | --- | ---: | ---: |',
]
for presenter, first, last in [(S, 1, 7), (D, 8, 14)]:
    words = sum(len(s['notes'].split()) for s in slides[first-1:last])
    start = clock_at(slides[first-1]['elapsed'])[:5]
    end = clock_at(slides[last-1]['elapsed'] + slides[last-1]['seconds'])[:5]
    notes.append(f'| {first}–{last} | {presenter} | {start}–{end} | {words} words | {words/7:.0f} words/min |')
notes.append('| 15 | Both | 12:37–12:41 | Q&A prompts | — |')

for number, spec in enumerate(slides, 1):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    frame = render_slide(slide, spec, number, live_count, len(slides), ROOT, CREATORS, task3['totals'])

    timing = (time_cue(spec) if spec['kind'] != 'backup'
              else 'Appendix · use if asked')
    evidence = SOURCES[spec['source']]
    links = '\n'.join(f'{label}: {url}' for label, url in spec.get('links', []))
    script_heading = {'talk': 'Say', 'questions': 'Q&A cues', 'backup': 'If asked'}[spec['kind']]
    slide.notes_slide.notes_text_frame.text = (
        f"Slide {number} · {spec['title']}\nPresenter: {spec['presenter']}\n{timing}"
        f"\n\n{script_heading}\n{spec['notes']}\n\nEvidence\n{evidence}"
        + (f'\n{links}' if links else '')
    )
    notes.append(
        f"\n## Slide {number} · {spec['title']}\n\n"
        f"**{spec['presenter']} · {timing}**\n\n{spec['notes']}\n\nEvidence: {evidence}"
        + (f'\n\n{links}' if links else '')
    )
    rendered.append(frame)

prs.core_properties.title = 'GR05 · Predictive maintenance milestone · 19 November 2026'
prs.core_properties.subject = 'Seven minutes per presenter and four minutes of questions'
prs.core_properties.author = CREATORS
prs.save(OUT / 'GR05-milestone.pptx')


def write_pdf(path, count):
    buffer = BytesIO()
    rendered[0].save(buffer, format='PDF', save_all=True,
                     append_images=rendered[1:count], resolution=DPI)
    buffer.seek(0)
    pdf = PdfWriter(clone_from=buffer)
    for page, spec in enumerate(slides[:count]):
        for column, (_, url) in enumerate(spec.get('links', [])):
            x = LINK_X + column * LINK_STEP
            bounds = (x, HEIGHT-LINK_Y-LINK_H, x+LINK_W, HEIGHT-LINK_Y)
            pdf.add_uri(page, url, tuple(coordinate * 72 / DPI for coordinate in bounds), border=(0, 0, 0))
    pdf.write(path)


write_pdf(OUT / 'WS2026_27_IBS6_IA_GR05_Aksoy_Pragassa_MilestonePresentation.pdf', len(slides))
write_pdf(OUT / 'GR05-milestone-short-route.pdf', live_count)

(OUT / 'speaker-notes.md').write_text('\n'.join(notes)+'\n')
(OUT / 'slide-specification.json').write_text(json.dumps(slides, indent=2, ensure_ascii=False)+'\n')
print(f'Built {len(slides)} slides with notes and PDFs of {len(slides)} and {live_count} slides.')
