from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E698_v3_output_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/audit_E698_all_boundary_outputs.py','tools/freeze_E698_audit_stages.py','data/metadata/E698_v3_binding_timing_clarification.json'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths if p.endswith('.py')]
elif stage=='output':
    verify_bindings(load('data/metadata/E698_audit_code_freeze.json')['bindings']);check_guard('E698_INDEPENDENT_ALL_BOUNDARY_OUTPUT_AUDIT');paths=[p.as_posix() for p in Path('results/E698/v1/AUDIT').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E698_audit_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},all_earlier_versions_preserved=True))
