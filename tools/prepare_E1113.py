"""Register and freeze a bounded physical panel before any new pixels."""
import gzip,hashlib,json,sys,unittest
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.q_physical_panel import panel

def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def dump(p,obj):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.write('\n')

def main():
    protocol='experiments/E1113_Q_PHYSICAL_PROTOCOL.md'
    destination='data/metadata/E1113_preregistration.json'
    assert not (ROOT/destination).exists()
    paths=[protocol,'tools/prepare_E1113.py','tools/fetch_E1113.py','tools/crop_E1113.py',
        'src/statistics/q_physical_panel.py','tests/test_q_physical_panel.py',
        'logs/q_physical_preparation/source_history.json','data/metadata/yale_canvases.json',
        'data/metadata/folio_split.json','results/E030/v1/records.jsonl.gz',
        'results/E1109/v1/ZL_EVA/occurrences.jsonl.gz']
    old=json.loads((ROOT/'results/E1109/manifest.json').read_text())['bindings']
    assert sha('results/E1109/v1/ZL_EVA/occurrences.jsonl.gz')==old['results/E1109/v1/ZL_EVA/occurrences.jsonl.gz']
    tests=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests',pattern='test_q_physical_panel.py'))
    assert tests.wasSuccessful()
    dump(destination,dict(utc=datetime.now(timezone.utc).isoformat(),before_selection_and_pixels=True,
        scientific_tests=tests.testsRun,bindings={p:sha(p) for p in paths},
        TRAIN_only=True,no_closed_scope_reopened=True,manual_history_review_in_protocol=True))
    out=ROOT/'results/E1113/v1';out.mkdir(parents=True,exist_ok=False)
    split=json.loads((ROOT/'data/metadata/folio_split.json').read_text())
    assert split['f108']['split']=='train' and 'f108r' in split['f108']['pages']
    events=[json.loads(line) for line in gzip.open(ROOT/'results/E1109/v1/ZL_EVA/occurrences.jsonl.gz','rt')]
    selection=panel(events)
    wanted={c['event']['locus'] for c in selection['cases'] if c['event']}
    source={}
    for i,line in enumerate(gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt')):
        row=json.loads(line);assert row['split']=='train'
        if row['locus_id'] in wanted and row['view'] in ('ZL|strict-v1','IT|strict-v1'):
            assert row['page']=='f108r' and row['folio_group']=='f108'
            source[row['view'],row['locus_id']]=dict(source_index=i,record=row)
    canvases=json.loads((ROOT/'data/metadata/yale_canvases.json').read_text())['canvases']
    matches=[c for c in canvases if c['label']=={'none':['108r']}];assert len(matches)==1
    assert matches[0]['images'][0]['id']=='https://collections.library.yale.edu/iiif/2/1006264/full/full/0/default.jpg'
    for c in selection['cases']:
        if c['event']:
            e=c['event'];c['sources']={w:source.get((w+'|strict-v1',e['locus'])) for w in ('ZL','IT')}
            zl=c['sources']['ZL'];assert zl['source_index']==e['source_index']
            words=zl['record']['tokens'];assert words[e['index']]==('q' if e['q'] else '')+'okedy'
            assert words[e['index']-1].endswith('y')==e['y']
    selection['canvas']=matches[0]
    dump('results/E1113/v1/selection.json',selection)
    dump('data/metadata/E1113_selection_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        selection_sha256=sha('results/E1113/v1/selection.json'),before_pixels=True))
    print('E1113 registered/frozen;',len(selection['frame']),'frame occurrences')
    for c in selection['cases']:
        e=c['event'];print(c['slot'],None if e is None else (e['locus'],e['index']))

if __name__=='__main__':main()
