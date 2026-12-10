"""Verify project evidence without fitting models or selecting test results.

Run python scripts/check_project.py --raw-hashes --write-report for a full local
check. Without --raw-hashes, full raw-byte hashing is skipped explicitly.
Use --skip-local-data for a cloned repository without ignored HDF5/processed data.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from collections import Counter
import argparse,hashlib,json,re,sys,zipfile,subprocess,xml.etree.ElementTree as ET
from datetime import datetime
from io import BytesIO
from zoneinfo import ZoneInfo
import nbformat
import numpy as np
import pandas as pd
from PIL import Image
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.preprocessing import verify_version,sha256
from src.descriptive_analysis import training_insights
from milestone_talk import CREATORS, DENZEL, QUESTION_SECONDS, SELÇUK, SPEAKER_SECONDS, clock_at

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.ids=set();self.links=[];self.stack=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids:raise ValueError('Duplicate HTML id: '+a['id'])
            self.ids.add(a['id'])
        if tag=='img' and not a.get('alt'):raise ValueError('Image missing alt text')
        for key in ('href','src'):
            if key in a:self.links.append(a[key])
        if tag not in {'meta','link','br','hr','img','input','source','area','base','embed','param','track','wbr'}:self.stack.append(tag)
    def handle_endtag(self,tag):
        if not self.stack or self.stack.pop()!=tag:raise ValueError('Unbalanced HTML tag: '+tag)


def check_milestone():
    folder = ROOT / 'presentations/milestone'
    spec = json.loads((folder / 'slide-specification.json').read_text())
    live = spec[:15]
    assert [s['kind'] for s in live] == ['talk'] * 14 + ['questions']
    assert all(s['kind'] == 'backup' for s in spec[15:])
    assert [s['presenter'] for s in live] == [SELÇUK] * 7 + [DENZEL] * 7 + [CREATORS]
    elapsed = 0
    for slide in live:
        assert slide['elapsed'] == elapsed and slide['seconds'] > 0
        elapsed += slide['seconds']
    assert live[7]['elapsed'] == SPEAKER_SECONDS
    assert live[14]['elapsed'] == 2 * SPEAKER_SECONDS and live[14]['seconds'] == QUESTION_SECONDS
    assert [clock_at(t) for t in (0, SPEAKER_SECONDS, 2 * SPEAKER_SECONDS, elapsed)] == [
        '12:23:00', '12:30:00', '12:37:00', '12:41:00',
    ]
    assert '19 November 2026' in ' '.join(live[0]['bullets'])
    assert [s['presenter'] for s in live if s['category'] == 'Algorithms' and s.get('equation')] == [
        SELÇUK, DENZEL,
    ]

    # Topic counts recommended by the lecturer's milestone handout.
    coverage = Counter(s['category'] for s in spec)
    ranges = {
        'Introduction': (2, 3), 'Project plan': (1, 1), 'Deliverables': (1, 2),
        'Theory': (10, 12), 'Business case': (5, 8), 'Data source': (1, 1),
        'Data understanding': (5, 8), 'Data preparation': (3, 5),
        'Descriptive analysis': (5, 8), 'Algorithms': (3, 5), 'Next steps': (1, 1),
    }
    for topic, (minimum, maximum) in ranges.items():
        assert minimum <= coverage[topic] <= maximum, (topic, coverage[topic])

    drawing_ns = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    presentation_ns = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
    with zipfile.ZipFile(folder / 'GR05-milestone.pptx') as deck:
        for part in ('ppt/slides/slide', 'ppt/notesSlides/notesSlide'):
            assert sum(bool(re.fullmatch(part + r'\d+\.xml', name)) for name in deck.namelist()) == len(spec)
        for number, slide in enumerate(spec, 1):
            body = ET.fromstring(deck.read(f'ppt/slides/slide{number}.xml'))
            notes = ET.fromstring(deck.read(f'ppt/notesSlides/notesSlide{number}.xml'))
            visible = [node.text or '' for node in body.iter(drawing_ns + 't')]
            for label in (f'Creators: {CREATORS}', f"Presenter: {slide['presenter']}", f'{number:02d} / {len(spec):02d}'):
                assert label in visible, (number, label)
            notes_text = ' '.join(node.text or '' for node in notes.iter(drawing_ns + 't'))
            assert ' '.join(slide['notes'].split()) in ' '.join(notes_text.split()), number
            if slide['kind'] == 'talk':
                cue = clock_at(slide['elapsed'])
                assert cue in notes_text and cue not in ' '.join(visible), number
            transition = body.find(presentation_ns + 'transition')
            if 1 < number <= len(live):
                effect = 'push' if number == 8 else 'fade'
                assert transition is not None and transition.find(presentation_ns + effect) is not None, number
                assert transition.get('advClick', '1') in {'1', 'true'} and 'advTm' not in transition.attrib, number
            rels = ET.fromstring(deck.read(f'ppt/slides/_rels/slide{number}.xml.rels'))
            if slide.get('links'):
                external = {rel.get('Target') for rel in rels if rel.get('TargetMode') == 'External'}
                assert external == {url for _, url in slide['links']}, number
            animations = [Path(rel.get('Target')).name for rel in rels if rel.get('Target', '').endswith('.gif')]
            assert len(animations) == int(number in (1, 8)), number
            for media in animations:
                with Image.open(BytesIO(deck.read(f'ppt/media/{media}'))) as animation:
                    assert animation.n_frames > 1, number
    submission_pdf = folder / 'WS2026_27_IBS6_IA_GR05_Aksoy_Pragassa_MilestonePresentation.pdf'
    for path, slides in [(submission_pdf, spec), (folder / 'GR05-milestone-short-route.pdf', live)]:
        pages = PdfReader(path).pages
        assert len(pages) == len(slides)
        for page, slide in zip(pages, slides):
            urls = {ref.get_object()['/A']['/URI'] for ref in page.get('/Annots', [])}
            assert urls == {url for _, url in slide.get('links', [])}, slide['title']
    return len(spec), len(live)


def check_model_evidence(task4):
    from run_task8_task9 import score_predictions

    results = ROOT / 'reports/results'
    folder = results / 'task9'
    selection_file = folder / 'selection.json'
    selection = json.loads(selection_file.read_text())
    evaluation = json.loads((folder / 'test-evaluation.json').read_text())
    protocol = selection['protocol']
    assert protocol['prepared_version'] == evaluation['prepared_version'] == task4['version_id']
    assert protocol['prepared_manifest_sha256'] == sha256(results / 'task4/manifest.json')
    assert sha256(selection_file) == evaluation['selection_sha256']
    for base, files in (
        (ROOT, protocol['code_sha256']),
        (results, selection['development_outputs']),
        (folder, evaluation['outputs']),
    ):
        for name, digest in files.items():
            assert sha256(base / name) == digest, name
    artifact = selection['model_artifact']
    bundle = ROOT / artifact['path']
    if bundle.is_file():
        assert sha256(bundle) == artifact['sha256']

    counts = task4['matrix_shapes']
    assert evaluation['test_flights'] == counts['test'][0]
    train_groups = set(selection['training_groups'])
    validation_groups = set(selection['validation_groups'])
    assert train_groups.isdisjoint(validation_groups)
    assert set(evaluation['test_groups']).isdisjoint(train_groups | validation_groups)
    experiments = pd.read_csv(folder / 'experiment-log.csv')
    assert experiments.model.tolist() == [spec['id'] for spec in protocol['settings']['models']]
    assert evaluation['models'] == selection['test_models']
    predictions = pd.read_csv(folder / 'test-predictions.csv')
    assert predictions.split.eq('test').all()
    assert set(predictions.model) == set(evaluation['models'])
    assert not predictions.duplicated(['model', 'dataset', 'unit', 'cycle']).any()
    critical_rul = protocol['settings']['critical_rul_cycles']
    reproduced = []
    for model, rows in predictions.groupby('model', sort=False):
        assert len(rows) == evaluation['test_flights'], model
        assert set(rows.conservative_group) == set(evaluation['test_groups']), model
        reproduced.append(dict(model=model, split='test', **score_predictions(rows, critical_rul)))
    pd.testing.assert_frame_equal(
        pd.DataFrame(reproduced), pd.read_csv(folder / 'test-metrics.csv'),
        atol=1e-8, rtol=1e-8,
    )

    reports = [
        '10-task8-implementation.md', '11-task9-validation-analysis.md',
        '12-task9-test-evaluation.md', '13-task9-evaluation-and-enhancement.md',
        '14-task9-business-impact.md',
    ]
    for name in reports:
        markdown = (ROOT / 'docs' / name).read_text()
        assert markdown.rsplit('\n## ', 1)[-1].startswith('AI-use declaration\n'), name
    return len(experiments), len(evaluation['models']), bundle.is_file()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-hashes',action='store_true')
    parser.add_argument('--skip-local-data',action='store_true')
    parser.add_argument('--write-report',action='store_true')
    parser.add_argument('--http-check',action='store_true',help='Briefly serve the project pages on loopback and check HTTP responses')
    args=parser.parse_args()
    results=[]
    def record(name,detail):
        results.append(dict(check=name,status='passed',detail=detail));print('PASS:',name,'—',detail)
    required=['docs/01-project-definition.md','docs/02-business-case.md','docs/03-data-inventory-access.md',
      'docs/05-data-understanding.md','docs/06-data-preparation.md','docs/07-task5-descriptive-analysis.md',
      'docs/glossary.md','docs/decisions.md','docs/references.md','docs/literature-notes.md','docs/08-progress-audit.md',
      'src/preprocessing.py','src/descriptive_analysis.py','scripts/run_notebooks.py',
      'reports/results/source_metadata.json','progress.html','analysis.html']
    for name in required:assert (ROOT/name).is_file(),name
    record('Task 1–5 required evidence files',f'{len(required)} explicit paths exist')
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    assert tests.returncode==0,tests.stdout+tests.stderr
    count=re.search(r'Ran (\d+) tests?',tests.stderr)
    record('Automated unit tests',(count.group(1) if count else 'All')+' tests passed: chunk statistics, semantics, causality, split safety, transforms and version integrity')
    pages={}
    for name in ['index.html','findings.html','preparation.html','analysis.html','progress.html','business.html']:
        p=Page();p.feed((ROOT/name).read_text());assert not p.stack,name;pages[name]=p
    for name in ['index.html','progress.html']:
        assert 'business.html' in pages[name].links, (name, 'Missing business-impact link')
    links=0
    for name,p in pages.items():
        for ref in p.links:
            target=urlsplit(ref)
            if target.scheme or target.netloc:continue
            dest=ROOT/unquote(target.path) if target.path else ROOT/name
            assert dest.exists() or (args.write_report and dest==ROOT/'reports/results/progress_check.json'),(name,ref)
            if target.fragment and dest.name in pages:assert target.fragment in pages[dest.name].ids,(name,ref)
            links+=1
    for path in [ROOT/'README.md',ROOT/'data/README.md',*(ROOT/'docs').glob('*.md'),*(ROOT/'presentations').rglob('*.md')]:
        for ref in re.findall(r'\[[^\]]*\]\(([^)]+)\)',path.read_text()):
            if '://' not in ref and not ref.startswith('#'):
                dest=path.parent/unquote(ref.split('#')[0])
                assert dest.exists() or (args.write_report and dest.resolve()==ROOT/'reports/results/progress_check.json'),(str(path.relative_to(ROOT)),ref)
                links+=1
    record('HTML and documentation links',f'{links} local references checked; HTML tags/IDs and image alternatives valid')
    notebook_data=[]
    for name in ['01-data-understanding.ipynb','02-preprocessing.ipynb','03-descriptive-analysis.ipynb']:
        nb=nbformat.read(ROOT/'notebooks'/name,as_version=4);nbformat.validate(nb)
        codes=[c for c in nb.cells if c.cell_type=='code']
        assert all(c.execution_count is not None for c in codes),name
        assert all(o.output_type!='error' for c in codes for o in c.outputs),name
        figures=sum('image/png' in o.get('data',{}) for c in codes for o in c.outputs)
        notebook_data.append(dict(file=name,executed_code_cells=len(codes),embedded_charts=figures))
    record('Executed notebooks',str(sum(n['executed_code_cells'] for n in notebook_data))+' code cells; '+str(sum(n['embedded_charts'] for n in notebook_data))+' embedded figures; no errors')
    summary=json.loads((ROOT/'reports/results/task3_summary.json').read_text())
    cycles=pd.read_csv(ROOT/'reports/results/cycles.csv');eng=pd.read_csv(ROOT/'reports/results/engines.csv')
    stats=pd.read_csv(ROOT/'reports/results/statistics.csv');dictionary=pd.read_csv(ROOT/'reports/results/feature_dictionary.csv')
    assert len(cycles)==summary['totals']['flights']==1542
    assert eng.readings.sum()==cycles.readings.sum()==summary['totals']['readings']==14159058
    assert len(eng)==summary['totals']['engines']==19
    assert stats.rows.sum()==14159058*47
    assert len(stats)==188 and len(dictionary)==47
    assert dictionary.set_index('feature').loc['P2','unit']=='psia'
    assert stats.missing.sum()==stats.infinite.sum()==0
    record('Task 3 full-scan reconciliation','14,159,058 readings, 1,542 flights, 47 fields; no NaN/inf; P2 source corrected')
    manifest=json.loads((ROOT/'reports/results/task4/manifest.json').read_text())
    assert summary['files']==manifest['raw_files'],'Raw identity differs between task exports'
    for name,digest in manifest['code'].items():assert sha256(ROOT/name)==digest,('Code fingerprint stale',name)
    splits=pd.read_csv(ROOT/'reports/results/task4/engine_splits.csv')
    active=splits[splits.split!='quarantine_test_related']
    assert (active.groupby('conservative_group').split.nunique()==1).all()
    assert manifest['matrix_shapes']=={'train':[574,50],'validation':[343,50],'test':[543,50]}
    record('Task 4 policy and fingerprints','Current code/config matched; conservative groups separate; splits 574/343/543 and 82 quarantine')
    if not args.skip_local_data:
        import joblib
        folder=ROOT/'data/processed'/manifest['version_id'];assert verify_version(folder)==manifest
        f=pd.read_csv(folder/'flights_features.csv');catalog=pd.read_csv(folder/'feature_catalog.csv');names=catalog.feature.tolist()
        pipeline=joblib.load(folder/'preprocessor.joblib')
        for split,shape in manifest['matrix_shapes'].items():
            x=pd.read_csv(folder/f'X_{split}.csv');y=pd.read_csv(folder/f'y_{split}.csv');rows=pd.read_csv(folder/f'rows_{split}.csv');selected=f[f.split==split]
            assert list(x.shape)==shape and len(x)==len(y)==len(rows)
            assert np.isfinite(x.to_numpy()).all()
            np.testing.assert_array_equal(y.RUL,selected.RUL)
            np.testing.assert_array_equal(rows[['dataset','unit','cycle']],selected[['dataset','unit','cycle']])
            np.testing.assert_allclose(x,pipeline.transform(selected[names+['dataset']]),atol=1e-8,rtol=1e-8)
        train=f[f.split=='train'];numeric=pipeline.named_transformers_['numeric']
        np.testing.assert_allclose(numeric.named_steps['imputer'].statistics_,train[names].median(),rtol=1e-8,atol=1e-8)
        assert f[names].isna().sum().sum()==57
        record('Local model-ready artifacts','All artifact hashes valid; finite/ordered X,y,rows; train medians verified; matrix transforms reproduced')
        for raw in manifest['raw_files']:
            path=ROOT/'data/raw'/raw['file'];assert path.stat().st_size==raw['bytes']
            if args.raw_hashes:assert sha256(path)==raw['sha256'],path
        record('Raw file identity','Full SHA-256 and sizes match' if args.raw_hashes else 'Sizes match; full hashing explicitly not requested')
    else:results.append(dict(check='Ignored local data',status='skipped',detail='Use a local checkout with raw/prepared files for artifact validation'))
    info=json.loads((ROOT/'reports/results/task5/training_insights.json').read_text())
    prov=json.loads((ROOT/'reports/results/task5/analysis_provenance.json').read_text())
    assert sha256(ROOT/prov['source_path'])==prov['sha256']
    assert sha256(ROOT/'reports/results/cycles.csv')==prov['cycle_export_sha256']
    assert sha256(ROOT/'reports/results/task4/engine_splits.csv')==prov['split_export_sha256']
    assert prov['task4_version']==manifest['version_id']
    reconstructed=pd.read_csv(ROOT/prov['source_path']);actual=training_insights(reconstructed[reconstructed.split=='train'])
    for key in ['rul_mean','t48_r_min','t48_r_max','late_minus_early_T48_K_median']:assert np.isclose(actual[key],info[key],atol=1e-8)
    assert info['training_flights']==574 and info['conservative_groups']==6
    assert len(list((ROOT/'reports/figures/task5').glob('0*.svg')))==6
    record('Task 5 provenance and findings','Tracked source hashes and current Task 4 version match; training insights recalculated; six analysis charts present')
    design = (ROOT/'docs/09-task7-solution-design.md').read_text()
    for section in ('Model selection','System architecture','Evaluation metrics','Experimental plan'):
        assert f'## {section}\n' in design, section
    baselines = pd.read_csv(ROOT/'reports/results/task8/baseline-validation.csv')
    assert baselines.model.tolist() == ['mean_rul', 'age_based']
    assert baselines.prepared_version.eq(manifest['version_id']).all()
    if not args.skip_local_data:
        from run_task8_baselines import run_baselines
        pd.testing.assert_frame_equal(run_baselines(), baselines, atol=1e-8, rtol=1e-8)
    record('Task 7 design and Task 8 baseline evidence', 'Four design deliverables; ' +
           ('verified baseline export structure and version' if args.skip_local_data else
            'both baseline scores reproduced on fixed validation'))
    experiments, evaluated, bundle_verified = check_model_evidence(manifest)
    record('Tasks 8–9 modeling and evaluation',
           f'{experiments} settings; {evaluated} frozen test comparators; scores reproduced from saved predictions; '
           'report declarations present; ' + ('local model hash verified' if bundle_verified else
                                              'model hash recorded for local bundles'))
    full_slides, live_slides = check_milestone()
    forbidden=['Milestone: 12 Nov working date','Working presentation date: **12 November','presentation is tomorrow','P2 definition/unit requires source confirmation']
    for path in [ROOT/'README.md',ROOT/'presentations/milestone/readiness-guide.md',*(ROOT/'docs').glob('*.md'),*(ROOT).glob('*.html')]:
        for phrase in forbidden:assert phrase not in path.read_text(),(path,phrase)
    record('Progress/milestone dates and presentation artifacts',
           f'19 Nov 12:23–12:41, 7+7+4 minutes, {live_slides} live/Q&A slides, {full_slides} total. '
           'Topic counts, speaker scripts, source links, PDF page counts, embedded motion and click transitions verified.')
    for name in ['docs/06-data-preparation.md','docs/08-progress-audit.md','preparation.html']:
        assert manifest['version_id'] in (ROOT/name).read_text(),('Stale generated version',name)
    if args.http_check:
        from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
        from functools import partial
        from threading import Thread
        import urllib.request
        class QuietHandler(SimpleHTTPRequestHandler):
            def log_message(self,*values):pass
        handler=partial(QuietHandler,directory=str(ROOT))
        with ThreadingHTTPServer(('127.0.0.1',0),handler) as server:
            thread=Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                for name in [*pages,'assets/site.css','assets/findings.css','assets/business.css',
                             'assets/site.js','assets/findings.js','assets/favicon.svg']:
                    with urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}/{name}',timeout=10) as response:
                        assert response.status==200,name
                        assert response.read(),name
            finally:server.shutdown();thread.join()
        record('Local website HTTP smoke check',
               f'{len(pages)} current pages plus styles, scripts and favicon returned HTTP 200.')
    report=dict(checked_at=datetime.now(ZoneInfo('Europe/Berlin')).isoformat(),status='passed',raw_hashes_checked=args.raw_hashes and not args.skip_local_data,
        local_data_checked=not args.skip_local_data,http_checked=args.http_check,checker_sha256=sha256(Path(__file__)),prepared_version=manifest['version_id'],results=results,notebooks=notebook_data,
        tasks_1_to_5='technical deliverables available for progress review',
        human_actions=['Review Tasks 8–9 model results, AI disclosures and the business interpretation before submission'],
        limitations=['Original local download-version match/upstream reference checksum not established',
                     'Cross-subset independence unresolved',
                     'Seven supplied test groups and hypothetical planning costs limit generalization',
                     'Static website source checked locally; external deployment not performed'])
    if args.write_report:
        dest=ROOT/'reports/results/progress_check.json';dest.write_text(json.dumps(report,indent=2)+'\n')
        print('Wrote',dest.relative_to(ROOT))
    return 0

if __name__=='__main__':sys.exit(main())
