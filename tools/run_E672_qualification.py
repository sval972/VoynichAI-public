from pathlib import Path
import sys,unittest,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E672_candidates import candidates
from src.corpus.medical_heading_lines import heading_lines
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E672_'+n+'.json')['bindings'])
p=load('data/metadata/E672_preregistration.json');out=Path('results/E672/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_medical_heading_lines.py');assert suite.countTestCases()==12
tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful();rows=[];start=time.monotonic()
for c in candidates():
    if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:break
    rows.append(dict(case=c,lines=list(heading_lines(c['raw_utf8_text'].encode('utf8'),c['body_start_byte']))))
savegz(out/'cases.jsonl.gz',rows);assert (out/'cases.jsonl.gz').stat().st_size<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE' if len(rows)==2048 else 'CENSORED',cases=len(rows),fixtures=12,seconds=time.monotonic()-start));print(dict(cases=len(rows)))
