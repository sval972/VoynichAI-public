from pathlib import Path
import sys,runpy,gc
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E607_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E607_input_freeze.json')['bindings'])
for phase in ['BASE','UD']:runpy.run_path('results/E607/v1/generated/run_'+phase+'.py',run_name='__main__');gc.collect()
summaries={phase:load('results/E607/v1/'+phase+'/summary.json') for phase in ['BASE','UD']};assert sum(p.stat().st_size for p in Path('results/E607/v1').rglob('*') if p.is_file())<=load('data/metadata/E607_preregistration.json')['max_artifact_bytes'];dump(Path('results/E607/v1/summary.json'),dict(status='COMPLETE_EXECUTION' if all(s['processed']==279885 for s in summaries.values()) else 'CENSORED',phases={phase:dict(processed=s['processed'],counts=s['counts'],seconds=s['seconds']) for phase,s in summaries.items()},no_native_inference=True))
