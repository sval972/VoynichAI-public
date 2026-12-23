from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E677_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='source_code':
    paths=['tools/prepare_E677_source_inputs.py','tools/run_E677_source_comparison.py','tools/freeze_E677_source_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='input':
    verify_bindings(load('data/metadata/E677_source_code_freeze.json')['bindings']);check_guard('E677_SOURCE_INPUTS');paths=['results/E677/v1/INPUT/source_inputs.json']
elif stage=='output':
    verify_bindings(load('data/metadata/E677_input_freeze.json')['bindings']);check_guard('E677_EXACT_SOURCE_COMPARISON');paths=[p.as_posix() for p in Path('results/E677/v1/COMPARISON').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E677_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},fixed_primary_and_two_diagnostic_views=True,no_source_repair=True))
