from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E685_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='source_code':
    verify_bindings(load('data/metadata/E685_qualification_freeze.json')['bindings']);paths=['tools/compute_E685_source_masses.py','tools/freeze_E685_actual_stages.py']
elif stage=='source_output':
    verify_bindings(load('data/metadata/E685_source_code_freeze.json')['bindings']);check_guard('E685_DISTINCT_SOURCE_MASS');paths=[p.as_posix() for p in Path('results/E685/v1/SOURCE_MASS').iterdir() if p.is_file()]
elif stage=='evaluation_code':
    verify_bindings(load('data/metadata/E685_source_output_freeze.json')['bindings']);paths=['tools/evaluate_E685_uncertainty.py']
elif stage=='evaluation_output':
    verify_bindings(load('data/metadata/E685_evaluation_code_freeze.json')['bindings']);check_guard('E685_FIXED_THRESHOLD_DIAGNOSTICS');paths=[p.as_posix() for p in Path('results/E685/v1/EVALUATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E685_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},source_mass_before_reference_diagnostics=True))
