from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E703_output_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/audit_E703_saved_viterbi_outputs.py','tools/freeze_E703_audit_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E703_audit_code_freeze.json')['bindings']);check_guard('E703_INDEPENDENT_SAVED_VITERBI_AUDIT');paths=[p.as_posix() for p in Path('results/E703/v1/AUDIT').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E703_audit_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths}))
