from pathlib import Path
import sys,runpy,gc
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E608_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E608_input_freeze.json')['bindings']);runpy.run_path('results/E608/v1/generated/run_BASE.py',run_name='__main__');assert not load('results/E608/v1/BASE/summary.json')['halt'];gc.collect();runpy.run_path('tools/run_E608_native_UD_phase.py',run_name='__main__');summaries={phase:load('results/E608/v1/'+phase+'/summary.json') for phase in ['BASE','UD']};assert sum(p.stat().st_size for p in Path('results/E608/v1').rglob('*') if p.is_file())<=load('data/metadata/E608_preregistration.json')['max_artifact_bytes'];dump(Path('results/E608/v1/summary.json'),dict(status='COMPLETE_EXECUTION' if all(s['processed']==512 for s in summaries.values()) else 'CENSORED',phases={phase:dict(processed=s['processed'],counts=s['counts'],seconds=s['seconds']) for phase,s in summaries.items()},ordinary_and_formal_UD_are_separate_questions=True))
