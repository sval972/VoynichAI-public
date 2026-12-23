from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','v2_code_freeze','v2_output_freeze','v3_correction_binding']:verify_bindings(load('data/metadata/E698_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/soft_boundary_prior_v3.py','tests/test_soft_boundary_prior_v3.py','tools/run_E698_boundary_qualification_v3.py','tools/freeze_E698_v3_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E698_v3_code_freeze.json')['bindings']);check_guard('E698_V3_STRICT_COMPLETE_SOFT_BOUNDARY_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E698/v1/QUALIFICATION_V3').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E698_v3_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},v1_and_v2_preserved=True,exact_model_and_tolerance_unchanged=True))
