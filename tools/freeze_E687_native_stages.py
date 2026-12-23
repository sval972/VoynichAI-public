from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E687_qualification_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='native_code':
    paths=['tools/build_E687_native_necessities.py','tools/freeze_E687_native_stages.py']
    # Source-result hashes are frozen before any native feature aggregation.
    paths += ['results/E671/v1/ANALYSIS/questions/'+q['question_id']+'.json' for q in load('results/E671/v1/INPUT/questions.json') if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS']
elif stage=='native_output':
    verify_bindings(load('data/metadata/E687_native_code_freeze.json')['bindings']);check_guard('E687_TRAIN_RESET_COPY_NECESSITIES');paths=[p.as_posix() for p in Path('results/E687/v1/NATIVE').iterdir() if p.is_file()]
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E687_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},native_scope='Existing TRAIN only; no old result changed'))
