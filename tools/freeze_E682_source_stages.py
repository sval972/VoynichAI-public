from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E682_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='source_code':
    paths=['tools/observe_E682_caption_cells.py','tools/build_E682_conditional_bridge.py','tools/freeze_E682_source_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='channel_output':
    verify_bindings(load('data/metadata/E682_source_code_freeze.json')['bindings']);check_guard('E682_SOURCE_CAPTION_CHANNEL');paths=[p.as_posix() for p in Path('results/E682/v1/CHANNEL').iterdir() if p.is_file()]
elif stage=='bridge_output':
    verify_bindings(load('data/metadata/E682_channel_output_freeze.json')['bindings']);check_guard('E682_CONDITIONAL_SOURCE_BRIDGE');paths=[p.as_posix() for p in Path('results/E682/v1/BRIDGE').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E682_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},no_body_or_target_evaluation=True,no_visibility_claim=True))
