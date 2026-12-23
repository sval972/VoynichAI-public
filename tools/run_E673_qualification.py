from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E673_candidates import candidates
from src.corpus.copiale_format import format_index
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E673_'+n+'.json')['bindings'])
p=load('data/metadata/E673_preregistration.json');out=Path('results/E673/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);suite=unittest.defaultTestLoader.discover('tests',pattern='test_copiale_format.py');assert suite.countTestCases()==16
tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful();start=time.monotonic();rows=[]
for c in candidates():
    if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:break
    rows.append(dict(case=c,index=format_index(c['raw_utf8_text'].encode('utf8'),c['source_role'])))
savegz(out/'cases.jsonl.gz',rows);assert (out/'cases.jsonl.gz').stat().st_size<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE' if len(rows)==4096 else 'CENSORED',cases=len(rows),fixtures=16,seconds=time.monotonic()-start));print(dict(cases=len(rows)))
