from pathlib import Path
import sys,time,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E675_candidates import finite_cases,chunk_controls
from src.statistics.modular_chunk_necessity import constant_chunk_counts
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E675_'+n+'.json')['bindings'])
p=load('data/metadata/E675_preregistration.json');out=Path('results/E675/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);suite=unittest.defaultTestLoader.discover('tests',pattern='test_modular_chunk_necessity.py');assert suite.countTestCases()==16;tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful();start=time.monotonic();records=[]
for name,generator in [('FINITE',finite_cases),('CONSTANT_CHUNKS',chunk_controls)]:
    for c in generator():
        if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:break
        records.append(dict(family=name,case=c,result=constant_chunk_counts(c['A'],c['B'],c['prime'])))
savegz(out/'cases.jsonl.gz',records);assert (out/'cases.jsonl.gz').stat().st_size<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE' if len(records)==4352 else 'CENSORED',fixtures=16,records=len(records),families=dict(collections.Counter(r['family'] for r in records)),seconds=time.monotonic()-start));print(dict(records=len(records)))
