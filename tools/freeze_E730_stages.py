from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/corpus/source_sound_lexer.py','src/statistics/source_sandhi_rules.py','tests/test_source_rule_components.py','tools/run_E730_compiler.py','tools/freeze_E730_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E730/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E730_compiler.py']
else:raise ValueError(stage)
p=Path('data/metadata/E730_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
