from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E674_candidates import candidates
from src.corpus.copiale_format import format_index
from src.corpus.copiale_event_alignment import align_events
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E674_'+n+'.json')['bindings'])
p=load('data/metadata/E674_preregistration.json');out=Path('results/E674/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);suite=unittest.defaultTestLoader.discover('tests',pattern='test_copiale_event_alignment.py');assert suite.countTestCases()==16;tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful();start=time.monotonic();rows=[]
for c in candidates():
    if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:break
    a=format_index(c['cipher_text'].encode('utf8'),'CIPHER_INPUT_DEVELOPMENT');b=format_index(c['answer_text'].encode('utf8'),'TRUTH_ONLY_DEVELOPMENT');rows.append(dict(case=c,alignment=align_events(a,b)))
savegz(out/'cases.jsonl.gz',rows);dump(out/'summary.json',dict(status='COMPLETE' if len(rows)==1024 else 'CENSORED',cases=len(rows),fixtures=16,seconds=time.monotonic()-start));assert (out/'cases.jsonl.gz').stat().st_size<=p['max_artifact_bytes'];print(dict(cases=len(rows)))
