from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E675_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/modular_chunk_necessity.py','src/statistics/answer_count_projection.py','tests/test_modular_chunk_necessity.py','tools/E675_independent_modular.py','tools/E675_candidates.py','tools/run_E675_qualification.py','tools/verify_E675_qualification.py','tools/prepare_E675_inputs.py','tools/verify_E675_input.py','tools/run_E675_matrix.py','tools/verify_E675_matrix.py','tools/freeze_E675_stages.py']
elif stage in ['qualification','input','output']:
    verify_bindings(load('data/metadata/E675_code_freeze.json')['bindings']);tag={'qualification':'E675_MODULAR_QUALIFICATION','input':'E675_AUTHENTIC_COUNT_INPUTS','output':'E675_AUTHENTIC_MODULAR_MATRIX'}[stage];check_guard(tag);folder={'qualification':'QUALIFICATION','input':'INPUT','output':'ANALYSIS'}[stage];paths=[p.as_posix() for p in Path('results/E675/v1/'+folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E675_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
