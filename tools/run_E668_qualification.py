from pathlib import Path
import sys,time,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E668_candidates import candidates
from src.corpus.ivtff import text_view
from src.corpus.ivtff_origin_ledger import origin_ledger
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E668_'+n+'.json')['bindings'])
p=load('data/metadata/E668_preregistration.json');out=Path('results/E668/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_ivtff_origin_ledger.py');assert suite.countTestCases()==16
r=unittest.TextTestRunner(verbosity=2).run(suite);assert r.wasSuccessful()
dump(out/'fixtures.json',dict(passed=True,tests=r.testsRun))
start=time.monotonic();records=[];counts=collections.Counter()
for case in candidates():
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    d=dict(case)
    for name,fn in [('legacy',text_view),('origin',origin_ledger)]:
        try:d[name]=dict(status='ACCEPTED',value=fn(case['raw']))
        except ValueError as e:d[name]=dict(status='REJECTED',error=str(e))
    assert d['legacy']['status']==d['origin']['status'];counts[d['legacy']['status']]+=1
    if d['legacy']['status']=='ACCEPTED':
        a=d['legacy']['value'];b=d['origin']['value'];assert a['text_without_comments']==b['cleaned_text'] and a['segments']==[s['text'] for s in b['segments']] and a['boundaries']==[x['legacy_boundary_type'] for x in b['boundaries']]
    records.append(d)
savegz(out/'cases.jsonl.gz',records)
assert sum(x.stat().st_size for x in out.iterdir())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE' if len(records)==4096 else 'CENSORED',cases=len(records),counts=dict(counts),seconds=time.monotonic()-start,no_native_source=True));print(dict(cases=len(records),counts=dict(counts)))
