from pathlib import Path
from datetime import datetime,timezone
import ast,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E708_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='qualification_code':paths=['tools/E708_direct_placement_oracle.py','tools/audit_E708_qualification.py','results/E707/v1/all_case_results.jsonl']
elif stage=='code':paths=['tools/build_E708_books.py','tools/prepare_E708_inputs.py','tools/run_E708_label_control.py','tools/freeze_E708_transfer_stages.py','results/E708/v1/QUALIFICATION/independent_audit.json']
elif stage=='books':
    verify_bindings(load('data/metadata/E708_transfer_code_freeze.json')['bindings']);paths=['results/E708/v1/DESIGN/frozen_books.json']
elif stage=='input':
    check_guard('E708_CONSTRUCTED_LABEL_INPUTS');verify_bindings(load('data/metadata/E708_transfer_books_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E708/v1/INPUT').iterdir() if p.is_file()]
elif stage=='predictions':
    check_guard('E708_CONSTRUCTED_LABEL_INFERENCE');paths=[p.as_posix() for p in Path('results/E708/v1/PREDICTIONS').iterdir() if p.is_file()]
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E708_transfer_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths}));print(dict(stage=stage,files=len(paths)))
